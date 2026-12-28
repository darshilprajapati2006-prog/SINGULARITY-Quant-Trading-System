#!/usr/bin/env python3
"""Generate long-only, capped portfolio weights from a prices CSV.

The deliberately simple baseline is causal: every day's weights depend only
on tickers present on that date. It selects up to five tickers in lexical
order and assigns each a 20% weight.
"""

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path


def _price_column(fieldnames):
    names = {name.lower().strip(): name for name in fieldnames}
    for candidate in ("close", "adjusted_close", "adj_close", "price"):
        if candidate in names:
            return names[candidate]
    return None


def load_daily_tickers(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            raise ValueError("prices file must have a header")
        fields = {name.lower().strip(): name for name in reader.fieldnames}
        date_field = fields.get("date")
        ticker_field = fields.get("ticker", fields.get("symbol"))
        price_field = _price_column(reader.fieldnames)
        if not date_field:
            raise ValueError("prices file must contain a date column")

        daily = defaultdict(set)
        if ticker_field and price_field:
            for row in reader:
                day = (row.get(date_field) or "").strip()
                ticker = (row.get(ticker_field) or "").strip()
                raw_price = (row.get(price_field) or "").strip()
                if not day or not ticker or not raw_price:
                    continue
                price = float(raw_price)
                if not math.isfinite(price) or price <= 0:
                    raise ValueError(f"invalid price for {ticker} on {day}")
                daily[day].add(ticker)
        else:
            # Also accept the common wide format: date,AAA,BBB,...
            ticker_columns = [name for name in reader.fieldnames if name != date_field]
            if not ticker_columns:
                raise ValueError("prices file needs ticker/close columns or wide ticker columns")
            for row in reader:
                day = (row.get(date_field) or "").strip()
                if not day:
                    continue
                for ticker in ticker_columns:
                    raw_price = (row.get(ticker) or "").strip()
                    if raw_price:
                        price = float(raw_price)
                        if not math.isfinite(price) or price <= 0:
                            raise ValueError(f"invalid price for {ticker} on {day}")
                        daily[day].add(ticker)
        if not daily:
            raise ValueError("prices file contains no usable prices")
        return daily


def make_weights(daily):
    result = []
    for day in sorted(daily):
        tickers = sorted(daily[day])
        chosen = set(tickers[:5])
        for ticker in tickers:
            result.append((day, ticker, 0.2 if ticker in chosen else 0.0))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    rows = make_weights(load_daily_tickers(args.data))
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["date", "ticker", "weight"])
        writer.writerows((day, ticker, f"{weight:.10f}") for day, ticker, weight in rows)


if __name__ == "__main__":
    main()
