
import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import solution


class TestOwnDataBacktester(unittest.TestCase):

    def test_01_baseline_output(self):
        prices = solution.load_prices()
        result = solution.run_backtest(prices)

        expected = Path(solution.BASE_DIR / "expected" / "expected.txt")
        expected_lines = expected.read_text().strip().splitlines()

        self.assertEqual(result, expected_lines)

    def test_02_insufficient_cash(self):
        prices = solution.load_prices()

        with patch.object(solution, "INITIAL_CASH", 1000):
            with self.assertRaisesRegex(ValueError, "Insufficient cash"):
                solution.run_backtest(prices)

    def test_03_invalid_zero_price(self):
        rows = [
            ["date", "open", "close"],
            ["2026-12-16", "1268.50", "1240.00"],
            ["2026-12-17", "1241.10", "0"],
            ["2026-12-18", "1247.90", "1246.00"],
            ["2026-12-21", "1244.60", "1235.50"],
            ["2026-12-22", "1234.60", "1235.00"],
        ]

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "invalid.csv"

            with path.open("w", newline="") as file:
                csv.writer(file).writerows(rows)

            with patch.object(solution, "INPUT_FILE", path):
                with self.assertRaisesRegex(ValueError, "positive"):
                    solution.load_prices()

    def test_04_duplicate_date(self):
        rows = [
            ["date", "open", "close"],
            ["2026-12-16", "1268.50", "1240.00"],
            ["2026-12-17", "1241.10", "1244.00"],
            ["2026-12-17", "1247.90", "1246.00"],
            ["2026-12-21", "1244.60", "1235.50"],
            ["2026-12-22", "1234.60", "1235.00"],
        ]

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "duplicate.csv"

            with path.open("w", newline="") as file:
                csv.writer(file).writerows(rows)

            with patch.object(solution, "INPUT_FILE", path):
                with self.assertRaisesRegex(ValueError, "Duplicate date"):
                    solution.load_prices()

    def test_05_trade_plan_length(self):
        prices = solution.load_prices()

        with patch.object(solution, "TRADE_PLAN", [5, 0]):
            with self.assertRaisesRegex(ValueError, "Trade plan length"):
                solution.run_backtest(prices)

    def test_06_unsorted_dates(self):
        rows = [
            ["date", "open", "close"],
            ["2026-12-17", "1241.10", "1244.00"],
            ["2026-12-16", "1268.50", "1240.00"],
            ["2026-12-18", "1247.90", "1246.00"],
            ["2026-12-21", "1244.60", "1235.50"],
            ["2026-12-22", "1234.60", "1235.00"],
        ]

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "unsorted.csv"

            with path.open("w", newline="") as file:
                csv.writer(file).writerows(rows)

            with patch.object(solution, "INPUT_FILE", path):
                with self.assertRaisesRegex(ValueError, "sorted"):
                    solution.load_prices()


if __name__ == "__main__":
    unittest.main()
