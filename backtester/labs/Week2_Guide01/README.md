# Week 2 – Multi-Stock Backtester

**Project:** SINGULARITY – Quant Trading System  
**Module:** Backtester | Week 2, Guide 01  
**Owner:** Darshil Prajapati  
**Validator:** Bharat Lal Pal  
**Language:** Python 3.13  
**Status:** Implementation Complete | 13/13 Validation Checks Passed

---

## 1. Overview

This project implements a multi-stock daily backtesting engine that simulates portfolio execution using historical stock prices and target portfolio weights.

The engine calculates target share quantities using closing prices, executes pending orders at the next trading day's opening prices, applies transaction fees and slippage, and tracks daily cash and portfolio equity.

The implementation follows the provided Contract 1 specification and supports different portfolio allocation strategies through CSV-based target weights.

### Key Features

| Feature | Description |
|---|---|
| Multi-stock support | Handles multiple stocks within a fixed ticker universe |
| Daily portfolio tracking | Tracks cash, holdings and closing equity |
| Target-weight allocation | Converts portfolio weights into whole-share quantities |
| Next-day execution | Executes orders at the next trading day's opening price |
| Transaction fees | Applies fees to both buy and sell transactions |
| Slippage | Adjusts execution prices based on trade direction |
| Sell-first execution | Processes sell orders before buy orders |
| Cash management | Limits purchases according to available cash |
| Input validation | Detects duplicate, missing and invalid input data |
| Deterministic output | Produces consistent `FILL` and `DAY` records |

---

## 2. Project Structure

```text
Week2_Guide01/
│
├── reference/
│   └── replay.py
│
├── tests/
│   ├── base/
│   ├── cap/
│   ├── cross/
│   ├── duplicate/
│   ├── free/
│   ├── future/
│   ├── hold/
│   ├── missing/
│   ├── overweight/
│   ├── shuffle/
│   ├── stress/
│   └── changed_close/
│
├── expected/
│   ├── base.txt
│   ├── hold.txt
│   └── cross.txt
│
├── prices.csv
├── weights.csv
├── hold.csv
├── cross.csv
├── worksheet.csv
│
├── strategy
├── verify.py
├── my_engine.py
│
├── DESIGN.md
├── VALIDATION.md
└── README.md
```

---

## 3. Requirements

| Requirement | Details |
|---|---|
| Programming language | Python |
| Python version | Python 3.13 |
| External dependencies | None |
| Operating system | macOS, Linux or Windows |
| Execution environment | Terminal |

The implementation uses Python standard-library modules, so no additional package installation is required.

---

## 4. Input Data Format

The engine accepts two CSV files:

1. Historical stock prices.
2. Target portfolio weights.

### 4.1 Historical Prices – `prices.csv`

| Column | Description |
|---|---|
| `date` | Trading date |
| `ticker` | Stock symbol |
| `open` | Opening price |
| `high` | Highest price |
| `low` | Lowest price |
| `close` | Closing price |
| `volume` | Trading volume |

Example:

```csv
date,ticker,open,high,low,close,volume
2026-01-05,A,98,101,97,100,1200
2026-01-05,B,51,52,49,50,900
2026-01-06,A,102,111,101,110,1100
2026-01-06,B,49,50,47,48,800
```

### 4.2 Target Weights – `weights.csv`

| Column | Description |
|---|---|
| `date` | Date when the target allocation is decided |
| `ticker` | Stock symbol |
| `target_weight` | Desired portfolio allocation |

Example:

```csv
date,ticker,target_weight
2026-01-05,A,0.4
2026-01-05,B,0.3
2026-01-06,A,0
2026-01-06,B,0.6
```

Target weights must be non-negative and their total must not exceed 1.

The unallocated portion of the portfolio remains in cash.

---

## 5. Running the Reference Engine

The reference engine is provided for comparison and verification.

### Python

```bash
python3 reference/replay.py prices.csv weights.csv 0.001 0
```

### R

