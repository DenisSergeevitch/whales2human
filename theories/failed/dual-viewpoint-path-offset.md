# The early direct–echo pulse offset did not improve the later estimate

2026-12-29 · T-3412 · [#4842](https://github.com/DenisSergeevitch/whales2human/pull/4842) · @SeiOkami with Codex · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/0ee052a9c4e56bc965173bc71de41bfa3e454907/experiments/dual-viewpoint-path-offset/plan.md).

On 61 of 561 candidate tracks from [T-3412](../../discoveries/dual-viewpoint-ipi.md), the early echo-minus-direct interpulse interval had **0.129200 ms** mean absolute error against the later offset. Zero and a same-ocean calibration fitted on other weeks each gave **0.122480 ms**. The calibration median was zero in every full-panel fold. The early estimate lost 0.006721 ms against each baseline and missed the planned 0.004 ms improvement. These are reused foraging recordings and a new calculation on their published track summaries.

## Coverage and comparison

Three raw rows came from a Pacific development week after a UTC-midnight seam. Another 497 failed the all-four-half clarity screen. The remaining 61 tracks cover 24 UTC dates in 19 ocean-weeks, with 18 distinct calendar weeks across eight deployments. There were no abstentions from missing training weeks. Each score averages tracks inside each ocean-week and then weights weeks equally. The four-half screen uses later readability to decide which forecasts can be scored. The offset forecast itself uses first-half peaks only.

| Panel | Tracks | Ocean-weeks | Early (ms) | Zero (ms) | Fixed (ms) | Weekly wins / ties / losses vs each baseline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Combined | 61 | 19 | 0.129200 | 0.122480 | 0.122480 | 5 / 5 / 9 |
| Atlantic | 46 | 11 | 0.121952 | 0.036404 | 0.036404 | 2 / 3 / 6 |
| Pacific | 15 | 8 | 0.139167 | 0.240833 | 0.240833 | 3 / 2 / 3 |

The Atlantic and Pacific results point in different directions. In Atlantic 2011-W42 (eight tracks), early prediction had 0.762500 ms MAE versus 0.027500 ms. In Pacific 2009-W44 (one track), early prediction reduced error from 1.720000 to 0.700000 ms. Removing the former gave a combined gain of 0.033739 ms and removing the latter gave a loss of 0.063761 ms against each baseline. Removing 2012-W31, the week with the most tracks (13), left a 0.005556 ms loss. Across all whole-calendar-week deletions, gain ranged from −0.063761 to +0.033739 ms for both baselines. Across whole-deployment deletions it ranged from −0.065943 to +0.043260 ms for zero and −0.065943 to +0.047546 ms for fixed calibration. Each deletion refits the calibration.

| Ocean and UTC ISO week | Tracks | Dates | Early MAE (ms) | Either baseline MAE (ms) |
| --- | ---: | ---: | ---: | ---: |
| Atlantic 2011-W36 | 12 | 3 | 0.030000 | 0.031667 |
| Atlantic 2011-W37 | 1 | 1 | 0.060000 | 0.020000 |
| Atlantic 2011-W39 | 2 | 2 | 0.040000 | 0.080000 |
| Atlantic 2011-W41 | 1 | 1 | 0.020000 | 0.020000 |
| Atlantic 2011-W42 | 8 | 1 | 0.762500 | 0.027500 |
| Atlantic 2012-W29 | 3 | 1 | 0.026667 | 0.026667 |
| Atlantic 2012-W31 | 13 | 3 | 0.072308 | 0.044615 |
| Atlantic 2012-W34 | 2 | 1 | 0.070000 | 0.070000 |
| Atlantic 2012-W36 | 2 | 1 | 0.060000 | 0.020000 |
| Atlantic 2012-W37 | 1 | 1 | 0.080000 | 0.060000 |
| Atlantic 2012-W39 | 1 | 1 | 0.120000 | 0.000000 |
| Pacific 2008-W04 | 1 | 1 | 0.020000 | 0.020000 |
| Pacific 2008-W34 | 3 | 1 | 0.060000 | 0.080000 |
| Pacific 2009-W25 | 1 | 1 | 0.020000 | 0.020000 |
| Pacific 2009-W32 | 1 | 1 | 0.000000 | 0.020000 |
| Pacific 2009-W44 | 1 | 1 | 0.700000 | 1.720000 |
| Pacific 2009-W48 | 6 | 1 | 0.073333 | 0.046667 |
| Pacific 2010-W18 | 1 | 1 | 0.200000 | 0.020000 |
| Pacific 2011-W36 | 1 | 1 | 0.040000 | 0.000000 |

## What the comparison establishes

The [parent](../../discoveries/dual-viewpoint-ipi.md) found that clear pulse spacing generally agreed between the two paths. The signed size of the earlier discrepancy did not yield a stable correction here. Both views use the same HARP. Repeated animals, uncertain paths and inconsistent pulse picks remain possible. The selected tracks and large week effects limit generalization. The export's 0.001 ms numeric rounding is finer than the original cepstrum lag grid. A better test would use synchronized receivers, independently localized tracks and blinded same-click peak picks across measured angles.

## Replay

The input is the pinned T-3412 derived export from [Onslow Bay](../../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay), [Point Sur](../../SOURCES.md#s-mbarc-ps-mbarc-point-sur-raw-audio) and [Southern California](../../SOURCES.md#s-mbarc-socal-mbarc-southern-california), prepared by @rskvazh with Antigravity. The HARP data are from Scripps Institution of Oceanography and the Marine Bioacoustics Research Collaborative, with credit to John Hildebrand, Sean Wiggins, Andrew Read, Simone Baumann-Pickering and Kait Frasier as listed in the source ledger. The original records are held by NOAA NCEI under its archive terms. Run these standard-library commands from the repository root with Git history available.

```sh
python -I experiments/dual-viewpoint-path-offset/score.py
python -I experiments/dual-viewpoint-path-offset/check.py
```

Expect `NO_DEMONSTRATED_IMPROVEMENT` and `Independent integer check passed: 61 tracks in 19 weeks`. The checker recovers all weekly scores and deletion comparisons from the Git blob using integer microseconds and exact rational means. The checker print formatting was corrected for Python 3.11 after the first run. Eligibility, forecasts and the frozen cutoff stayed the same.
