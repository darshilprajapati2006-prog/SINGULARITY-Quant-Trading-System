# Validation log

**Validator:** Devam Garg  
**Date:** 2026-12-24  
**Commit:** fb0349068f022cc96d542ae00890e6fb52f80c58  
**Language and version:** C++17  
**Run command:** `./exchange_simulator exchange/tests/<test_name>/input.txt`

## Test Results

| Case | My prediction | What the program printed | Pass/Fail |
|---|---|---|---|
| Ten events (main folder) | Expected limit orders to rest, matching orders to execute at resting prices, cancellations to remove active orders, and market remainders to expire. | All ten events produced the expected matching, cancellation, resting, and expiration behaviour. | PASS |
| tests/empty | Expected market order J to expire because no opposite-side liquidity was available. | `EXPIRE J 3` | PASS |
| tests/no_cross | Expected non-crossing buy and sell limit orders to rest without execution. | `REST A 103 5` and `REST B 102 2`, followed by final OPEN orders. | PASS |
| tests/fifo | Expected orders at the same price level to execute in FIFO order. | `FILL C Z 100 2`, `FILL D Z 100 1`, `FILL D A 100 1` | PASS |
| tests/levels | Expected the best-priced order to receive priority and the remaining quantity to rest in the book. | `FILL C B 100 1`, `REST C 99 2`, followed by final OPEN orders. | PASS |
| tests/cancel | Expected active order K to be cancelled, repeated cancellation to be rejected, and previously used IDs not to be reused. | `CANCEL K 4`, `REJECT K`, `REJECT Q`, `REJECT K` | PASS |
| tests/sweep | Expected market order C to consume available sell liquidity in price-time priority and expire with its unfilled quantity. | `FILL C A 100 1`, `FILL C B 103 2`, `EXPIRE C 1` | PASS |
| tests/my_test (written by us) | Expected matching, cancellation, and order-book priority to behave correctly for the custom scenario. | Custom test produced the expected output with no mismatches. | PASS |

## Problems found, the fix commit, and the rerun

- **Problems found:**
  - Final order-book display needed implementation.
  - Duplicate order IDs needed to be rejected even after cancellation or execution.
  - Cancellation output needed to include the remaining quantity.

- **Fix commit:** Not recorded yet. Add the actual commit hash and description after committing the changes.

- **Rerun:** The six standard test cases were rerun after the implementation updates. The user confirmed that their outputs matched the corresponding expected files.

---

## Reproducibility

### 1. Compile

Run from the repository root:

```bash
g++ -std=c++17 -Wall -Wextra -Iexchange/include \
exchange/src/main.cpp \
exchange/src/Order.cpp \
exchange/src/OrderBook.cpp \
exchange/src/MatchingEngine.cpp \
-o exchange_simulator
```

### 2. Run all standard test cases

```bash
for test in empty no_cross fifo levels cancel sweep; do
    echo "========== TEST: $test =========="
    ./exchange_simulator "exchange/tests/$test/input.txt"
done
```

### 3. Compare actual and expected outputs

```bash
mkdir -p exchange/test_outputs

for test in empty no_cross fifo levels cancel sweep; do
    ./exchange_simulator "exchange/tests/$test/input.txt" \
        > "exchange/test_outputs/$test.actual.txt"

    echo "========== $test =========="

    diff -u "exchange/tests/$test/expected.txt" \
            "exchange/test_outputs/$test.actual.txt"
done
```

### Validation criteria

- No output from `diff` indicates an exact output match.
- Any difference must be investigated and corrected.
- Predictions should be documented before executing each test.
- Only executed and compared tests should be marked as passed.

---

**Validated and Signed,**

**Devam Garg**  
Validator  
Exchange Simulator — SINGULARITY Project  

**Date:** 24 December 2026

**Signature:** ______DEVAM GARG______