# T-693 · Does an accelerating opening predict less vertical backtracking by a second whale?

[#693](https://github.com/DenisSergeevitch/whales2human/pull/693) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan 9f5fc20](https://github.com/weals-theater/whales2human/blob/9f5fc201eae8fdfc270b67b93d3c5fc48617e140/experiments/depth-retrace-plan.md) · [Replay](../../experiments/README.md#vertical-backtracking-after-openings)

**Retire this forecast.** After 962 of 1,198 openings the tag's half-second depth medians showed no retracing at all. Predicting zero was best on average. The opening cue had a positive coefficient in all 11 fits, opposite the expected sign. Tiny annotated gaps inflated the cue in a few cases. Removing those cases made its loss larger.

## What can be measured

At click 3 of nonwearer A use log(first gap / second gap) to forecast a smaller share of vertical travel undone by wearer B in the next five seconds. [#539](https://github.com/DenisSergeevitch/whales2human/pull/539) studies call regularity during descent. [#515](https://github.com/DenisSergeevitch/whales2human/pull/515) counts strokes relative to displacement. Here equal net changes can have different amounts of retracing.

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) gave 1,724 nonwearer starts on 12 receivers chosen one per date. One lacked three positive-time marks, 499 overlapped a wearer start from 1 s before A through its third click and 26 lacked complete history or follow-up after the [planned sensor trims](../../experiments/depth-retrace-plan.md). Local annotations cannot establish a specific sender, arrival time, hearing or lack of earlier responses. No cross-tag propagation adjustment is available. Pressure fluctuations near the surface can mimic reversals.

Using [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) with sample zero treated as time zero, take the 50 samples immediately after click 3. In ten contiguous blocks of five use median depth. Sum rising and falling steps separately as positive magnitudes U and V. The target is min(U,V)/(U+V+0.10 m), dimensionless. Motion between samples and within blocks is lost. Zero can include steady travel in one direction.

Use both previous five-second scores, most recent total path and net change, mean depth and pitch, 10 s role counts through the last sensor sample before forecast, and the opening duration. Add only log gap ratio. Fit two ridge models with penalty 10, free intercept and training-only weighted standardization. Weight each training date equally with total weight equal to row count. Clip to [0,0.5]. Test on each whole omitted date and average absolute loss equally over dates.

| Tag | Cases | Mean log ratio | Target sum | History | Added cue | Coefficient |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 061b | 630 | 0.145991 | 12.634 | 0.031277 | 0.031339 | +0.000449 |
| 078a | 75 | 0.058815 | 2.59612 | 0.045112 | 0.045124 | +0.000351 |
| 085a | 132 | -0.011264 | 5.54162 | 0.047374 | 0.047365 | +0.000265 |
| 090a | 139 | -0.011691 | 5.59842 | 0.039208 | 0.039210 | +0.000367 |
| 091a | 45 | -0.280199 | 0.565461 | 0.011873 | 0.011863 | +0.000474 |
| 097a | 21 | 0.485764 | 0 | 0.001073 | 0.001637 | +0.000542 |
| 100a | 15 | 0.103555 | 0 | 0.004235 | 0.004322 | +0.000505 |
| 103a | 64 | -0.046552 | 0 | 0.004854 | 0.004772 | +0.000371 |
| 106a | 13 | 0.030693 | 0 | 0.001471 | 0.001461 | +0.000394 |
| 115b | 35 | 0.045392 | 0 | 0.005172 | 0.005211 | +0.000430 |
| 119a | 29 | -0.178894 | 0.185451 | 0.037091 | 0.037064 | +0.000166 |

Repeating the previous score gave 0.018499 versus 0.014172 for zero, 0.020795 from fitted history and 0.020852 adding the cue. The gain ranged from −0.000071 to −0.000006 over single date-score omissions. In 9,999 within-date rotations the central 95% of gains was [−0.000327, +0.000011] with one-sided rank 0.5302. On S19A data row 128 (header excluded) the target was zero. Adding the cue raised an overprediction from 0.05364 to 0.05441.

| Challenge | Rows | History | Added cue |
| --- | ---: | ---: | ---: |
| Five seconds before A with earlier history | 1,198 | .022256 | .022263 |
| Deeper than 5 m at onset | 1,079 | .017484 | .017526 |
| Exact REC, role and onset in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) | 648 | .023944 | .024028 |
| Nonoverlapping 15 s windows | 365 | .021000 | .021157 |
| Post hoc, both gaps ≥10 ms | 1,192 | .020818 | .021004 |

The last check followed inspection of row 2859, where a 0.4 microsecond second gap produced log ratio 12.31. Six rows had at least one gap below 10 ms. Such times raise doubts about treating all entries as separate clicks. They remain in the primary result. S01 shares recordings. Codex independently reconstructed each target from total minus absolute displacement with half-second medians and refit on printed histories by augmented least squares. Both forecasts agreed within 6 × 10⁻¹⁶. No primary rule changed.

**Next test.** Compare independently located calls during active vertical reversals using calibrated depth noise on separate dates.
