import csv
import math
from pathlib import Path
from datetime import date

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "input" / "lab_prices.csv"
OUTPUT_FILE = BASE_DIR / "actual.txt"

INITIAL_CASH = 10000.0
FEE_RATE = 0.001
TRADE_PLAN = [5, 0, 0, 0, -5]


def load_prices():
    with INPUT_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        required = {"date", "open", "close"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must contain date, open and close columns")

        rows = list(reader)

    if len(rows) != 5:
        raise ValueError(f"Expected 5 rows, found {len(rows)}")

    prices = []
    seen_dates = set()

    for row in rows:
        current_date = date.fromisoformat(row["date"])

        if current_date in seen_dates:
            raise ValueError(f"Duplicate date: {current_date}")

        seen_dates.add(current_date)

        open_price = float(row["open"])
        close_price = float(row["close"])

        if not math.isfinite(open_price) or not math.isfinite(close_price):
            raise ValueError("Prices must be finite numbers")

        if open_price <= 0 or close_price <= 0:
            raise ValueError("Prices must be positive")

        prices.append((current_date, open_price, close_price))

    if prices != sorted(prices, key=lambda x: x[0]):
        raise ValueError("Dates must be sorted oldest to newest")

    return prices


def run_backtest(prices):
    if len(prices) != len(TRADE_PLAN):
        raise ValueError("Trade plan length must match price data")
    
    cash = INITIAL_CASH
    shares = 0
    previous_close = None
    output = []

    for (current_date, open_price, close_price), trade in zip(
        prices, TRADE_PLAN
    ):
        if trade > 0:
            total_cost = trade * open_price * (1 + FEE_RATE)

            if cash < total_cost:
                raise ValueError("Insufficient cash for buy order")

        fee = abs(trade) * open_price * FEE_RATE

        cash -= trade * open_price + fee
        shares += trade

        if shares < 0:
            raise ValueError("Cannot sell more shares than held")

        equity = cash + shares * close_price

        if previous_close is None:
            simple_return = "NA"
            log_return = "NA"
        else:
            simple = (close_price / previous_close - 1) * 100
            logarithmic = math.log(close_price / previous_close) * 100

            simple_return = f"{simple:.2f}"
            log_return = f"{logarithmic:.2f}"

        line = (
            f"{current_date} {trade} {shares} "
            f"{fee:.2f} {cash:.2f} {equity:.2f} "
            f"{simple_return} {log_return}"
        )

        output.append(line)
        previous_close = close_price

    return output


def main():
    prices = load_prices()
    results = run_backtest(prices)

    OUTPUT_FILE.write_text(
        "\n".join(results) + "\n",
        encoding="utf-8"
    )

    print("\n".join(results))
    print(f"\nOutput saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
