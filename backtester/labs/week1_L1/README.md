# Five-Day Account Replay — Lab 1

**Owner:** Darshil Prajapati  
**Validator:** Darshil Prajapati

## Dataset

- **Input:** `input/lab_prices.csv`
- **Source:** Senior-provided Genesis 2.0 Week 1 Lab 1 dataset
- **Period:** 2026-01-05 to 2026-01-09
- **Rows:** 5 trading days
- **Columns used:** `date`, `open`, `close`
- **Instrument:** Single sample stock (ticker not provided in this lab dataset)

## Execution

- **Language:** Python
- **Python version:** 3.13.7
- **Run from repository root:**

```bash
.venv/bin/python backtester/labs/week1_L1/solution.py
```

## Trading Rule

- Starting cash: ₹1,000
- Starting shares: 0
- Day 1: No trade
- Day 2: Buy 5 shares at the opening price
- Days 3 and 4: Hold
- Day 5: Sell all 5 shares at the opening price
- Transaction fee: 0.1% of traded value on every buy and sale
- Orders are assumed to fill completely at the opening price.
- Shares are valued at the daily closing price.

## Output

The program writes the daily account replay to `actual.txt`.

Output columns:

`date trade shares fee cash equity simple_return_pct log_return_pct`

**Expected final equity:** ₹1,038.94  
**Expected profit:** ₹38.94

## Implementation Checks

The program checks:
- Required CSV columns are present.
- Exactly five rows are provided.
- Dates are valid, unique, and sorted chronologically.
- Opening and closing prices are finite and positive.
- Buying orders do not exceed available cash before the trade.
- Selling does not result in a negative share balance.

## Limitations

- Single instrument and five-day sample dataset.
- Fixed trade plan; no signal or alpha generation.
- No slippage, bid-ask spread, taxes, or partial fills.
- This exercise validates basic account accounting, not strategy profitability.

## Validation

See `VALIDATION.md` for the baseline comparison and tests A–E.
