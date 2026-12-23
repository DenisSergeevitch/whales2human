# T-1374 follow-up (#2314) · Millisecond quantization and long-even codas

[Plan](https://github.com/SeiOkami/whales2human/blob/w2h/261223-977f15ab/18/experiments/inner-clock/quantization-plan.md) · [Report](https://github.com/SeiOkami/whales2human/blob/w2h/261223-977f15ab/18/experiments/inner-clock/quantization-results.md) · [T-1374 result](../../theories/current/inner-clock.md) · @SeiOkami · 23 December 2026 · [PR #2314](https://github.com/DenisSergeevitch/whales2human/pull/2314)

The plan was committed first as [e6fc33c](https://github.com/DenisSergeevitch/whales2human/commit/e6fc33cbb05961f4a2cfd1a7753deba6367eeb1d). This is an exploratory reanalysis of spent S02 dates, not an independent confirmation.

## Result

The pinned S02 Pacific v2 table (SHA-256 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf) reproduces 75 eligible groups, 1,629 calls and 32 dates under T-1374's long-even rules. The equal-date point estimate for lag-1 minus lag-5 correlation is **+0.03400264**, matching the earlier descriptive value of about +0.034. The secondary lag-1 minus lag-2 estimate is **+0.00231736**, matching T-1374's near-zero result.

For an additional nearest-millisecond rounding of click times, each ICI can move by at most 1 ms. The certified independent-per-gap superset gives:

| Contrast | Stored-data estimate | Certified enclosure |
| --- | ---: | ---: |
| Lag 1 minus lag 5 | +0.03400264 | [−0.57867794, +0.60859464] |
| Lag 1 minus lag 2 | +0.00231736 | [−0.57878258, +0.57458141] |

Sequential exclusions were 36 rows with a date string of the wrong length, 8,218 outside the 5–10-click range, 1,097 gap-median outliers, 4,779 retained calls in groups below the eight-call floor, and 8,478 remaining calls outside the long-even stratum. The replay prints those exclusion reasons by date. The enclosure crosses zero for both contrasts. It is therefore **inconclusive about sign**. It does not show that rounding can attain zero or reverse either contrast: the allowed box includes combinations that a shared timestamp grid cannot produce. In 4 of 550 pair-correlation terms for lag 1 minus lag 5 and 5 of 775 terms for lag 1 minus lag 2, the box also fails to certify a strictly positive variance denominator; those terms were conservatively assigned [−1, 1]. They are not evidence that an observed column is constant or that an attainable rounding phase makes it constant. Every leave-one-date-out aggregate enclosure also crosses zero.

## Scope

The result only says that this conservative 1 ms sensitivity bound cannot settle the small descriptive lag profile in the previously studied catalogue. No claim follows about an inner clock, drift, correction, a listener, or whale communication. T-1374's random click perturbation and T-975's 17 rounded order descriptors remain separate earlier analyses. The current S02 CSV has mixed stored precision, and no independent click-time annotation or native sample timestamps were available to test an attainable shared-phase model.

Original researchers: Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues, with Pacific field and archive teams ([S02 source record](../../SOURCES.md#s02-pacific-codas)). The OSF project metadata did not identify a separate dataset license. No source rows, coordinates or audio are published.

## Replay

From the worktree, with the pinned file at ../private/pacific_coda_data.csv:

~~~sh
python -I experiments/inner-clock/quantization.py ../private/pacific_coda_data.csv
python -I experiments/inner-clock/quantization.py --self-test
python -I experiments/inner-clock/quantization-check.py ../private/pacific_coda_data.csv
~~~

At the coordinator's request, the independent standard-library checker is published beside the scorer and does not import it. It reproduced the 75 groups, 1,629 calls, 32 dates, both point estimates, both certified enclosures and denominator-fallback counts. The synthetic checks passed: 256 endpoint combinations, 1,000 interior perturbations, exact-correlation enclosure, zero/near-zero variance fallback and weighted aggregation. The replay prints exclusions by reason and date; no event-level rows are emitted.
