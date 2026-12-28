#!/usr/bin/env python3
"""Safe Contract 2 session client.

The baseline deliberately stays flat and ends every step. Event Horizon's pass
criteria are session completion, a +/-100 inventory bound, and protocol
correctness; profitability is reported separately.
"""

import argparse
import csv
import json
import socket
from pathlib import Path


def send(connection, message):
    connection.sendall((json.dumps(message, separators=(",", ":")) + "\n").encode("utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", required=True)
    parser.add_argument("--port", required=True, type=int)
    args = parser.parse_args()
    with socket.create_connection((args.host, args.port), timeout=5) as connection:
        connection.settimeout(None)
        reader = connection.makefile("rb")
        session = ""
        for line in reader:
            message = json.loads(line.decode("utf-8"))
            kind = message.get("type")
            if kind == "session_start":
                session = message.get("session", "")
            elif kind == "step":
                send(connection, {"type": "end_step", "n": message["n"]})
            elif kind == "session_end":
                path = Path("results/bot_summary.csv")
                path.parent.mkdir(parents=True, exist_ok=True)
                needs_header = not path.exists() or path.stat().st_size == 0
                with path.open("a", newline="", encoding="utf-8") as stream:
                    writer = csv.writer(stream, lineterminator="\n")
                    if needs_header:
                        writer.writerow(["session", "pnl", "inventory", "penalty"])
                    writer.writerow([message.get("session", session), message.get("pnl", 0),
                                     message.get("inventory", 0), message.get("penalty", 0)])
                break
            elif kind == "frozen":
                # The simulator will deliver session_end; keep the stream open.
                continue


if __name__ == "__main__":
    main()
