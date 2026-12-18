
# Exchange Simulator

**SINGULARITY — Quantitative Trading & Simulated Exchange System**

The Exchange Simulator is responsible for replicating the core functionality of a financial exchange. It provides an environment for order submission, matching, execution, and order management. It maintains a simulated Limit Order Book and processes orders according to defined matching rules, enabling Trading Bots to interact with the exchange.

## 1. Objectives

- Develop a simulated exchange environment for automated trading.
- Implement a Limit Order Book (LOB) to maintain buy and sell orders.
- Support order submission, modification, and cancellation.
- Implement price-time priority matching rules.
- Handle order execution, including partial fills.
- Maintain accurate order and trade records.
- Provide exchange interfaces for Trading Bots.
- Ensure reliable and consistent order processing.

## 2. System Architecture

The Exchange Simulator follows an event-driven architecture that receives trading orders, processes them through the matching engine, and generates execution updates.

### High-Level Workflow

```text id="e4x8p2"
              Trading Bots
                   |
                   v
             Order Interface
                   |
                   v
             Order Validation
                   |
                   v
            Order Management
                   |
                   v
            Limit Order Book
                   |
                   v
            Matching Engine
                   |
                   v
            Trade Execution
                   |
             +-----+-----+
             |           |
             v           v
        Trade Records  Order Book
             |
             v
       Execution Feedback
             |
             v
          Trading Bots
```

## 3. Exchange Scope

The simulator focuses on order management and trade execution through a Limit Order Book, primarily supporting continuous order matching based on price-time priority, subject to the final competition specifications.

### Core Exchange Components

| Component | Description |
|---|---|
| `order_interface` | Receives orders from Trading Bots |
| `order_validation` | Validates order parameters and constraints |
| `order_management` | Handles order submission, modification, and cancellation |
| `limit_order_book` | Maintains active buy and sell orders |
| `matching_engine` | Matches compatible buy and sell orders |
| `trade_execution` | Processes full and partial order executions |
| `trade_records` | Maintains executed trade information |
| `execution_feedback` | Sends order and execution updates to Trading Bots |

### Order Types

| Order Type | Description |
|---|---|
| `limit_order` | Executes at the specified price or a better price |
| `market_order` | Executes against available liquidity at the best available prices |

### Matching Rules

| Rule | Purpose |
|---|---|
| `price_priority` | Orders with better prices receive priority |
| `time_priority` | Earlier orders receive priority at the same price |
| `partial_execution` | Allows an order to be partially filled |
| `order_cancellation` | Removes an active order from the order book |
| `order_modification` | Updates an existing order according to exchange rules |

### Validation
- Validate incoming order parameters.
- Maintain correct price-time priority.
- Handle partial and complete order executions.
- Ensure accurate order book updates.
- Prevent invalid order operations.
- Maintain consistency between orders and trade records.
- Test matching engine behavior under different order scenarios.

### Output

Updated order book states, execution reports, trade records, and order status updates for connected Trading Bots.

*Final order types, matching rules, exchange constraints, and execution behavior will follow the competition specifications.*

## 4. Proposed Directory Structure

```text id="m5r8q1"
exchange/
│
├── README.md
│
├── orderbook/
│   └── .gitkeep
│
├── matching/
│   └── .gitkeep
│
├── orders/
│   └── .gitkeep
│
├── execution/
│   └── .gitkeep
│
├── interfaces/
│   └── .gitkeep
│
└── tests/
    └── .gitkeep
```

| Directory | Responsibility |
|---|---|
| `orderbook/` | Limit Order Book implementation and order storage |
| `matching/` | Matching engine and price-time priority logic |
| `orders/` | Order validation and lifecycle management |
| `execution/` | Trade execution and execution records |
| `interfaces/` | Communication interfaces for Trading Bots |
| `tests/` | Order book and matching engine test cases |

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python / C++ | Exchange simulator and matching engine implementation |
| Data Structures | Efficient order book and order management |
| Python Standard Library | Core exchange utilities and event handling |
| Pytest | Exchange functionality and matching engine testing |
| Git & GitHub | Version control and collaboration |

## 6. Ownership & Collaboration

| Responsibility | Owner |
|---|---|
| Exchange Simulator | Devam Garg |
| Limit Order Book | Devam Garg |
| Matching Engine | Devam Garg |
| Trading Bot Integration | Darshil Prajapati & Devam Garg |
| Integration & Review | Team SINGULARITY |

All changes must follow the project's Git workflow, validation standards, and pull request review process.
