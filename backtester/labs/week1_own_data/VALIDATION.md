# Validation Report — Lab 1 Own Data

**Owner:** Darshil Prajapati  
**Validator:** Darshil Prajapati  
**Stock:** RELIANCE  
**Dataset:** Five consecutive trading sessions (16–22 December 2026)  
**Starting Capital:** ₹10,000  
**Transaction Fee:** 0.1%

## Baseline Verification

- Command: `../../../.venv/bin/python solution.py`
- Expected output: `expected/expected.txt`
- Actual output: `actual.txt`
- Comparison: `diff -u expected/expected.txt actual.txt`
- Result: PASS — Exact match.

## Unit Test Results

Command: `../../../.venv/bin/python -m unittest -v test_solution.py`

| Test | Description | Result |
|---|---|---|
| 1 | Baseline output comparison | PASS |
| 2 | Insufficient cash rejection | PASS |
| 3 | Invalid zero price rejection | PASS |
| 4 | Duplicate date rejection | PASS |
| 5 | Trade-plan length validation | PASS |
| 6 | Unsorted dates rejection | PASS |

**Total:** 6 tests passed, 0 failed.

## Independent Calculation

Final equity:

₹10,000 − (5 × ₹1,268.50) − ₹6.3425 + (5 × ₹1,234.60) − ₹6.173

**Final Equity: ₹9,817.98**

The independently calculated final equity matches the program output to two decimal places.

## Problems Found and Corrections

- Corrected the expected output for 18 December after identifying an equity calculation error.
- Updated the buy affordability check to include transaction fees.
- Added trade-plan length validation.

## Limitations / Not Checked Yet

- Independent verification of the source dataset's complete corporate-action adjustment methodology.
- Slippage, bid-ask spread, taxes and partial fills.
- Additional edge cases beyond the six executed tests.

**Signed:** Darshil Prajapati