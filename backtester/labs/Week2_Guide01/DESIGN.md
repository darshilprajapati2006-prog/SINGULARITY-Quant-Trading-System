# Backtester Design

**Owner:** Darshil Prajapati  
**Validator:** Bharat Lal Pal  
**Project:** SINGULARITY – Quant Trading System  
**Module:** Week 2 – Multi-Stock Backtester  
**Language:** Python 3.13  

## 1. The Path from Data to Equity

The backtester follows a daily portfolio execution process. It takes historical stock prices and target portfolio weights, calculates the required share quantities, executes pending orders at the next trading day's opening price, and calculates the portfolio's closing equity.

### System Flow

```text
          Historical Price Data
             (prices.csv)
                   |
                   v
          Target Portfolio Weights
             (weights.csv)
                   |
                   v
          Calculate Target Shares
       floor(Equity * Weight / Close)
                   |
                   v
           Store Pending Orders
                   |
                   v
         Next Trading Day Opens
                   |
                   v
        Execute Pending Orders
          (Sells First, Buys Next)
                   |
                   v
          Apply Slippage and Fees
                   |
                   v
           Update Cash and Shares
                   |
                   v
          Calculate Closing Equity
                   |
                   v
             Daily Output
           (FILL and DAY records)
```

The engine uses closing prices to calculate target share quantities but executes the resulting orders at the next available trading day's opening prices. This prevents the engine from using future price information when making execution decisions.

## 2. What the Engine Remembers Between Days

The engine maintains three important pieces of portfolio state:

### 2.1 Cash

- Initial cash is set to **1000.00**.
- Cash represents the available uninvested capital.
- It decreases when shares are purchased, including transaction fees.
- It increases when shares are sold, after deducting transaction fees.
- Cash is carried forward between trading days.

### 2.2 Shares Held

The engine maintains the number of shares owned for every ticker.

For example:

```python
held = {
    "A": 4,
    "B": 6
}
```

- Initially, all holdings are zero.
- Holdings increase after successful purchases.
- Holdings decrease after sales.
- Holdings are updated immediately after each executed fill.

### 2.3 Pending Target Shares

The engine stores the target number of shares calculated from the previous trading day's closing information.

```python
pending = {}
```

At the end of a trading day with a valid weight decision, target shares are calculated and stored for execution on the next trading day.

The pending order quantity is:

```text
Order Quantity = Target Shares - Currently Held Shares
```

A positive quantity represents a buy order, while a negative quantity represents a sell order.

### When Each Value Is Set

| State | When it is set or updated |
|---|---|
| Cash | Initially 1000.00; updated after every fill |
| Shares held | Initially zero; updated after every fill |
| Pending target shares | Calculated after the daily closing equity is determined |

## 3. Sizing and Rounding

The engine converts target portfolio weights into whole-share quantities using the portfolio's closing equity.

### Target Share Calculation

```text
Target Shares = floor(
    Closing Equity * Target Weight / Closing Price
)
```

The engine uses `math.floor()` because fractional shares are not supported in this backtester.

### Example

Assume:

- Closing equity = 1000
- Target weight = 40%
- Stock closing price = 100

```text
Target Investment = 1000 * 0.40 = 400

Target Shares = floor(400 / 100)
              = 4 shares
```

### Handling Insufficient Cash

The engine executes sell orders before buy orders so that cash received from sales can be used for purchases on the same trading day.

For each buy order, it checks how many whole shares can be purchased with the available cash, including transaction fees.

```python
affordable = math.floor(
    cash / (fill * (1 + fee)) + 1e-10
)

q = min(q, affordable)
```

If the available cash is insufficient to purchase the full target quantity, the engine buys only the affordable number of shares.

Any unexecuted quantity is not automatically carried forward as a pending order. A new target is calculated only when another valid weight decision is provided.

## 4. Costs: Fees and Slippage

The engine supports two transaction cost parameters:

- **Fee rate:** A percentage charged on the total transaction value.
- **Slippage rate:** A percentage adjustment to the execution price relative to the opening price.

### 4.1 Transaction Fees

Transaction fees are calculated as:

```text
Fee = Absolute Shares Traded * Fill Price * Fee Rate
```

Fees are charged on both purchases and sales.

The default fee rate is **0.001 (0.1%)** when no custom rate is supplied.

### 4.2 Slippage

