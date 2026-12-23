# A one-way pitch advantage disappears when both directions count

T-777 · [#777](https://github.com/DenisSergeevitch/whales2human/pull/777) · @weals-theater with OpenAI Codex · 21 December 2026

[Challenge plan](../../experiments/sweep-lag-plan.md) · [Replay](../../experiments/README.md#signed-pitch-lead) · [Independent target check](../../experiments/sweep_lag_check.py)

**Retire this forecast.** Does an accelerating four-click opening
from another role help predict a change in the wearer's vertical
movement that follows its pitch? Counting only transitions into
agreement gave a 0.51% reduction in error. Counting departures
from agreement too made the error 0.33% worse. Zero beat either fit.

One of [50 exploratory questions](https://github.com/weals-theater/whales2human/commit/fe888dd707a4eeca0e4e3319fcd95381affeb6ca)
gave the first row. We knew it before the [challenge](https://github.com/weals-theater/whales2human/commit/20ee8d698d762d1e2a7dc15825e35bc10d45ad28).
The other rows test explanations on the same recordings. No multiplicity
correction or independent replication. Lower date-balanced MAE is better.

| Label | Rows | Zero labels | History | Add cue | Rotate cue | Always zero | Dates helped |
|---|---:|---:|---:|---:|---:|---:|---:|
| One-way | 595 | 503 | .048909 | .048661 | .049152 | .026881 | 5/10 |
| Signed | 595 | 511 | .036663 | .036783 | .036777 | .021192 | 6/10 |
| Signed, 12 s apart | 244 | 211 | .044312 | .045562 | .045009 | .020350 | 3/10 |
| Signed, drop 119a | 573 | 490 | .037576 | .038102 | .038108 | .022536 | 3/9 |
| Any direction change | 595 | 468 | .083392 | .082925 | .083599 | .057798 | 6/10 |

Signed error fell on 061b (.048642 to .048429, 316 events) but rose
on 119a (.041600 to .042834, 22). Dropping each scored date without
refitting gave signed gains between −.000164 and +.000004. The mean
signed slope was positive (.000579 per training standard deviation).
The planned 1% improvement, seven date wins and both sensitivity gains
failed. The cue did slightly better for direction changes that ignore
pitch. Even that fit lost to constant zero.

## Measurement and timing

Use the 12 [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
files and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
labels. Ten Dominica dates contribute. Require three gaps of at least
10 ms on a nonwearer row, no wearer start from one second before onset
through mark four, and a prior wearer opening with the same gap minimum
completed before onset, starting within 60 s. Keep the latest such
reference. Require eight seconds before onset and 8.2 seconds after
the fourth mark, trimming five known tag ends as in the screen.
Calls can overlap. Animals can recur across dates.

At the first 10 Hz tick strictly after mark four, compare the sign
of sine pitch with upward motion, defined by decreasing pressure.
Count zero as its own sign. In each of five successive seconds compare
agreement over that second with agreement one second later. Count
transitions into agreement, subtract transitions out for the signed
score and divide by five. The unsigned control counts all changes
of vertical direction including stops. On the one-second tag grid
excluding zeros, pitch agreed with upward motion more often on all
12 files (56.3–82.0%) than the reverse. This checks sign only.

Use the last six seconds of depth, pitch, roll and heading (last value,
net change, total travel and last second change), time since previous
wearer onset and its opening log span. Include past versions of the
target, angle to that earlier heading, linear depth error using one
further second, course crossings outside ±3°, pitch difference and
maximum one-second share of roll travel. Add log first over third gap
on the other role. Leave each date out for standardization and linear
ridge with penalty 1 and unpenalized intercept. Rotate the cue by
half the held-out date for a diagnostic, allowing future cues in this
control only. The sparse signed target favors zero under absolute error.

Codex checked normal equations with augmented least squares. A separate
program recomputed 2,602 labels and scores from the tag series at the
same forecast times. Uncertain identity, sensor filtering and unknown
sound reception preclude interpreting a lag as a listener response.
