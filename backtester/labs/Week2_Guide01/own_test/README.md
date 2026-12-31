cat > own_test/README.md <<'EOF'
# NSE 50-Stock Quantitative Trading Experiment

**Project:** SINGULARITY – Quant Trading System  
**Module:** Multi-Stock Backtester  
**Experiment:** Historical Strategy Comparison  
**Dataset:** NSE 50 Stocks – Approximately 5 Years

---

## 1. Overview

This experiment evaluates two portfolio strategies using historical
daily stock price data for 50 stocks.

The objective is to compare a passive Buy and Hold strategy against
a basic Simple Moving Average (SMA) Crossover strategy using the
custom Python backtesting engine.

The experiment evaluates:

- Final portfolio equity
- Total return
- Compound Annual Growth Rate (CAGR)
- Maximum drawdown
- Annualized Sharpe ratio
- Number of executed trades (fills)

## 2. Dataset

**File:** `nse_5y_50_stocks.csv`

| Property | Value |
|---|---:|
| Total records | 61,800 |
| Number of stocks | 50 |
| Trading dates | 1,236 |
| Start date | 2021-12-22 |
| End date | 2026-12-22 |
| Duplicate date-ticker records | 0 |
| Missing values | 0 |
| Non-positive prices | 0 |

The dataset contains daily OHLCV observations for 50 stocks.

## 3. Experiment Configuration

| Parameter | Value |
|---|---:|
| Initial capital | ₹5,00,000 |
| Transaction fee | 0.1% |
| Slippage | 0% |
| Execution | Whole shares |
| Annualization factor | 252 trading days |
| Risk-free rate | 0% |
| Backtesting engine | `my_engine.py` |

The experiment uses the same initial capital and transaction-cost
assumptions for both strategies.

## 4. Strategies

### 4.1 Buy and Hold

- Each stock receives a target allocation of 1.6%.
- The initial allocation is executed on the first eligible date.
- No subsequent rebalancing is performed.
- Unallocated capital remains in cash.

### 4.2 SMA Crossover

- Calculate a 2-day SMA using closing prices.
- Calculate a 3-day SMA using closing prices.
- If SMA(2) > SMA(3), target allocation is 1.6%.
- Otherwise, target allocation is 0%.
- Target allocations change when the signal changes.
- Unallocated capital remains in cash.

## 5. Running the Experiment

Run these commands from the `Week2_Guide01` directory.

### Generate Buy and Hold backtest results

```bash
python3 my_engine.py own_test/nse_5y_50_stocks.csv own_test/hold_50.csv 0.001 0 > own_test/hold_results.txt