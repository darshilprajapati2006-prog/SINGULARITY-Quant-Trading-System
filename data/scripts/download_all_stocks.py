from pathlib import Path
import pandas as pd
import yfinance as yf
import time

ROOT = Path(__file__).resolve().parents[2]
UNIVERSE = ROOT / "data/manifests/stock_universe.csv"
RAW_DIR = ROOT / "data/raw/stocks"

START_DATE = "2021-12-22"
END_DATE = "2026-12-23"  # End date is exclusive

def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stocks = pd.read_csv(UNIVERSE)

    success = []
    failed = []

    for ticker in stocks["ticker"]:
        symbol = f"{ticker}.NS"
        output = RAW_DIR / f"{ticker}.csv"

        print(f"\nDownloading {symbol}...")

        try:
            df = yf.download(
                symbol,
                start=START_DATE,
                end=END_DATE,
                auto_adjust=True,
                progress=False,
                threads=False
            )

            if df.empty:
                failed.append(ticker)
                print("No data returned.")
                continue

            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            df = df.reset_index()
            df = df.rename(columns={
                "Date": "date",
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume"
            })

            df["ticker"] = ticker
            df = df[["date", "ticker", "open", "high",
                     "low", "close", "volume"]]

            df.to_csv(output, index=False)
            success.append(ticker)

            print(f"Saved {len(df)} rows.")

            time.sleep(1)

        except Exception as error:
            failed.append(ticker)
            print(f"Failed: {error}")

    print("\nDOWNLOAD SUMMARY")
    print("Successful:", len(success))
    print("Failed:", len(failed))
    print("Failed tickers:", failed)

if __name__ == "__main__":
    main()