Slippage adjusts the execution price depending on the transaction direction.

**Buy execution:**

```text
Fill Price = Open Price * (1 + Slippage)
```

**Sell execution:**

```text
Fill Price = Open Price * (1 - Slippage)
```

This models the additional cost of buying at a higher price and selling at a lower price.

### 4.3 Cash Update

After every fill:

```text
Cash = Cash - (Shares Traded * Fill Price) - Fee
```

For a sale, shares traded are negative. Therefore, subtracting the negative transaction value increases cash, while the fee still reduces it.

### 4.4 Order Execution Priority

The engine follows a deterministic execution order:

1. Execute all sell orders first.
2. Execute buy orders after sells.
3. Process tickers in alphabetical order (A-Z) within each category.
4. Apply slippage and transaction fees to every executed trade.
5. Update cash and holdings immediately after each fill.

This order allows proceeds from sales to become available before buy orders are processed.

## 5. Edge Cases and Validation

The engine performs input validation to prevent invalid portfolio states and inconsistent market data.

### 5.1 Exits

When a stock's target weight becomes zero, its target share quantity becomes zero.

The engine calculates the required sell quantity and executes the exit at the next trading day's opening price.

### 5.2 Days with No Decision

If a date has no corresponding target weights, no new target orders are generated.

Existing holdings remain unchanged unless there are previously pending orders to execute at that day's open.

### 5.3 Last Trading Day's Decision

A target decision generated after the final trading day's close is stored as pending shares, but it is never executed because the dataset contains no subsequent trading day.

This is intentional because the engine does not execute orders using the same day's closing price.

### 5.4 Missing Prices

Every trading day must contain exactly one price row for every ticker identified in the initial trading day.

If a ticker's price is missing on any trading day, the engine stops with an error.

The engine also checks that opening and closing prices are positive and finite.

### 5.5 Duplicate Rows

Duplicate date-ticker combinations in either the price or weight CSV are rejected.

This ensures that each stock has only one price record and one target weight record per relevant date.

### 5.6 Missing or Invalid Weight Decisions

On every date containing a weight decision:

- Every ticker must be listed exactly once.
- Negative weights are rejected.
- Non-finite weights are rejected.
- The sum of target weights must not exceed 1, allowing a small floating-point tolerance.

### 5.7 New or Removed Stocks

The engine assumes a fixed universe of stocks throughout the dataset.

- A new ticker appearing after the first trading day causes a validation error.
- A ticker missing from a later trading day also causes a validation error.
- Adding or removing stocks requires a revised input dataset and corresponding universe-handling logic.

### 5.8 Insufficient Cash

When cash is insufficient for a complete purchase, the engine reduces the buy quantity to the maximum affordable whole-share amount.

It does not allow cash to become negative through a buy execution.

## 6. Changes from the Guide

The implementation follows the reference engine's Contract 1 execution behaviour and output format.

The following implementation details were added or made more explicit:

| Area | Implementation |
|---|---|
| CSV validation | Checks required columns and missing date/ticker values |
| File handling | Handles file-opening errors with a clear message |
| Numeric validation | Checks finite and positive opening and closing prices |
| Fee and slippage validation | Rejects invalid, non-finite, negative and out-of-range rates |
| Weight validation | Rejects non-finite and negative target weights |
| Execution | Preserves sell-first and alphabetical ticker ordering |
| Cash management | Caps buy quantities according to available cash, including fees |
| Output | Preserves the `FILL` and `DAY` record structure with four decimal places |

The engine intentionally retains the guide's core assumptions:

- Initial portfolio cash is 1000.00.
- Only whole shares can be traded.
- Orders execute at the next trading day's open.
- Equity is valued using closing prices.
- Transaction fees apply to purchases and sales.
- The stock universe remains fixed.
- No dividends, stock splits, delistings, borrowing or volume limits are modelled.

## 7. Conclusion

The custom backtesting engine implements a deterministic daily portfolio execution process using historical prices and target portfolio weights.

It separates strategy generation from portfolio execution, allowing different strategies such as Buy and Hold and SMA Crossover to use the same execution engine.

The implementation has been tested against the provided Contract 1 validation suite, with all 13 checks passing.

The objective is to provide a reliable foundation for future extensions to the SINGULARITY Quant Trading System, including more advanced portfolio strategies, risk management and performance analysis.