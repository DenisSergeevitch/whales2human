# Boundary audit of the entry table

[Plan](edge-plan.md) · [Per-tag counts](edge.txt) · [S19A source and credits](../../SOURCES.md#s19a-retagged-deployment)

Across 832 focal rows on 12 dates, 331 of 1,778 eligible click positions had a subsequent marked start within two seconds. None crossed REC (0/331, or 0/1,778 overall). None had multiple rows at the first qualifying timestamp. The 1,447 remaining positions lack a marked start within the window. Recording continuity and silence are unknown. Positions can share both the focal row and the outcome.

The first sw091a start falls after the wear cap. On sw115b none of seven focal rows issued at clicks 4–6. On sw133a all 51 positions lacked a marked start within two seconds.

Positive intervals beyond the declared click count occurred in 12/3,933 source rows, 8/2,891 selected rows within wear bounds (extra/on), 1/1,100 focal rows (fextra/focal) and 0/832 issuing rows (cextra/calls). No issue exceeded its declared click count (beyond). These diagnostics removed no data and cannot validate the source labels.

Run from the repository root with the pinned CSV specified in the [entry plan](plan.md).

```sh
python -IB experiments/entry-bits/edge.py "$S19A" > experiments/entry-bits/edge.txt
```
