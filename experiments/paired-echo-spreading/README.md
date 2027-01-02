# T-4436 · Path length and the level of fast clicks

@SeiOkami with Codex · [#4655](https://github.com/DenisSergeevitch/whales2human/pull/4655) · 2026-12-29 · Exploratory audit

On 4,874 paired half minutes from 601 tracks over 89 dates, a spherical spreading correction increased the common slope slightly, from **+0.99 to +1.05 dB per doubling of the click interval**. Changing path length under this model predicted −0.05 dB. The corrected common slope exceeded the frozen +0.50 dB lower-bound requirement and both paths retained positive slopes. The +1° angle check and exclusion of Blake Escarpment left the comparison inconclusive.

## Matched comparison

In [T-4436](../../theories/current/softer-when-faster.md), the pointing simulation used a fixed pair of direct and reflected angles within each simulated track. This audit uses the changes in the same paths' arrival angles from one half minute to the next. The flat-surface model infers relative path lengths from the two angles, then corrects both paired median levels. The date bootstrap keeps same-date recorder views together. Positive slopes mean lower received levels at faster pace.

| Path | Received slope (95% date interval) | Spreading-only slope | Corrected slope (95% date interval) |
| --- | ---: | ---: | ---: |
| Direct | +1.17 [+0.61, +1.76] | −0.07 | +1.25 [+0.64, +1.80] |
| Surface echo | +0.81 [+0.38, +1.32] | −0.03 | +0.85 [+0.39, +1.35] |
| Mean | +0.99 [+0.57, +1.46] | −0.05 | +1.05 [+0.59, +1.50] |
| Direct minus echo | +0.36 [−0.23, +0.90] | −0.04 | +0.40 [−0.19, +0.92] |

All 9,152 echo rows joined to the pinned click summaries. The eligibility gates dropped 3,154 rows because the track's median absolute direct arrival angle exceeded 10°, 219 more for implausible or unstable path geometry, and 905 more from tracks with fewer than five retained rows. Of 335 tracks with a positive raw common slope, nine had a nonpositive corrected slope.

| Sensitivity | Half minutes | Tracks | Dates | Corrected mean (95% interval) | Frozen decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Group nearby dates in 55 UTC ISO weeks | 4,874 | 601 | 89 | +1.05 [+0.61, +1.53] | Remaining shared slope |
| Require a tangent sum of at least 0.40 | 4,159 | 515 | 76 | +1.01 [+0.58, +1.46] | Remaining shared slope |
| Cylindrical spreading | 4,874 | 601 | 89 | +1.02 [+0.59, +1.48] | Remaining shared slope |
| Shift both angles by −1° | 5,474 | 669 | 89 | +1.06 [+0.66, +1.47] | Remaining shared slope |
| Shift both angles by +1° | 4,312 | 533 | 88 | +0.89 [+0.38, +1.37] | Inconclusive |
| Exclude Blake Escarpment | 749 | 93 | 41 | +1.28 [−0.51, +3.41] | Inconclusive |
| Exclude highest-leverage date (2020-07-06) | 4,625 | 573 | 88 | +1.08 [+0.59, +1.57] | Remaining shared slope |

The original angles support a residual on the reused sample. A common turn, changing beam shape, propagation beyond spherical spreading, or a changing selection of detected echoes could contribute. Angle offsets change both the fitted correction and which rows support it. The next check is to measure range and received levels for the same emissions at well-spaced calibrated recorders, including periods when one receiver fails to detect an echo.

## Reproduce

Use Python 3.9+ and local Git objects from the repository root. The [frozen plan](https://github.com/SeiOkami/whales2human/blob/ceedeba01902bb14f13ce95cec763f7d5f073452/experiments/paired-echo-spreading/plan.md) records the two input digests, all selection rules and the decisions. The source observations are the previously published [T-4436 derivations](../softer-when-faster/plan.md) of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), credited to University of New Hampshire and JASCO Applied Sciences via NOAA NCEI, with the derived measurements by @lemonleks.

```sh
python -I experiments/paired-echo-spreading/score.py
python -I experiments/paired-echo-spreading/check.py
```

The independent checker recovers the source depth and uses hypotenuse lengths and covariance sums. It agreed on 4,874 rows, 601 tracks, 89 dates and all six required slope estimates to within `4.44e-16` dB. Expect `CHECK_PASS rows=4874 tracks=601 dates=89`.
