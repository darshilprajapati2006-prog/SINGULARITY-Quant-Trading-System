
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

UNIVERSE_FILE = ROOT / "data/manifests/stock_universe.csv"
DATA_FILE = ROOT / "data/processed/nse_5y_50_stocks.csv"
REPORT_FILE = ROOT / "data/metadata/historical_data_quality_report.csv"

EXPECTED_COLUMNS = [
    "date", "ticker", "open",
    "high", "low", "close", "volume"
]

START_DATE = pd.Timestamp("2021-12-22")
END_DATE = pd.Timestamp("2026-12-22")


def main():
    universe = pd.read_csv(UNIVERSE_FILE)
    expected_tickers = set(universe["ticker"].astype(str))

    df = pd.read_csv(DATA_FILE)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    report = []

    for ticker in sorted(expected_tickers):
        stock = df[df["ticker"] == ticker].copy()

        if stock.empty:
            report.append({
                "ticker": ticker,
                "records": 0,
                "first_date": None,
                "last_date": None,
                "duplicate_dates": 0,
                "missing_values": 0,
                "invalid_ohlc": 0,
                "negative_volume": 0,
                "status": "FAIL"
            })
            continue

        duplicate_dates = int(stock["date"].duplicated().sum())
        missing_values = int(stock[EXPECTED_COLUMNS].isna().sum().sum())

        invalid_ohlc = int((
            (stock["open"] <= 0)
            | (stock["high"] <= 0)
            | (stock["low"] <= 0)
            | (stock["close"] <= 0)
            | (stock["high"] < stock[["open", "low", "close"]].max(axis=1))
            | (stock["low"] > stock[["open", "high", "close"]].min(axis=1))
        ).sum())

        negative_volume = int((stock["volume"] < 0).sum())

        first_date = stock["date"].min()
        last_date = stock["date"].max()

        date_range_ok = (
            pd.notna(first_date)
            and pd.notna(last_date)
            and first_date <= START_DATE
            and last_date >= END_DATE
        )

        passed = (
            duplicate_dates == 0
            and missing_values == 0
            and invalid_ohlc == 0
            and negative_volume == 0
            and date_range_ok
        )

        report.append({
            "ticker": ticker,
            "records": len(stock),
            "first_date": first_date.date() if pd.notna(first_date) else None,
            "last_date": last_date.date() if pd.notna(last_date) else None,
            "duplicate_dates": duplicate_dates,
            "missing_values": missing_values,
            "invalid_ohlc": invalid_ohlc,
            "negative_volume": negative_volume,
            "status": "PASS" if passed else "REVIEW"
        })

    result = pd.DataFrame(report)

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(REPORT_FILE, index=False)

    print("\nHISTORICAL DATA QUALITY REPORT")
    print("=" * 45)
    print("Stocks checked:", len(result))
    print("Passed:", (result["status"] == "PASS").sum())
    print("Need review:", (result["status"] == "REVIEW").sum())
    print("Total records:", result["records"].sum())
    print("Report:", REPORT_FILE)


if __name__ == "__main__":
    main()
