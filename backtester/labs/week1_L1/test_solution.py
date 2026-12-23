import csv
import unittest
from pathlib import Path
from unittest.mock import patch

import solution


class TestBacktester(unittest.TestCase):

    def test_baseline(self):
        prices = solution.load_prices()
        result = solution.run_backtest(prices)

        self.assertEqual(len(result), 5)
        self.assertIn("1038.94 1038.94 0.00 0.00", result[-1])

    def test_A_zero_transaction_fee(self):
        prices = solution.load_prices()

        with patch.object(solution, "FEE_RATE", 0.0):
            result = solution.run_backtest(prices)

        self.assertIn("1040.00 1040.00", result[-1])

    def test_B_constant_prices(self):
        prices = [
            (solution.date(2026, 1, 5), 100.0, 100.0),
            (solution.date(2026, 1, 6), 100.0, 100.0),
            (solution.date(2026, 1, 7), 100.0, 100.0),
            (solution.date(2026, 1, 8), 100.0, 100.0),
            (solution.date(2026, 1, 9), 100.0, 100.0),
        ]

        result = solution.run_backtest(prices)
        self.assertIn("999.00 999.00", result[-1])

    def test_C_changed_final_open_price(self):
        prices = solution.load_prices()
        prices[-1] = (
            prices[-1][0],
            90.0,
            prices[-1][2]
        )

        result = solution.run_backtest(prices)
        self.assertIn("939.04 939.04", result[-1])

    def test_D_reject_zero_price(self):
        with open(solution.INPUT_FILE, newline="") as file:
            rows = list(csv.DictReader(file))

        rows[2]["close"] = "0"

        with patch.object(
            solution, "INPUT_FILE",
            self.write_temp_csv(rows)
        ):
            with self.assertRaises(ValueError):
                solution.load_prices()

    def test_E_reject_duplicate_date(self):
        with open(solution.INPUT_FILE, newline="") as file:
            rows = list(csv.DictReader(file))

        rows[2]["date"] = rows[1]["date"]

        with patch.object(
            solution, "INPUT_FILE",
            self.write_temp_csv(rows)
        ):
            with self.assertRaises(ValueError):
                solution.load_prices()

    def write_temp_csv(self, rows):
        import tempfile

        temp = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            newline="",
            delete=False
        )

        writer = csv.DictWriter(
            temp,
            fieldnames=["date", "open", "close"]
        )
        writer.writeheader()
        writer.writerows(rows)
        temp.close()

        self.addCleanup(Path(temp.name).unlink, missing_ok=True)
        return Path(temp.name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
