# Decimal perturbation leaves the full-panel singleton bounds unchanged

[Plan](id-sourceprecision-plan.md) · [Bounds and date omissions](id-sourceprecision-bounds.csv) · [Exact distances](id-sourcefrontier-distances.csv)

The [threshold audit](id-sourcefrontier.md) counts the maximum correct single-name suggestions at a common radius with no incorrect single-name suggestions. An ambiguous list is a refusal here. An empty gallery cannot generate a suggestion. The first and second batches use the original first 16 measurements and the disjoint repeat respectively. The comparison reuses the same deployments.

Allow each candidate distance to move independently by up to the stated amount. The table shows lower and upper bounds on the achievable count. The exact column is checked against the prior audit. Photo sets come from the query day and are retrospective.

| Minimum measurements | Gallery | Batch | Exact | ±0.00001 ms | ±1/120 ms |
|---|---|---|---:|---:|---:|
| 128 | Earlier | First | 0 | 0 | 0–1 |
| 128 | Earlier | Second | 0 | 0 | 0–1 |
| 128 | With photos | First | 4 | 4 | 4 |
| 128 | With photos | Second | 4 | 4 | 4 |
| 16 | Earlier | First | 1 | 1 | 0–1 |
| 16 | Earlier | Second | 0 | 0 | 0–1 |
| 16 | With photos | First | 4 | 4 | 2–5 |
| 16 | With photos | Second | 3 | 3 | 2–5 |

The 128 screen covers four supported returns across three IDs. All nine single-date omissions still give zero for both batches without photos under the smaller perturbation. Across the 88 omissions in the eight rows only one has distinct lower and upper bounds at that perturbation. Dropping May 13, 2016 gives 3–4 in the first 16+ photo comparison. At 16+ there are six supported returns and two of the 19 sessions cannot supply a second batch. Missing batches remain refusals.

## Calculation

For candidate distance d, nearest alternative a and error e, a singleton is possible at radii from max(0, d − e) inclusive to a + e exclusive. It is forced from d + e inclusive to a − e exclusive. Without an alternative the upper endpoint is infinite. Ignore empty intervals and process simultaneous endpoint changes together.

The upper bound counts possible correct singletons while excluding forced wrong ones. The lower bound counts forced correct singletons while excluding even possible wrong ones. The lower bound uses one common radius robust to every allowed perturbation. These calculations are retrospective. Neither stress value estimates recorder precision. Errors in shared references may be correlated. The bounds do not certify identity or set an operating threshold.

## Replay

Python 3.11 standard library, using the included distance and summary tables.

```sh
python3 -IB experiments/id_sourceprecision.py
python3 -IB experiments/id_sourceprecision_check.py
git diff --exit-code -- experiments/id-sourceprecision-bounds.csv
```
