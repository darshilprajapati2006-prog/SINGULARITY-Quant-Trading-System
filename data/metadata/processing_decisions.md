
# Data Processing Decisions

## 1. Data Source

Historical daily stock price data was collected using Yahoo Finance
through the yfinance Python library for 50 selected NSE-listed stocks.

## 2. Historical Coverage

- Start date: 2021-12-22
- End date: 2026-12-22
- Frequency: Daily
- Stocks: 50
- Total records: 61,800

## 3. Dataset Format

The consolidated dataset is stored in CSV format.

Reason:
- Human-readable and easy to inspect.
- Compatible with Python and pandas.
- Convenient for validation and exchange between project components.

## 4. Dataset Schema

| Column | Description |
|---|---|
| date | Trading date |
| ticker | Stock symbol |
| open | Opening price |
| high | Highest price |
| low | Lowest price |
| close | Closing price |
| volume | Trading volume |

## 5. Price Adjustment

The downloader uses the configured yfinance adjustment
setting. The downloaded OHLC values are retained without
applying a second manual adjustment.

## 6. Cleaning and Processing

- Standardized column names.
- Converted dates and numeric fields.
- Removed invalid records.
- Removed duplicate date-ticker combinations.
- Sorted records by date and ticker.
- Combined individual stock files into one dataset.

## 7. Validation

The historical data validation script checked:

- Record availability for all 50 stocks.
- Missing values.
- Duplicate dates.
- Invalid OHLC relationships.
- Negative volume.
- Historical date coverage.

Final result: 50 stocks passed the implemented validation checks.

## 8. Limitations

Passing structural validation does not independently prove
that every expected NSE trading session is present.

Historical price accuracy and corporate-action adjustments
depend on the upstream data provider and require separate
verification.
