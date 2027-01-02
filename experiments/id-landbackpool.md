# A return pool selected by timing rarely vetoes substitutes

The [restricted control](id-landbackpool-plan.md) failed in both periods. Early, it blocked one substitute on October 28 and lost two correct choices on October 30 and November 4. Omitting October 28 removes the entire substitution gain. Later, no decision changed.

| Period | Queries | Multiple linked A | Correct before → after | Wrong | Withheld | Substitutes |
|---|---:|---:|---:|---:|---:|---:|
| Early | 102 | 42 | 60 → 58 | 8 → 7 | 34 → 37 | 9 → 8 |
| Later | 30 | 14 | 12 → 12 | 3 → 3 | 15 → 15 | 3 → 3 |

The [roster](id-landroster.md) retains A groups using unique timing links to B. This gives the return search privileged information about the opposite recorder. A groups with missing or ambiguous links cannot veto. The test removes the reference B before choosing and drops any A left without a link except the query. Because retained links have degree one at both ends, only the query loses its link. The return pool therefore stays unchanged. Just six of nine early and two of three late substitute calls face any return competitor. This diagnostic cannot replace the [full return search](id-landback-plan.md) or verify source identity.

Run `python3 -IB experiments/id_landbackpool.py INPUT_DIRECTORY` after [early](id-landroster.md) and [later](id-landturn.md) roster preparation. All daily one-way counts matched [early calibration](id-landcal.md) and [fixed transfer](id-landforward.md). A transpose rotation and chord-distance recount agreed on every issued return decision. [Counts](id-landbackpool.csv) include single-date omissions with decisions held fixed. Contested issues count one-way calls with multiple linked A groups.
