# Every possible second row loss

All **ten compulsory substitutions** across 17,911 two-loss trials failed the 100 ms check. Four queries per direction were vulnerable before the veto and zero afterwards. The smallest substitute residual was 3,729.3 ms. Every one of the 330 intact compulsory reference links passed, with a maximum residual of 82.3 ms.

| Date | Query side | Queries with rivals | Second losses | Forced trials | Vulnerable queries before → after | Absolute residual range (ms) |
|---|---|---:|---:|---:|---:|---:|
| 2014-04-29 | A and B | 0 | 0 | 0 | 0 → 0 | — |
| 2015-03-31 | A | 9 | 4,833 | 2 | 2 → 0 | 3,729.3–3,729.5 |
| 2015-03-31 | B | 12 | 6,444 | 4 | 3 → 0 | 3,729.3–4,405.0 |
| 2015-04-01 | A | 18 | 3,852 | 3 | 2 → 0 | 4,702.3–14,909,889.5 |
| 2015-04-01 | B | 13 | 2,782 | 1 | 1 → 0 | 4,702.3 |

Among 366 queries per direction, 27 A and 25 B queries had an alternative. All other queries lack a substitute under any deletion. Each trial deletes the reference partner and one more eligible row on either side while preserving the query. No forced trial lacked three anchors. The large residuals reflect unrestricted start-time separation in candidate generation. The [counts](all.csv) repeat intact totals on both direction rows.

The [script](all.py) computes strict increasing ranks in both directions. It agrees with the quadratic #3651 method on the intact graphs and on every trial with a compulsory substitute. The [plan](all-plan.md) uses the same catalogue gates. Repeated losses on the same recordings cannot establish independent specificity or identify a source.

Run `python3 -IB experiments/id-linklag/all.py "$S01"` using the [parent inputs](../coda-sequence-links/README.md).
