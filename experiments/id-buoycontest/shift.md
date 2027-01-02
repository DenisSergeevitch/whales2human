# The nearest available rival was usually farther than 30 ms

The [prediction](shift-plan.md) failed. Across the same 825 queries from 275 selected marks with alternatives, a fixed +30 ms shift passed more often than the nearest rival delay on both grids. With dates equally weighted, nearest minus shifted was −11.41 percentage points nominally and −12.08 after expansion. Leaving out each date gave ranges of −16.92 to −4.10 and −16.96 to −5.00 points respectively.

| Grid | Own | +30 ms | Nearest | Shift only | Rival only | Empty surface |
|---|---:|---:|---:|---:|---:|---:|
| Nominal | 767 | 230 | 139 | 176 | 85 | 12 |
| Expanded | 798 | 244 | 150 | 185 | 91 | 4 |

Expansion retained every nominal acceptance and added 31 own, 14 shifted and 11 rival matches. Equal-date shifted versus rival rates were 30.27% versus 18.86% and 32.17% versus 20.09%. Date sizes were 231, 537, 39 and 18. Only 4 January reversed the overall ordering.

**Separation matters.** For 228 queries with nearest separation below 30 ms, expanded acceptance was 108/228 for the rival versus 38/228 shifted. Above 30 ms it was 41/593 versus 204/593. Exactly 30 ms gave 1/4 versus 2/4. The fixed shift always goes in the positive direction. This comparison therefore changes direction as well as magnitude. One nearest-distance tie was averaged equally.

The held value defines both challenges. Each admission is a compatibility check, with no uniqueness requirement. Three omissions reuse the same mark and track selection already used all receivers. These counts cannot establish a source or a deployment error rate.

[Aggregates](shift.csv) · [Code](shift.py) · [S09 inputs](../bearing-neighbors/README.md). Run `python3 -IB experiments/id-buoycontest/shift.py` from the repository root. The script checks the original 924-query own and shifted counts on both grids, including 99 queries lacking rivals.
