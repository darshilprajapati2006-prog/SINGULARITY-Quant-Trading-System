
import pandas as pd

# Load processed dataset
df = pd.read_csv("data/processed/nse_daily_prices.csv")

# 1. Check required columns
required_columns = [
    "date", "ticker", "open", "high",
    "low", "close", "volume"
]

assert list(df.columns) == required_columns, "Invalid columns!"

# 2. Check missing values
assert not df.isnull().any().any(), "Missing values found!"

# 3. Check duplicate records
assert not df.duplicated(subset=["date", "ticker"]).any(), "Duplicate records found!"

# 4. Check invalid prices
assert (df[["open", "high", "low", "close"]] > 0).all().all(), "Invalid prices found!"

# 5. Check OHLC consistency
assert (df["high"] >= df["low"]).all(), "High is less than Low!"
assert (df["high"] >= df["open"]).all(), "High is less than Open!"
assert (df["high"] >= df["close"]).all(), "High is less than Close!"

print("All data quality checks passed!")
print("Total records:", len(df))
