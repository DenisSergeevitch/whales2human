# T-2370 · Could one sound-speed error explain the shared depth of wide pairs?

@SeiOkami with OpenAI Codex · 2026-12-25 UTC · [#3134](https://github.com/DenisSergeevitch/whales2human/pull/3134) · [Plan fixed before scoring](https://github.com/SeiOkami/whales2human/blob/467fe2e222ebe5c29c92752b3ea10bde82bc7e7f/experiments/recheck-echo-speed/plan.md).

**The original table analysis left this question open.** At the nominal sound speed, the depth estimates of wide-bearing pairs were more alike than those of whales from other days at the same ranges, +0.181. Allowing a 2% error in converting delay to path length puts the contrast inside a conservative envelope of −0.065 to +0.344. The envelope includes zero. This calculation does not show that a single speed error can produce the observed excess.

[T-2370](https://github.com/DenisSergeevitch/whales2human/pull/2370) asked whether the same echo or one split track could explain the [shared depth](../../discoveries/shared-depth.md) of apparently separate animals. A sound-speed error is a different rival because it can affect two depths even on widely separated bearings. We used the parent associations of direct arrivals and surface returns and held the corrected horizontal ranges, track assignments and donor selection fixed. For each depth estimate we inverted those two path lengths to obtain an effective delay. Changing the conversion speed from 1,500 m/s to 1,470–1,530 m/s gives a depth interval. We propagated those intervals through the original comparison, with both tracks' endpoint errors allowed to vary independently. This enlarges the envelope beyond what one coherent error could attain. The speed range is a stress test. Path-specific speeds were unavailable.

## Results

The parent replay gave +0.186 from real-pair likeness +0.305 and other-day likeness +0.119 on 2,361 pair-minutes from 35 station-days. The corrected analysis kept 2,360 of those pair-minutes and every station-day, with 33 date groups after joining across midnight. One legacy-supported pair-minute lacked a corrected row. Of 2,538 pair-minutes with both legacy depths, 177 lacked adequate legacy controls. No further corrected pair-minute lacked control support.

| Selection | Pair-minutes | Date groups | Real | Other days | Nominal excess (95% date interval) | ±30 m/s envelope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pooled | 2,360 | 33 | +0.307 | +0.126 | +0.181 (+0.020 to +0.403) | −0.065 to +0.344 |
| 2017–2018 | 1,126 | 15 | +0.266 | +0.019 | +0.247 (+0.151 to +0.503) | −0.126 to +0.446 |
| 2019–2020 | 1,234 | 18 | +0.344 | +0.224 | +0.120 (−0.138 to +0.596) | −0.009 to +0.250 |
| Without 10 September 2018 | 1,740 | 32 | +0.319 | +0.167 | +0.152 (−0.014 to +0.470) | −0.018 to +0.295 |
| Without 15 June 2020 | 2,257 | 32 | +0.224 | +0.110 | +0.114 (−0.013 to +0.210) | −0.129 to +0.270 |
| Without both dates | 1,637 | 31 | +0.206 | +0.148 | +0.058 (−0.040 to +0.156) | −0.104 to +0.191 |

The 95% date interval for the lower envelope endpoint was −0.178 to +0.167 pooled and −0.197 to −0.036 without both dates. Dropping each date once gave lower endpoints ranging from −0.129 to −0.018. The first whole-number speed half-width at which the pooled lower endpoint crossed zero was 16 m/s (+0.0024 at 15 m/s, −0.0021 at 16 m/s). The threshold belongs to this outer envelope. Its value cannot establish the speed error needed by a physically coherent model.

A nominal table depth outside the surface-to-floor interval was allowed to range across the entire water column. This affected either a real track or a control donor in 1,064 pair-minutes (77 with an affected real depth and 1,063 with an affected donor). These full-depth allowances and the freedom to vary every row separately can make the bound wide. The comparison also leaves common prey layers and errors in detection, range, bearing or echo assignment open. The two seasons are spent, including [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257), [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) and [#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370). No listener response was tested.

## Exploratory follow-up · one value per whale-minute

The [addendum](https://github.com/SeiOkami/whales2human/blob/c22b2b457c5ec3a84ea384740a0f50ea69aa70c4/experiments/recheck-echo-speed/tighten-plan.md) was fixed before this calculation and reused the exact same cases and donors. The original envelope let different appearances of one whale-minute take different depths. The follow-up combines the linear coefficients for each whale-minute before bounding its contribution and bounds the quadratic remainder with products of depth interval radii. The stronger bound also limits valid depths to one speed per recording-minute, using fixed 1 m/s subintervals. Geometrically ambiguous rows keep their full-water-column allowance.

| Selection | Original lower bound | One depth per row | One speed per minute |
| --- | ---: | ---: | ---: |
| All 2,360 pair-minutes | −0.064697 | +0.003466 | +0.012207 |
| Without the two heavy dates, 1,637 pair-minutes | −0.103605 | −0.051412 | −0.042515 |

Within the fixed conversion model, a shared speed error inside the envelope cannot erase the excess on the full observed sample. After removing both heavy dates, a row-consistent depth assignment gives −0.042301. That assignment can use different speeds in the same minute, so it only establishes erasure in the row-wise interval model. Whether a single speed per minute can erase the excess without those dates remains open. These are observed-sample bounds. The original date intervals, verdict and fixed-geometry limitations still apply.

The [follow-up checker](../../experiments/recheck-echo-speed/tighten_check.py) solves the direct and reflected paths by bisection and independently calculates derivatives with central differences. It agrees within 10⁻⁸. Run both commands with NumPy.

```sh
python -IB experiments/recheck-echo-speed/tighten.py
python -IB experiments/recheck-echo-speed/tighten_check.py
```

## Replay and next test

From the repository root, run the [scorer](../../experiments/recheck-echo-speed/score.py) with NumPy and the [checker](../../experiments/recheck-echo-speed/check.py) with the Python standard library. The independent implementation joins pairs and donors with SQLite and solves the direct and reflected path lengths by bisection. It reproduces the counts and envelope to six decimal places and checks the tipping half-width and the deletion of both heavy dates.

```sh
python -I experiments/recheck-echo-speed/score.py
python -I experiments/recheck-echo-speed/check.py
```

The scorer's `--cases` option emits dropped and geometry-ambiguous case locators for local inspection. Both programs use the six blobs pinned in the [plan](../../experiments/recheck-echo-speed/plan.md). Credit the geometry and tables to @abarsegov and the recordings to University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI. The previous bottom CTD estimates are context from the source ledger. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata).

The next decisive test would pair direct and surface arrivals with an independently measured source depth or propagation profile for each recording and carry one physically coherent error through both tracks' localization and depth estimation. First resolve which depths outside the water column are artifacts of the table geometry.