```bash
Rscript reference/replay.R prices.csv weights.csv 0.001 0
```

### C++

```bash
g++ -std=c++17 reference/replay.cpp -o demo
./demo prices.csv weights.csv 0.001 0
```

### Rust

```bash
rustc reference/replay.rs -o rustdemo
./rustdemo prices.csv weights.csv 0.001 0
```

The last two arguments represent the transaction fee rate and slippage rate.

| Parameter | Example | Meaning |
|---|---:|---|
| Fee | `0.001` | 0.1% transaction fee |
| Slippage | `0` | No execution-price adjustment |

---

## 6. Running the Custom Engine

The custom implementation is available in `my_engine.py`.

### Default execution

```bash
python3 my_engine.py prices.csv weights.csv
```

### Custom fee and slippage

```bash
python3 my_engine.py prices.csv weights.csv 0.001 0
```

### Example with slippage

```bash
python3 my_engine.py prices.csv weights.csv 0.001 0.002
```

### Command Arguments

| Argument | Description |
|---|---|
| `prices.csv` | Historical price data |
| `weights.csv` | Target portfolio weights |
| `fee` | Transaction fee rate |
| `slippage` | Slippage rate |

Default values:

| Parameter | Default |
|---|---:|
| Initial cash | 1000.00 |
| Fee rate | 0.001 |
| Slippage rate | 0.0 |

---

## 7. Strategy Generation

The project separates strategy generation from trade execution.

The `strategy` program generates target-weight CSV files that can be passed to the backtesting engine.

Two example strategies are provided.

### 7.1 Hold Strategy

The Hold strategy allocates 40% of the portfolio to each stock on the first trading day and keeps the target allocation unchanged.

```bash
python3 strategy --data prices.csv --out myhold.csv
```

| Parameter | Allocation |
|---|---:|
| Stock A | 40% |
| Stock B | 40% |
| Cash | 20% |

This strategy provides a simple passive benchmark.

### 7.2 SMA Crossover Strategy

The Cross strategy uses a comparison between two-day and three-day Simple Moving Averages of closing prices.

```bash
python3 strategy --data prices.csv --out mycross.csv --mode cross
```

| Condition | Target Weight |
|---|---:|
| 2-day SMA > 3-day SMA | 40% |
| 2-day SMA <= 3-day SMA | 0% |

Each stock has an independent allocation slot. An inactive stock's allocation remains in cash.

### Strategy Comparison

| Strategy | Trading Logic | Objective |
|---|---|---|
| Hold | Fixed target allocation | Passive benchmark |
| Cross | 2-day vs 3-day SMA | Basic momentum-based allocation |
| Custom weights | User-defined target weights | Flexible portfolio testing |

---

## 8. Backtesting Execution Logic

The engine follows a daily execution process.

| Step | Operation |
|---|---|
| 1 | Load historical prices and target weights |
| 2 | Validate input data |
| 3 | Execute previously calculated pending sell orders |
| 4 | Execute pending buy orders using available cash |
| 5 | Apply transaction fees and slippage |
| 6 | Update cash and stock holdings |
| 7 | Calculate closing portfolio equity |
| 8 | Calculate new target share quantities if weights are provided |
| 9 | Store target quantities for the next trading day |

### Target Share Calculation

```text
Target Shares = floor(
    Closing Equity * Target Weight / Closing Price
)
```

### Order Quantity

```text
Order Quantity = Target Shares - Current Shares
```

| Order Quantity | Action |
|---|---|
| Positive | Buy shares |
| Negative | Sell shares |
| Zero | No trade |

### Execution Priority

| Priority | Operation |
|---|---|
| 1 | Sell orders |
| 2 | Buy orders |
| 3 | Alphabetical ticker order within each category |

Selling first allows the proceeds from sales to fund purchases on the same trading day.

---

## 9. Transaction Costs

### Transaction Fee

```text
Fee = abs(Shares Traded) * Fill Price * Fee Rate
```

### Slippage

