
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

UNIVERSE = ROOT / "data/manifests/stock_universe.csv"
RAW_DIR = ROOT / "data/raw/stocks"
OUTPUT = ROOT / "data/processed/nse_5y_50_stocks.csv"

COLUMNS = [
    "date", "ticker", "open",
    "high", "low", "close", "volume"
]


def load_stock_file(file, ticker):

    # Detect Yahoo Finance MultiIndex CSV format
    preview = pd.read_csv(file, header=None, nrows=3)

    if (
        len(preview) >= 2
        and str(preview.iloc[0, 0]).strip() == "Price"
        and str(preview.iloc[1, 0]).strip() == "Ticker"
    ):
        df = pd.read_csv(file, header=[0, 1], index_col=0)

        fields = {
            str(col[0]).strip().lower(): col
            for col in df.columns
        }

        required = ["open", "high", "low", "close", "volume"]

        if not all(field in fields for field in required):
            raise ValueError("Missing required Yahoo Finance columns")

        part = pd.DataFrame({
            "date": df.index,
            "ticker": ticker,
            "open": df[fields["open"]].values,
            "high": df[fields["high"]].values,
            "low": df[fields["low"]].values,
            "close": df[fields["close"]].values,
            "volume": df[fields["volume"]].values
        })

    else:
        # Handle normal single-header CSV files
        df = pd.read_csv(file)
        df.columns = df.columns.astype(str).str.strip()

        # Handle already-normalized CSV files
        if set(COLUMNS).issubset(df.columns):
            part = df[COLUMNS].copy()
            part["ticker"] = ticker
            return part
        
        mapping = {
            "date": "Date",
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume"
        }

        # Also support NSE Bhavcopy column names
        if "Open Price" in df.columns:
            mapping = {
                "date": "Date",
                "open": "Open Price",
                "high": "High Price",
                "low": "Low Price",
                "close": "Close Price",
                "volume": "Total Traded Quantity"
            }

        if not all(v in df.columns for v in mapping.values()):
            raise ValueError("Unexpected CSV columns")

        part = pd.DataFrame({
            "date": df[mapping["date"]],
            "ticker": ticker,
            "open": df[mapping["open"]],
            "high": df[mapping["high"]],
            "low": df[mapping["low"]],
            "close": df[mapping["close"]],
            "volume": df[mapping["volume"]]
        })

    part["date"] = pd.to_datetime(part["date"], errors="coerce")

    for col in ["open", "high", "low", "close", "volume"]:
        part[col] = pd.to_numeric(part[col], errors="coerce")

    return part[COLUMNS]


def main():

    stocks = pd.read_csv(UNIVERSE)

    frames = []
    missing = []
    failed = []

    print("STARTING 50 STOCK DATA PROCESSING\n")

    for ticker in stocks["ticker"].astype(str):

        file = RAW_DIR / f"{ticker}.csv"

        if not file.exists():
            missing.append(ticker)
            print(f"MISSING: {ticker}")
            continue

        try:
            part = load_stock_file(file, ticker)

            if part.empty:
                failed.append(ticker)
                print(f"EMPTY: {ticker}")
                continue

            frames.append(part)

            print(f"SUCCESS: {ticker} | Rows: {len(part)}")

        except Exception as error:
            failed.append(ticker)
            print(f"FAILED: {ticker} | {error}")

    if not frames:
        raise RuntimeError("No valid stock files found.")

    result = pd.concat(frames, ignore_index=True)

    # Standardize date format
    result["date"] = pd.to_datetime(
        result["date"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = ["open", "high", "low", "close", "volume"]

    for col in numeric_columns:
        result[col] = pd.to_numeric(result[col], errors="coerce")

    # Remove invalid rows
    result = result.dropna(subset=COLUMNS)

    # Remove duplicates
    result = result.drop_duplicates(
        subset=["date", "ticker"]
    )

    # Sort data
    result = result.sort_values(
        ["date", "ticker"]
    ).reset_index(drop=True)

    # Validate OHLC values
    invalid = (
        (result["open"] <= 0)
        | (result["high"] <= 0)
        | (result["low"] <= 0)
        | (result["close"] <= 0)
        | (result["volume"] < 0)
        | (result["high"] < result[["open", "low", "close"]].max(axis=1))
        | (result["low"] > result[["open", "high", "close"]].min(axis=1))
    )

    if invalid.any():
        raise ValueError(
            f"Found {invalid.sum()} invalid OHLCV records."
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT, index=False)

    print("\n" + "=" * 45)
    print("PROCESSING COMPLETE")
    print("=" * 45)

    print("Stocks processed:", result["ticker"].nunique())
    print("Total rows:", len(result))
    print("Missing files:", missing)
    print("Failed files:", failed)
    print("First date:", result["date"].min())
    print("Last date:", result["date"].max())
    print("Columns:", list(result.columns))
    print("Output:", OUTPUT)


if __name__ == "__main__":
    main()
