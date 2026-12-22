from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

INPUT = (
    ROOT
    / "data/raw/udiff/RELIANCE"
    / "RELIANCE_2021-12-22_2026-12-22.csv"
)

OUTPUT_DIR = ROOT / "data/processed"
OUTPUT = OUTPUT_DIR / "RELIANCE_daily_prices.csv"

REQUIRED_COLUMNS = [
    "Symbol",
    "Series",
    "Date",
    "Open Price",
    "High Price",
    "Low Price",
    "Close Price",
    "Total Traded Quantity",
]


def main():
    if not INPUT.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT}")

    df = pd.read_csv(INPUT)

    # NSE CSV headers contain trailing spaces.
    df.columns = df.columns.str.strip()

    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    # Keep only the requested equity series.
    df = df[
        (df["Symbol"].astype(str).str.strip() == "RELIANCE")
        & (df["Series"].astype(str).str.strip() == "EQ")
    ].copy()

    # Convert NSE date format, e.g. 21-Dec-2026.
    df["Date"] = pd.to_datetime(
        df["Date"].astype(str).str.strip(),
        format="%d-%b-%Y",
        errors="raise"
    )

    # NSE numeric fields may contain Indian comma separators.
    numeric_columns = [
        "Open Price",
        "High Price",
        "Low Price",
        "Close Price",
        "Total Traded Quantity",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column].astype(str).str.replace(",", "", regex=False),
            errors="raise"
        )

    result = pd.DataFrame({
        "date": df["Date"].dt.strftime("%Y-%m-%d"),
        "ticker": df["Symbol"].astype(str).str.strip(),
        "open": df["Open Price"],
        "high": df["High Price"],
        "low": df["Low Price"],
        "close": df["Close Price"],
        "volume": df["Total Traded Quantity"],
    })

    result = result.sort_values(
        ["date", "ticker"]
    ).reset_index(drop=True)

    # Data quality checks.
    if result.isnull().any().any():
        raise ValueError("Missing values found.")

    if result.duplicated(["date", "ticker"]).any():
        raise ValueError("Duplicate date-ticker records found.")

    if (result[["open", "high", "low", "close"]] <= 0).any().any():
        raise ValueError("Non-positive price found.")

    if (
        (result["high"] < result[["open", "low", "close"]].max(axis=1))
        | (result["low"] > result[["open", "high", "close"]].min(axis=1))
    ).any():
        raise ValueError("Invalid OHLC relationship found.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT, index=False)

    print("Processing successful!")
    print(f"Stock: RELIANCE")
    print(f"Records: {len(result)}")
    print(f"First date: {result['date'].min()}")
    print(f"Last date: {result['date'].max()}")
    print(f"Columns: {list(result.columns)}")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
