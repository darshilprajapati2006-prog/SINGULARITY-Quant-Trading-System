# Exchange Simulator — SINGULARITY

A C++17-based Exchange Simulator implementing a limit order book, price-time priority matching, order cancellation, market order execution, and order-book state tracking.

## 1. Project Overview

| Field | Details |
|---|---|
| Project | SINGULARITY — Quantitative Trading System |
| Module | Exchange Simulator |
| Language | C++17 |
| Core Concept | Limit Order Book and Matching Engine |
| Market Model | Single-stock order book |
| Matching Priority | Price-Time Priority (FIFO) |
| Input Format | Text file (`input.txt` / `orders.txt`) |
| Output Format | Console-based execution log |
| Owner | Darshil Prajapati |
| Repository | SINGULARITY-Quant-Trading-System |

## 2. Key Features

| Feature | Description |
|---|---|
| Limit Orders | Adds buy and sell limit orders to the order book. |
| Market Orders | Executes immediately against available opposite-side liquidity. |
| Price Priority | Better-priced orders receive execution priority. |
| Time Priority | Earlier orders at the same price level execute first (FIFO). |
| Order Cancellation | Cancels active orders using their order IDs. |
| Duplicate ID Protection | Rejects previously used order IDs. |
| Partial Execution | Supports partial order fills. |
| Market Order Expiry | Expires any unfilled market-order quantity. |
| Order Book Display | Displays all remaining open orders after processing. |
| Validation | Includes test cases for matching, cancellation, FIFO, and price priority. |

## 3. Project Structure

| Path | Description |
|---|---|
| `include/` | Header files and class declarations. |
| `src/` | C++ implementation files. |
| `tests/` | Input and expected-output test cases. |
| `tests/empty/` | Tests market-order expiry without available liquidity. |
| `tests/no_cross/` | Tests non-crossing limit orders. |
| `tests/fifo/` | Tests FIFO execution priority. |
| `tests/levels/` | Tests price-level priority. |
| `tests/cancel/` | Tests order cancellation and duplicate IDs. |
| `tests/sweep/` | Tests market-order liquidity sweeping. |
| `VALIDATION.md` | Independent validation and test results. |
| `DESIGN.md` | Design decisions and implementation details. |

## 4. Input Format

The simulator reads one event per line. Events are processed in arrival order.

| Event | Format | Description |
|---|---|---|
| Limit Order | `L ID SIDE PRICE QTY` | Submits a limit order. |
| Market Order | `M ID SIDE 0 QTY` | Submits a market order. |
| Cancel Order | `X ID` | Cancels an active order. |

### Example Input

```text
L A B 100 5
L B S 102 3
M C B 0 2
X A
```

### Field Definitions

| Field | Meaning | Example |
|---|---|---|
| `L` | Limit order event | `L` |
| `M` | Market order event | `M` |
| `X` | Cancellation event | `X` |
| `ID` | Unique order identifier | `A` |
| `SIDE` | Order side: Buy (`B`) or Sell (`S`) | `B` |
| `PRICE` | Whole-rupee limit price | `100` |
| `QTY` | Positive whole-share quantity | `5` |

## 5. Output Format

| Output | Format | Meaning |
|---|---|---|
| REST | `REST ID PRICE QTY` | Order rests in the order book. |
| FILL | `FILL INCOMING_ID RESTING_ID PRICE QTY` | Trade execution between two orders. |
| EXPIRE | `EXPIRE ID QTY` | Unfilled market-order quantity expires. |
| CANCEL | `CANCEL ID QTY` | Active order is successfully cancelled. |
| REJECT | `REJECT ID` | Invalid or unavailable order operation is rejected. |
| OPEN | `OPEN ID SIDE PRICE QTY` | Order remaining in the order book. |

## 6. Build Instructions

Run the following command from the repository root:

```bash
g++ -std=c++17 -Wall -Wextra -Iexchange/include \
exchange/src/main.cpp \
exchange/src/Order.cpp \
exchange/src/OrderBook.cpp \
exchange/src/MatchingEngine.cpp \
-o exchange_simulator
```

## 7. Run Instructions

| Step | Command |
|---|---|
| Run with default input | `./exchange_simulator` |
| Run with a specific input file | `./exchange_simulator exchange/tests/empty/input.txt` |

The simulator processes the input events and prints execution results followed by the remaining open orders.

## 8. Testing

Run all standard test cases from the repository root:

```bash
for test in empty no_cross fifo levels cancel sweep; do
    echo "========== TEST: $test =========="
    ./exchange_simulator "exchange/tests/$test/input.txt"
done
```

### Test Coverage

| Test Case | Objective |
|---|---|
| `empty` | Market order expiry when no opposite-side liquidity exists. |
| `no_cross` | Non-crossing buy and sell limit orders. |
| `fifo` | FIFO execution at the same price level. |
| `levels` | Best-price priority and remaining order quantity. |
| `cancel` | Cancellation, repeated cancellation, and duplicate ID rejection. |
| `sweep` | Market order execution across multiple price levels. |
| `my_test` | Custom test scenario created by the team. |

### Compare Actual and Expected Outputs

```bash
mkdir -p exchange/test_outputs

for test in empty no_cross fifo levels cancel sweep; do
    ./exchange_simulator "exchange/tests/$test/input.txt" \
        > "exchange/test_outputs/$test.actual.txt"

    diff -u "exchange/tests/$test/expected.txt" \
            "exchange/test_outputs/$test.actual.txt"
done
```

No output from `diff` indicates an exact match.

## 9. Design and Validation

| Document | Purpose |
|---|---|
| `DESIGN.md` | Explains architecture, components, and design decisions. |
| `VALIDATION.md` | Records predictions, actual outputs, test results, and independent validation. |

## 10. Constraints and Assumptions

| Constraint | Details |
|---|---|
| Market Scope | One stock / one order book. |
| Price | Whole-rupee prices. |
| Quantity | Positive whole-share quantities. |
| Input | Well-formed event rows only. |
| Order IDs | Unique IDs; previously used IDs cannot be reused. |
| Execution | Price-time priority matching. |

## 11. Contributors & Validation

| Name | Role | Responsibility |
|---|---|---|
| Darshil Prajapati | Owner / Developer | Exchange Simulator design, implementation, and development. |
| Devam Garg | Independent Validator | Independent testing, validation, and verification of expected outputs. |

---

**SINGULARITY — Quantitative Trading System**

*Building a reproducible quantitative trading and exchange simulation infrastructure.*