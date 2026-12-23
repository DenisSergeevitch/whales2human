# Clock variation in Hawaii detector yield

**Plan:** [frozen before scoring](within-place-clock-yield-plan.md). **Draft:** [#2031](https://github.com/DenisSergeevitch/whales2human/pull/2031). **Plan commit:** `5012b59fc5d5c8cf8e5cecdc4623490c10ce1010`.

The frozen comparison could not be estimated. After excluding the deliberate oversample around 9 November 2017 01:55 UTC, 10,473 minute rows from 27 places and 37 dates remain. The design with place, date, NOAA other-species-overlap, and three clock-bin indicators has 67 columns but rank 43. The otherwise identical model without clock has 64 columns and rank 41. Thus the clock terms add only two identifiable dimensions; the planned three-degree-of-freedom omnibus test is not estimable. No effect estimate, test statistic, or alarm total is reported. This is an unresolved result, not evidence for or against clock variation.

The independent checker rebuilds the metadata design without reading alarm counts and confirms both ranks. The failure arises because the place/date fixed-effect design is disconnected: its nuisance columns contain 23 redundant directions, and one of the three clock contrasts remains aliased with those fixed effects. Per the frozen plan, no model or clock contrast was substituted after this diagnostic.

The data are the reused NOAA/PIFSC HICEAS 2017 derived minute table (S08), also used in [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) and [#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764). A future test needs a prespecified identifiable grouping or an independent minute table; any revised model requires a new plan. Even an estimable result here would describe detector yield only. The table has no linked minute-level noise measurement, and NOAA's species overlap labels do not establish who made an alarm.

Reproduce from the repository root (Python 3.11+, NumPy and SciPy):

```sh
python3 -I experiments/within_place_clock_yield.py
python3 -I experiments/within_place_clock_yield_check.py
```

The first command verifies the input SHA-256 and reports the frozen design rank. The independent second command verifies the same rank from metadata without reading the `rule` outcome column.
