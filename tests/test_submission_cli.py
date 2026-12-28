import csv
import json
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SubmissionCliTests(unittest.TestCase):
    @staticmethod
    def free_port():
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            return probe.getsockname()[1]

    def start_engine(self):
        port = self.free_port()
        process = subprocess.Popen([sys.executable, str(ROOT / "exchange/server.py"), "--port", str(port)])
        deadline = time.time() + 5
        while time.time() < deadline:
            try:
                connection = socket.create_connection(("127.0.0.1", port), timeout=0.2)
                connection.settimeout(2)
                return process, port, connection, connection.makefile("rb")
            except OSError:
                time.sleep(0.02)
        process.terminate()
        self.fail("exchange server did not start")

    @staticmethod
    def send_json(connection, message):
        connection.sendall((json.dumps(message, separators=(",", ":")) + "\n").encode())

    @staticmethod
    def receive_json(reader):
        return json.loads(reader.readline())

    def test_exchange_reset_match_cancel_and_book_updates(self):
        process, _, connection, reader = self.start_engine()
        try:
            connection.sendall(b'{"type": []}\n')
            malformed, update = self.receive_json(reader), self.receive_json(reader)
            self.assertEqual(malformed, {"type": "error", "reason": "malformed"})
            self.assertEqual((update["type"], update["seq"]), ("book_update", 1))
            self.send_json(connection, {"type": "reset", "tick": 5})
            self.assertEqual(self.receive_json(reader), {"type": "book_update", "seq": 0, "bids": [], "asks": [], "last_trade": None})
            self.send_json(connection, {"type": "new_order", "client_id": "bid-1", "side": "buy", "price": 10025, "qty": 5})
            ack, book = self.receive_json(reader), self.receive_json(reader)
            self.assertEqual(ack["status"], "accepted")
            self.assertEqual(book["bids"], [[10025, 5]])
            self.send_json(connection, {"type": "new_order", "client_id": "ask-1", "side": "sell", "qty": 3, "order_type": "market"})
            ack, fill_in, fill_rest, book = (self.receive_json(reader) for _ in range(4))
            self.assertEqual(ack["status"], "accepted")
            self.assertEqual((fill_in["type"], fill_in["side"], fill_in["qty"], fill_in["remaining"]), ("fill", "sell", 3, 0))
            self.assertEqual((fill_rest["type"], fill_rest["side"], fill_rest["qty"], fill_rest["remaining"]), ("fill", "buy", 3, 2))
            self.assertEqual(book["bids"], [[10025, 2]])
            self.send_json(connection, {"type": "cancel", "order_id": ack["order_id"] - 1})
            cancelled, book = self.receive_json(reader), self.receive_json(reader)
            self.assertEqual(cancelled["status"], "cancelled")
            self.assertEqual(cancelled["remaining"], 2)
            self.assertEqual(book["bids"], [])
        finally:
            connection.close()
            process.terminate()
            process.wait(timeout=5)

    def test_bot_ends_each_session_step(self):
        with tempfile.TemporaryDirectory() as folder, socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            port = listener.getsockname()[1]
            process = subprocess.Popen([sys.executable, str(ROOT / "bots/main.py"), "--host", "127.0.0.1", "--port", str(port)], cwd=folder)
            connection, _ = listener.accept()
            with connection, connection.makefile("rb") as reader:
                self.send_json(connection, {"type": "session_start", "session": "s-1", "tick": 5})
                self.send_json(connection, {"type": "step", "n": 7})
                self.assertEqual(self.receive_json(reader), {"type": "end_step", "n": 7})
                self.send_json(connection, {"type": "session_end", "pnl": 0, "inventory": 0, "penalty": 0})
            self.assertEqual(process.wait(timeout=5), 0)
            self.assertEqual((Path(folder) / "results/bot_summary.csv").read_text(encoding="utf-8"),
                             "session,pnl,inventory,penalty\ns-1,0,0,0\n")
    def test_strategy_and_backtester_clis(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            prices = work / "prices.csv"
            weights = work / "weights.csv"
            equity = work / "equity.csv"
            prices.write_text(
                "date,ticker,open,high,low,close,volume\n"
                "2026-01-01,AAA,100,101,99,100,1000\n2026-01-01,BBB,50,51,49,50,1000\n"
                "2026-01-02,AAA,110,111,109,110,1000\n2026-01-02,BBB,45,46,44,45,1000\n",
                encoding="utf-8",
            )
            subprocess.run(
                [sys.executable, str(ROOT / "strategy/main.py"), "--data", str(prices), "--out", str(weights)],
                check=True,
            )
            with weights.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(set(rows[0]), {"date", "ticker", "weight"})
            for day in {row["date"] for row in rows}:
                daily = [float(row["weight"]) for row in rows if row["date"] == day]
                self.assertTrue(all(0.0 <= weight <= 0.2 for weight in daily))
                self.assertLessEqual(sum(daily), 1.0 + 1e-9)

            subprocess.run(
                [sys.executable, str(ROOT / "backtester/main.py"), "--prices", str(prices),
                 "--weights", str(weights), "--cash", "1000", "--cost", "0.001", "--out", str(equity)],
                check=True,
            )
            with equity.open(newline="", encoding="utf-8") as stream:
                curve = list(csv.DictReader(stream))
            self.assertEqual(set(curve[0]), {"date", "equity"})
            self.assertEqual([row["date"] for row in curve], ["2026-01-01", "2026-01-02"])

    def test_strategy_is_causal_to_each_day_universe(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            early = work / "early.csv"
            extended = work / "extended.csv"
            out_a, out_b = work / "a.csv", work / "b.csv"
            early.write_text("date,ticker,close\n2026-01-01,AAA,100\n2026-01-01,BBB,50\n", encoding="utf-8")
            extended.write_text(
                "date,ticker,close\n2026-01-01,AAA,100\n2026-01-01,BBB,50\n"
                "2026-01-02,ZZZ,1\n", encoding="utf-8")
            for data, out in ((early, out_a), (extended, out_b)):
                subprocess.run([sys.executable, str(ROOT / "strategy/main.py"), "--data", str(data), "--out", str(out)], check=True)
            self.assertEqual(out_a.read_text().splitlines(), [line for line in out_b.read_text().splitlines() if line.startswith("2026-01-01,") or line == "date,ticker,weight"])

    def test_backtester_executes_next_open_and_marks_every_date(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            prices, weights, output = work / "prices.csv", work / "weights.csv", work / "equity.csv"
            prices.write_text(
                "date,ticker,open,high,low,close,volume\n"
                "2026-01-01,AAA,100,100,100,100,1\n"
                "2026-01-02,AAA,110,110,110,110,1\n"
                "2026-01-03,AAA,120,120,120,120,1\n", encoding="utf-8")
            weights.write_text("date,ticker,weight\n2026-01-01,AAA,1\n", encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "backtester/main.py"), "--prices", str(prices),
                            "--weights", str(weights), "--cash", "1000", "--cost", "0.001", "--out", str(output)], check=True)
            with output.open(newline="", encoding="utf-8") as stream:
                curve = list(csv.DictReader(stream))
            self.assertEqual([row["date"] for row in curve], ["2026-01-01", "2026-01-02", "2026-01-03"])
            self.assertAlmostEqual(float(curve[0]["equity"]), 1000.0, places=8)
            self.assertAlmostEqual(float(curve[1]["equity"]), 999.0, places=8)
            self.assertAlmostEqual(float(curve[2]["equity"]), 1089.9090909091, places=7)


if __name__ == "__main__":
    unittest.main()
