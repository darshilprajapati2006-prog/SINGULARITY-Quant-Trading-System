# Exchange Simulator — System Design Document

**Project:** SINGULARITY — Quantitative Trading & Simulated Exchange System  
**Component:** Exchange Simulator  
**Language:** C++17  
**Document Status:** Design Specification  
**Owner:** Darshil Prajapati  
**Validator:** Devam Garg

---

## 1. System Overview

The Exchange Simulator is designed to replicate the core functionality of a financial exchange through a Limit Order Book (LOB) and Matching Engine.

It handles order submission, matching, execution, and cancellation while maintaining price-time priority. The system supports both limit and market orders, including partial executions and unfilled order management.

## 2. Order Representation

Each order is represented by a structured data model containing the following attributes:

| Attribute | Data Type | Description |
|---|---|---|
| `order_id` | String | Unique identifier assigned to each order. |
| `order_type` | Enum | Specifies whether the order is LIMIT or MARKET. |
| `side` | Enum | Specifies BUY or SELL direction. |
| `price` | Integer / Numeric | Limit price of the order; ignored for market orders. |
| `quantity` | Integer | Original quantity submitted. |
| `remaining_quantity` | Integer | Quantity remaining after executions. |
| `timestamp` | Integer | Sequence number representing order arrival priority. |

## 3. Order Book Architecture

The Limit Order Book maintains separate collections for buy and sell orders.

| Component | Ordering Rule | Priority |
|---|---|---|
| Buy Book | Descending price | Highest bid first |
| Sell Book | Ascending price | Lowest ask first |
| Same-price orders | FIFO | Earliest submitted order first |

The order book ensures efficient access to the best available bid and ask prices while preserving time priority at each price level.

## 4. Matching Engine Rules

The Matching Engine processes incoming orders according to price-time priority.

| Rule | Description |
|---|---|
| Buy Order Matching | Matches against the lowest available sell price. |
| Sell Order Matching | Matches against the highest available buy price. |
| Matching Condition | A trade occurs when the best bid is greater than or equal to the best ask. |
| Execution Price | The resting order's price determines the execution price. |
| Price Priority | Better prices receive execution priority. |
| Time Priority | Earlier orders at the same price are executed first. |

## 5. Partial Order Execution

The system supports partial execution when the incoming order quantity exceeds the available quantity of a matching resting order.

| Scenario | Expected Behaviour |
|---|---|
| Equal Quantities | Both orders are completely filled. |
| Incoming Quantity Greater | Resting order is filled; incoming order continues matching. |
| Resting Quantity Greater | Incoming order is filled; resting order retains its remaining quantity. |
| Multiple Matching Orders | Incoming order continues matching across eligible price levels. |
| Unfilled Limit Quantity | Remaining quantity is added to the appropriate order book. |

All executions must update the remaining quantities of both participating orders consistently.

## 6. Market Order Processing

Market orders execute immediately against available liquidity on the opposite side of the order book.

| Condition | Expected Behaviour |
|---|---|
| Opposite-side liquidity available | Execute against the best available prices. |
| Multiple price levels available | Sweep through eligible price levels until filled or liquidity is exhausted. |
| Fully executed | Mark the market order as FILLED. |
| Partially executed | Execute available quantity and expire the remainder. |
| Empty opposite-side book | Expire the entire market order. |

Market orders are never added to the resting order book.

## 7. Order Cancellation

The system supports cancellation of active orders using their unique order identifiers.

| Condition | Expected Behaviour |
|---|---|
| Valid active order | Remove the order from the order book. |
| Unknown order ID | Reject the cancellation request. |
| Already cancelled order | Reject repeated cancellation. |
| Fully executed order | Reject cancellation because no active quantity remains. |
| Partially filled active order | Cancel the remaining unfilled quantity. |

Cancellation must preserve the consistency of the order book and the remaining order quantities.

## 8. Data Structures and Module Design

The implementation is divided into three primary modules.

| Module | Responsibility | Key Operations |
|---|---|---|
| `Order` | Represents and manages individual order attributes. | Order creation, quantity updates, status management. |
| `OrderBook` | Maintains buy and sell orders with price-time priority. | Add, remove, retrieve best bid/ask, display book. |
| `MatchingEngine` | Processes incoming orders and coordinates executions. | Submit, match, partially fill, cancel, generate trades. |

**Proposed Data Structures:**

- Ordered price-level maps for maintaining price priority.
- FIFO queues at each price level for maintaining time priority.
- Hash maps for efficient order-ID lookup and cancellation.

## 9. Testing and Validation Strategy

The implementation will be validated against the six mandatory test scenarios and one additional custom test.

| Test Case | Scenario | Expected Behaviour |
|---|---|---|
| `empty` | Market order submitted to an empty book. | Order expires without execution. |
| `no_cross` | Buy and sell prices do not cross. | Both orders remain in the book. |
| `fifo` | Multiple orders submitted at the same price. | Earlier order receives execution priority. |
| `levels` | Orders exist at multiple price levels. | Matching follows price priority. |
| `cancel` | Active and invalid cancellation requests. | Valid cancellation succeeds; invalid requests are rejected. |
| `sweep` | Market order consumes multiple price levels. | Available liquidity is consumed in priority order; remainder expires. |
| `my_test` | Additional custom edge-case scenario. | Behaviour matches the documented matching rules. |

Validation will include output comparison against the supplied expected results, order-book consistency checks, and verification of trade quantities.

## 10. Technology Stack and Build Standards

| Category | Specification |
|---|---|
| Programming Language | C++ |
| Language Standard | C++17 |
| Compiler | GCC (`g++`) or Clang |
| Build System | Direct compiler invocation initially |
| Testing | Supplied test cases and custom validation |
| Version Control | Git and GitHub |
| Development Environment | VS Code |

**Build Requirement:** All source files must compile successfully under the C++17 standard, and the resulting executable must produce outputs consistent with the supplied test cases.

---

## Design Principles

The implementation will follow these core principles:

1. Correctness of matching and execution.
2. Strict price-time priority.
3. Consistent order-book state management.
4. Modular and maintainable C++ architecture.
5. Reproducible testing and validation.
