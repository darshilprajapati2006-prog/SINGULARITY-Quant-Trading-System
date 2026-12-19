
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parents[2]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

INPUT_FILE = RAW_DIR / "BhavCopy_NSE_CM_0_0_0_20261218_F_0000.csv"
OUTPUT_FILE = PROCESSED_DIR / "nse_daily_prices.csv"


def process_bhavcopy():

    print("Starting NSE Bhavcopy processing...")

    # Check input file
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"File not found: {INPUT_FILE}")

    # Read original CSV
    df = pd.read_csv(INPUT_FILE)

    print(f"Original rows: {len(df)}")

    # Required NSE columns
    required_columns = [
        "TradDt",
        "TckrSymb",
        "SctySrs",
        "OpnPric",
        "HghPric",
        "LwPric",
        "ClsPric",
        "TtlTradgVol"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Keep only Equity series
    df = df[df["SctySrs"].astype(str).str.strip() == "EQ"].copy()

    print(f"Equity rows: {len(df)}")

    # Select and rename columns
    df = df[required_columns].copy()
    df = df.drop(columns=["SctySrs"])

    df = df.rename(columns={
        "TradDt": "date",
        "TckrSymb": "ticker",
        "OpnPric": "open",
        "HghPric": "high",
        "LwPric": "low",
        "ClsPric": "close",
        "TtlTradgVol": "volume"
    })

    # Standardize date
    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    ).dt.strftime("%Y-%m-%d")

    # Convert numeric columns
    price_columns = ["open", "high", "low", "close"]

    for column in price_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["volume"] = pd.to_numeric(df["volume"], errors="coerce")

    # Remove invalid records
    df = df.dropna(
        subset=["date", "ticker", "open", "high", "low", "close", "volume"]
    )

    # Basic price validation
    valid_prices = (
        (df["open"] > 0) &
        (df["high"] > 0) &
        (df["low"] > 0) &
        (df["close"] > 0) &
        (df["low"] <= df["open"]) &
        (df["low"] <= df["close"]) &
        (df["high"] >= df["open"]) &
        (df["high"] >= df["close"]) &
        (df["volume"] >= 0)
    )

    invalid_count = (~valid_prices).sum()

    if invalid_count:
        print(f"Warning: {invalid_count} invalid records found.")

    df = df[valid_prices].copy()

    # Check duplicate date-ticker combinations
    duplicates = df.duplicated(subset=["date", "ticker"])

    if duplicates.any():
        raise ValueError("Duplicate date-ticker records detected.")

    # Sort records
    df = df.sort_values(["date", "ticker"])

    # Create output directory
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Export standardized data
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nProcessing completed successfully!")
    print(f"Final rows: {len(df)}")
    print(f"Output file: {OUTPUT_FILE}")
    print("\nFinal columns:")
    print(df.columns.tolist())


if __name__ == "__main__":
    process_bhavcopy()