| Transaction | Execution Price |
|---|---|
| Buy | Open Price × (1 + Slippage) |
| Sell | Open Price × (1 - Slippage) |

### Cash Update

```text
Cash = Cash - (Shares Traded * Fill Price) - Fee
```

Fees are charged on both purchases and sales.

---

## 10. Output Format

The engine generates two types of output records.

### 10.1 FILL

Represents an executed transaction.

```text
FILL date ticker shares price fee
```

| Field | Description |
|---|---|
| `date` | Execution date |
| `ticker` | Stock symbol |
| `shares` | Number of shares traded |
| `price` | Actual execution price |
| `fee` | Transaction fee |

A negative share quantity represents a sale.

### 10.2 DAY

Represents the daily portfolio status.

```text
DAY date cash equity
```

| Field | Description |
|---|---|
| `date` | Trading date |
| `cash` | Available cash after executions |
| `equity` | Total portfolio value at closing prices |

### Equity Calculation

```text
Equity = Cash + Sum(Shares Held * Closing Price)
```

---

## 11. Testing and Validation

The custom engine is tested using the provided Contract 1 validation suite.

### Validation Command

```bash
python3 verify.py "$(which python3)" my_engine.py
```

### Validation Results

| Test Case | Purpose | Result |
|---|---|---|
| Base | Standard portfolio execution | PASS |
| Cap | Insufficient cash handling | PASS |
| Cross | SMA crossover strategy execution | PASS |
| Duplicate | Duplicate input detection | PASS |
| Free | Zero transaction cost scenario | PASS |
| Future | Invalid future weight date detection | PASS |
| Hold | Buy-and-hold strategy execution | PASS |
| Missing | Missing price data detection | PASS |
| Overweight | Total target weight validation | PASS |
| Shuffle | Input row-order independence | PASS |
| Stress | Stress scenario execution | PASS |
| Changed close, unchanged past | Historical result consistency | PASS |

<badge color="success">13/13 checks passed</badge>

The provided validator confirmed that the custom engine matches the expected Contract 1 behaviour across all supplied test cases.

Additional manual and independently reviewed tests are documented in `VALIDATION.md`.

---

## 12. Limitations and Assumptions

This implementation follows the simplified assumptions of the provided lab.

| Area | Current Behaviour |
|---|---|
| Stock universe | Fixed ticker universe |
| Stock prices | Price available for every stock on every trading day |
| Fractional shares | Not supported |
| Dividends | Not modelled |
| Stock splits | Not modelled |
| Delistings | Not modelled |
| Borrowing | Not supported |
| Volume limits | Not modelled |
| Order execution | Next trading day's opening price |
| Portfolio valuation | Closing prices |

These limitations are intentional and consistent with the Contract 1 specification.

---

## 13. Documentation

| File | Purpose |
|---|---|
| `README.md` | Project overview and usage instructions |
| `DESIGN.md` | Architecture, execution logic and design decisions |
| `VALIDATION.md` | Test predictions, actual results and validation record |
| `my_engine.py` | Custom backtesting engine |
| `strategy` | Target-weight strategy generator |
| `verify.py` | Automated validation utility |

---

## 14. Future Improvements

Potential extensions beyond the current lab specification include:

- Support for dynamic stock universes.
- Portfolio performance metrics such as Sharpe ratio, maximum drawdown and CAGR.
- Risk-based position sizing.
- More advanced technical and quantitative strategies.
- Benchmark comparison and portfolio analytics.
- Improved transaction-cost and market-impact modelling.
- Integration with larger historical market datasets.

---

## 15. Conclusion

The Week 2 multi-stock backtester establishes the execution foundation for the SINGULARITY Quant Trading System.

It provides a deterministic framework for converting target portfolio weights into executable trades while managing cash, holdings, fees, slippage and daily equity.

By separating strategy generation from execution, the system can evaluate multiple portfolio strategies using a common and reusable backtesting engine.

**Implementation:** Darshil Prajapati  
**Independent Validator:** Bharat Lal Pal