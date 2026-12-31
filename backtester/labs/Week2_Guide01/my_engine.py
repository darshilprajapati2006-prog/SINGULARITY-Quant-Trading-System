
import csv
import math
import sys


# ============================================================
# 1. ERROR HANDLING
# ============================================================

def fail(message):
    sys.exit("Error: " + message)


# ============================================================
# 2. COMMAND-LINE ARGUMENTS
# ============================================================

if len(sys.argv) not in (3, 5):
    fail(
        "usage: my_engine.py prices.csv weights.csv "
        "[fee slippage]"
    )

price_file = sys.argv[1]
weight_file = sys.argv[2]

try:
    if len(sys.argv) == 5:
        fee = float(sys.argv[3])
        slip = float(sys.argv[4])
    else:
        fee = 0.001
        slip = 0.0
except ValueError:
    fail("fee and slippage must be valid numbers")

if not (
    math.isfinite(fee)
    and math.isfinite(slip)
    and 0 <= fee < 1
    and 0 <= slip < 1
):
    fail("fee and slippage must be between 0 and 1")


# ============================================================
# 3. LOAD CSV FILES
# ============================================================

def load_csv(path):
    """
    Load CSV data into the structure:

    {
        date: {
            ticker: row
        }
    }

    Duplicate date-ticker combinations are rejected.
    """

    days = {}

    try:
        with open(path, newline="", encoding="utf-8-sig") as file:

            reader = csv.DictReader(file)

            required_columns = {"date", "ticker"}

            if not reader.fieldnames or not required_columns.issubset(
                reader.fieldnames
            ):
                fail(f"invalid CSV headers in {path}")

            for row in reader:

                date = row["date"]
                ticker = row["ticker"]

                if not date or not ticker:
                    fail(f"missing date or ticker in {path}")

                group = days.setdefault(date, {})

                if ticker in group:
                    fail(
                        f"duplicate row in {path}: "
                        f"{date} {ticker}"
                    )

                group[ticker] = row

    except OSError:
        fail(f"cannot open file: {path}")

    return days


# ============================================================
# 4. LOAD PRICES AND WEIGHTS
# ============================================================

prices = load_csv(price_file)
weights = load_csv(weight_file)

if not prices:
    fail(f"no rows in {price_file}")

for day in weights:

    if day not in prices:
        fail(f"weights.csv has a date with no prices: {day}")


# ============================================================
# 5. INITIALIZE PORTFOLIO
# ============================================================

# Get all stock tickers from the first trading day.
# Sorting ensures deterministic execution order.

names = sorted(prices[min(prices)])

# Initial capital.
cash = 500000.0

# Current stock holdings.
held = dict.fromkeys(names, 0)

# Target shares calculated at the previous day's close.
# These orders execute at today's opening prices.

pending = {}


# ============================================================
# 6. DAILY BACKTESTING ENGINE
# ============================================================

for day in sorted(prices):

    rows = prices[day]

    # --------------------------------------------------------
    # 6.1 Validate daily stock data
    # --------------------------------------------------------

    if sorted(rows) != names:
        fail(
            f"{day} should have exactly one price row "
            f"for each of {', '.join(names)}"
        )

    for name, row in rows.items():

        try:
            open_price = float(row["open"])
            close_price = float(row["close"])
        except (ValueError, TypeError, KeyError):
            fail(f"bad price on {day} for {name}")

        if not (
            math.isfinite(open_price)
            and math.isfinite(close_price)
            and open_price > 0
            and close_price > 0
        ):
            fail(f"bad price on {day} for {name}")

    # --------------------------------------------------------
    # 6.2 Execute pending orders
    # --------------------------------------------------------

    # First execute SELL orders, then BUY orders.
    # This releases cash before purchases.

    for sign in (-1, 1):

        for name in names:

            if name not in pending:
                continue

            # Positive q = BUY
            # Negative q = SELL

            q = pending[name] - held[name]

            # Skip orders belonging to the other direction.
            if sign * q <= 0:
                continue

            # Apply slippage.
            #
            # BUY  : open * (1 + slip)
            # SELL : open * (1 - slip)

            fill = float(rows[name]["open"]) * (
                1 + sign * slip
            )

            # ------------------------------------------------
            # 6.3 Cash management
            # ------------------------------------------------

            if sign > 0:

                # Calculate maximum affordable whole shares.
                # Transaction fees are included in the calculation.

                affordable = math.floor(
                    cash / (fill * (1 + fee)) + 1e-10
                )

                q = min(q, affordable)

            if q == 0:
                continue

            # ------------------------------------------------
            # 6.4 Calculate transaction fee
            # ------------------------------------------------

            transaction_fee = abs(q) * fill * fee

            # ------------------------------------------------
            # 6.5 Update cash and holdings
            # ------------------------------------------------

            cash -= q * fill + transaction_fee

            held[name] += q

            # ------------------------------------------------
            # 6.6 Print executed trade
            # ------------------------------------------------

            print(
                f"FILL {day} {name} {q} "
                f"{fill:.4f} {transaction_fee:.4f}"
            )

    # --------------------------------------------------------
    # 6.7 Calculate daily portfolio equity
    # --------------------------------------------------------

    market_value = sum(
        held[name] * float(rows[name]["close"])
        for name in names
    )

    equity = cash + market_value

    print(
        f"DAY {day} {cash:.4f} {equity:.4f}"
    )

    # --------------------------------------------------------
    # 6.8 Calculate next trading day's target orders
    # --------------------------------------------------------

    # Previous pending orders have already been processed.
    pending = {}

    if day in weights:

        # Every stock must have exactly one weight entry.
        if sorted(weights[day]) != names:
            fail(
                f"weights on {day} must list every ticker exactly once"
            )

        # Read target weights.
        try:
            targets = {
                name: float(weights[day][name]["target_weight"])
                for name in names
            }
        except (ValueError, TypeError, KeyError):
            fail(f"invalid target weight on {day}")

        # Reject non-finite or negative weights.
        if any(
            not math.isfinite(weight) or weight < 0
            for weight in targets.values()
        ):
            fail(f"negative weight on {day}")

        # Total allocation cannot exceed 100%.
        if sum(targets.values()) > 1 + 1e-10:
            fail(f"weights on {day} add up to more than 1")

        # Calculate target shares for every stock.
        #
        # All stocks use the SAME closing equity.
        # Orders will execute at the next day's opening.

        for name in names:

            close_price = float(rows[name]["close"])

            target_shares = math.floor(
                equity * targets[name] / close_price + 1e-10
            )

            pending[name] = target_shares


# ============================================================
# 7. BACKTEST COMPLETED
# ============================================================
