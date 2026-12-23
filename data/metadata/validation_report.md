# Data Pipeline — Validation Report

## 1. Dataset Overview

| Attribute | Result |
|---|---|
| Dataset | NSE 5-Year Historical Equity Data |
| Stocks processed | 50 |
| Total records | 61,799 |
| Start date | 2021-12-22 |
| End date | 2026-12-22 |
| Output format | CSV |
| Output file | `data/processed/nse_5y_50_stocks.csv` |
| Columns | date, ticker, open, high, low, close, volume |

## 2. Processing Results

- Successfully processed: 50 stocks
- Missing files: 0
- Failed files: 0
- RELIANCE and other stock files were successfully loaded.
- TMPV contains 1,235 records; the other 49 stocks contain 1,236 records each.

## 3. Automated Data Quality Tests

Test command:

```bash
.venv/bin/python -m pytest data/tests/test_data_quality.py -v
```

### Test Results

| Test Case | Result |
|---|---|
| Dataset is not empty | PASSED |
| Exact expected columns | PASSED |
| 50 unique stocks | PASSED |
| No missing values | PASSED |
| No duplicate records | PASSED |
| Numeric columns are valid | PASSED |
| Prices are positive | PASSED |
| OHLC relationships are valid | PASSED |
| Volume is non-negative | PASSED |
| Dates are valid | PASSED |
| Dataset is sorted | PASSED |

**Total: 11 passed, 0 failed.**

## 4. Output

The combined dataset is generated at:

`data/processed/nse_5y_50_stocks.csv`

The dataset contains 61,799 rows and 7 columns.

## 5. Validation Limitations

Passing automated tests confirms the implemented structural and numerical checks. It does not independently establish historical price accuracy, corporate-action adjustment correctness, or completeness against the official NSE trading calendar.

These checks require separate verification before using the dataset for final backtesting.

## 6. Reproducibility

To reproduce the dataset:

```bash
python data/scripts/download_all_stocks.py
python data/scripts/process_all_stocks.py
.venv/bin/python -m pytest data/tests/test_data_quality.py -v
```

All required Python dependencies should be installed using the repository's dependency file.
