# A convex certificate excludes every constant direction on all 68 triples

[Plan](gram-plan.md) · [Code](gram.py) · [Results](gram.csv).
The independent Euler construction reproduces normalized Aw in the
third row to a maximum entry difference of 3.34 × 10⁻¹⁶ or less.
All 70 marks are from one encounter.

| Relative cap | Full lower bound (m²) | Positive after one series omission | Smallest omission bound (m²) |
|---|---:|---:|---:|
| 4 m/s² | 0.122016 | 16/16 | 0.015505 |
| 12 m/s² | 0.006085 | 15/16 | −0.016469 |

For a unit direction u satisfying the [relaxed screen](rigid-plan.md),
every squared residual uᵀQᵢu must be nonpositive. Their weighted mean
must then be nonpositive for any probability weights. A positive
minimum eigenvalue of the weighted matrix contradicts this for all
directions at once. The bounds concern squared residual differences,
not acceleration estimates.

The script finds weights by adding the current least eigenvector to
a finite linear program. Every run closed its numerical gap below
10⁻⁹ m² in at most 29 rounds. Certification does not need optimality.
The code subtracts 10⁻⁸ m² from the computed eigenvalue and verifies
positive leading minors exactly on the rounded input matrices using
rationally renormalized weights. The single nonpositive omission
bound is inconclusive. The arithmetic check does not address sampling
or posture error, and the result does not identify a caller.

Use [the original inputs](README.md#replay) and run from repository root.

```sh
python -IB experiments/body-axis/gram.py INPUT_DIRECTORY
```
