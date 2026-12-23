# RELIANCE — Five-Day Account Replay (Lab 1 Own Data)

## Project Information

- **Project:** SINGULARITY — Quant Trading System
- **Lab:** Week 1 — Lab 1 Own Data
- **Owner:** Darshil Prajapati
- **Validator:** Darshil Prajapati
- **Stock:** RELIANCE (NSE)

## Dataset

- **Source:** Project Week 0 NSE historical market dataset.
- **Original file:** `data/processed/nse_5y_50_stocks.csv`
- **Selected input:** `input/lab_prices.csv`
- **Period:** 16 December 2026 – 22 December 2026
- **Trading sessions:** 5 consecutive sessions
- **Columns used:** `date`, `open`, `close`

The selected five trading sessions contain no split or bonus ex-date within the selected period.

## Trading Rule

A fixed buy-and-hold account replay is used.

| Trading Day | Action | Quantity |
|---|---|---:|
| Day 1 — 16 Dec | Buy at open | +5 shares |
| Day 2 — 17 Dec | Hold | 0 |
| Day 3 — 18 Dec | Hold | 0 |
| Day 4 — 21 Dec | Hold | 0 |
| Day 5 — 22 Dec | Sell at open | -5 shares |

## Account Configuration

| Parameter | Value |
|---|---:|
| Initial cash | ₹10,000 |
| Initial shares | 0 |
| Transaction fee | 0.1% |
| Trade plan | `[5, 0, 0, 0, -5]` |
| Execution price | Daily opening price |
| Valuation price | Daily closing price |

## Implementation

The Python backtester performs the following operations:

1. Loads the selected stock's CSV data.
2. Validates required columns, row count, dates and prices.
3. Rejects duplicate and unsorted dates.
4. Executes the predefined trading plan.
5. Calculates transaction fees and updates cash and shares.
6. Calculates daily account equity.
7. Calculates simple and logarithmic daily returns.
8. Saves the output to `actual.txt`.

### Equity Calculation

`Equity = Cash + (Shares × Closing Price)`

### Transaction Fee

`Fee = abs(Trade Quantity) × Opening Price × 0.001`

## Execution

**Python version:** 3.13.7

Run from the repository root:

```bash
.venv/bin/python backtester/labs/week1_own_data/solution.py
```

The program prints the daily account replay and automatically saves it to `actual.txt`.

## Expected Results

- **Starting capital:** ₹10,000.00
- **Final equity:** ₹9,817.98
- **Net P&L:** -₹182.02
- **Total transaction fees:** ₹12.52
- **Final shares:** 0

## Validation

Baseline output was compared against `expected/expected.txt`.

```bash
diff -u expected/expected.txt actual.txt
```

**Result:** Exact match.

Six unit tests were executed successfully:

- Baseline output comparison
- Insufficient cash rejection
- Invalid zero price rejection
- Duplicate date rejection
- Trade-plan length validation
- Unsorted date rejection

See `VALIDATION.md` for the detailed validation report.

## Limitations

- Single stock and five trading sessions only.
- Fixed trading rule; no alpha or signal generation.
- No slippage, bid-ask spread, taxes or partial fills.
- No claim of strategy profitability.
- Full historical corporate-action adjustment methodology has not yet been independently verified.

---

**Prepared by:** Darshil Prajapati  
**Project:** SINGULARITY — Quant Trading System