#!/usr/bin/env python3
"""Event Horizon backtester implementing backtester_spec_v1.md (R1-R12)."""

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path


PRICE_COLUMNS = ("date", "ticker", "open", "high", "low", "close", "volume")


def read_prices(path):
    prices = defaultdict(dict)
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        fields = {name.lower().strip(): name for name in (reader.fieldnames or [])}
        missing = set(PRICE_COLUMNS) - set(fields)
        if missing:
            raise ValueError("prices file missing columns: " + ",".join(sorted(missing)))
        for row in reader:
            day = row[fields["date"]].strip()
            ticker = row[fields["ticker"]].strip()
            if not day or not ticker:
                raise ValueError("price rows need date and ticker")
            if ticker in prices[day]:
                raise ValueError(f"duplicate price row for {day},{ticker}")
            opened = float(row[fields["open"]])
            closed = float(row[fields["close"]])
            if not (math.isfinite(opened) and opened > 0 and math.isfinite(closed) and closed > 0):
                raise ValueError(f"invalid open/close for {day},{ticker}")
            prices[day][ticker] = (opened, closed)
    if not prices:
        raise ValueError("prices file contains no trading dates")
    return {day: prices[day] for day in sorted(prices)}


def read_weights(path):
    targets = defaultdict(dict)
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        fields = {name.lower().strip(): name for name in (reader.fieldnames or [])}
        if not {"date", "ticker", "weight"}.issubset(fields):
            raise ValueError("weights file must contain date,ticker,weight")
        for row in reader:
            day = row[fields["date"]].strip()
            ticker = row[fields["ticker"]].strip()
            weight = float(row[fields["weight"]])
            if not day or not ticker or not math.isfinite(weight) or weight < 0:
                raise ValueError("weights must be finite, nonnegative, and have date/ticker")
            if ticker in targets[day]:
                raise ValueError(f"duplicate weight row for {day},{ticker}")
            targets[day][ticker] = weight
    for day, portfolio in targets.items():
        if sum(portfolio.values()) > 1.0 + 1e-9:
            raise ValueError(f"weights exceed 100% on {day}")
    return {day: targets[day] for day in sorted(targets)}


def simulate(prices, targets, cash, cost):
    if not math.isfinite(cash):
        raise ValueError("cash must be finite")
    if not math.isfinite(cost) or cost < 0:
        raise ValueError("cost must be finite and nonnegative")
    dates = list(prices)
    schedule = defaultdict(list)
    for weight_day in targets:
        if weight_day >= dates[-1]:
            continue  # R8
        execution_index = next((i for i, day in enumerate(dates) if day > weight_day), 0)
        schedule[dates[execution_index]].append(weight_day)
    # If multiple target dates map to one open, only the latest one executes (clarified R1/R9).
    for execution_day in schedule:
        schedule[execution_day] = max(schedule[execution_day])

    shares = defaultdict(float)
    last_close = {}
    output = []
    for day in dates:
        current = prices[day]
        if day in schedule:
            target = targets[schedule[day]]
            # R4/R7: include only held shares that have an open today in spendable V.
            value_at_open = cash + sum(shares[ticker] * current[ticker][0] for ticker in sorted(current))
            tradable = sorted(current)
            for ticker in tradable:
                price_open = current[ticker][0]
                desired_weight = target.get(ticker, 0.0)
                desired_shares = desired_weight * value_at_open / price_open
                delta = desired_shares - shares[ticker]
                if delta:
                    notional = delta * price_open
                    fee = cost * abs(notional)
                    cash -= notional + fee
                    shares[ticker] = desired_shares
            # Held symbols absent from today's file retain shares and are not valued in V.

        for ticker in sorted(current):
            _, close = current[ticker]
            last_close[ticker] = close
        equity = cash + sum(shares[ticker] * last_close[ticker] for ticker in sorted(shares))
        output.append((day, equity))
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prices", required=True)
    parser.add_argument("--weights", required=True)
    parser.add_argument("--cash", required=True, type=float)
    parser.add_argument("--cost", required=True, type=float)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = simulate(read_prices(args.prices), read_weights(args.weights), args.cash, args.cost)
    destination = Path(args.out)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["date", "equity"])
        writer.writerows((day, f"{equity:.12f}") for day, equity in result)


if __name__ == "__main__":
    main()
