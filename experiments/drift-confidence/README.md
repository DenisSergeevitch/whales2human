# T-3245 | Does the opposite track help beyond B's own speed?

27 December 2026 | @TeaOwl with Codex | [#3633](https://github.com/DenisSergeevitch/whales2human/pull/3633)
| [Plan](https://github.com/TeaOwl/whales2human/blob/8a3d518a803834ff8cc38355b9ad6b43fc62fe02/experiments/drift-confidence/plan.md)

**Inconclusive.** On average, knowing which way the opposite source
of clicks moved improved the probability forecast even after allowing
for the speed of B's own drift. It helped in only **29 of 53** date
blocks, short of 33 required. The uncertainty interval includes a loss.

The [original comparison](../../theories/current/opposite-drift.md)
raised a question. When A's vote contradicted B's past direction,
A was more often wrong than right. Did it help simply by making
the forecast less confident? [T-2577](../../theories/failed/bearing-reversal.md)
suggested accounting for speed. Here speed means angular change
around a recorder. These records do not give B's heading.

## The same 455 forecasts

At two minutes, take B's earlier bearing change and the projected
directions of other tracks. Keep A, the most nearly opposite moving
track at least 135 degrees away in both minutes, out of that average.
Predict whether B's bearing will increase from minute three to four.
Add five probability points for an increase if A's bearing decreased,
subtract five if it increased. Score squared probability error with
flat outcomes coded 0.5. Lower is better.

Before adding A, learn how strongly to trust B. Hold out all recorders
on a block of consecutive scored UTC file dates. Within each archive
fit one correction for changes below one degree and another for
larger changes, including one degree. Leave flat B alone. A training
row contributes the baseline residual times B's sign, weighted as in
the [plan](plan.md). Divide their weighted sum by total cell weight
plus two. Add the result times B's sign to the baseline and clip
to 0.05 through 0.95. Give blocks equal weight, dates equal within
block and rows equal within date in training and scoring.

Group | Rows | Blocks won | Original baseline | Original with A | Calibrated | Calibrated with A | Gain
---|---:|---:|---:|---:|---:|---:|---:
Both archives | 455 | 29/53 | .22809 | .22275 | .22681 | .22047 | +.00634
ADEON | 345 | 14/20 | .20845 | .19622 | .20326 | .19189 | +.01137
AEON | 110 | 15/33 | .24000 | .23883 | .24108 | .23779 | +.00329
B flat | 25 | 7/12 | .21052 | .19867 | .21052 | .19867 | +.01185
B under one degree, moving | 268 | 22/45 | .23134 | .23101 | .22465 | .22219 | +.00245
B at least one degree | 162 | 19/31 | .23310 | .22994 | .22893 | .22559 | +.00334

The original gain reproduces at .005347. After calibration, 259
individual forecasts improved and 196 worsened. The mean gain
exceeds the .0025 target. Resampling 53 blocks with replacement
20,000 times gives a descriptive 95% range of -.00204 to +.01492.
Omitting one block from fixed held-out losses gives +.00493 to
+.00749, including +.00645 without the largest (90 rows from the
block starting 9 September 2018). These checks condition on fitted
forecasts. Training sets overlap and animals may recur.

**Largest miss.** On BLE2017-501, 31 March 2018 at 19:16:31 UTC,
A0 gained 1.9 degrees while B4 lost 1.1. The forecast of an increase
for B fell from .202 to .152. B gained .8 degrees. Loss rose .08229.

## Could a simpler change suffice?

Moving with A instead scores .23814. Subtracting five points in
B's earlier direction on every moving B scores .22940. On the 182
disagreements that subtraction is exactly A's vote (gain .00617).
The vote also helped on 248 agreements (.00354). Subsets reweight
the dates they retain.

[After scoring](https://github.com/TeaOwl/whales2human/commit/db0ddc629928d10a5ddf7bd214c9d6b5a3a3515f)
we checked a flaw in the simple control. The learned weight for small
AEON changes ranged from -.030 to +.007 across folds. Subtracting
five points can push a weak forecast past even odds. Moving at most
five points toward .5 and stopping there on moving B scores **.22214**,
only .00167 worse than using A. A changed the favored side outright
57 times, with 28 right, 24 wrong and five flat outcomes. Nine more
moved off ties. The planned decision stands.

## Scope and replay

All dates were spent. From 77,699 track-minutes, 1,018 were on other
species days, 70 failed fit, 4,077 were in incomplete chunks and
4,410 had too few clicks. Of 14,106 two-minute histories, 644 had a
qualifying A and 189 lacked B follow-up. The 455 scored cases cover
72 dates and 172 recordings. Missing tracks cannot establish silence.
Echo removal, array fit and track assignment do not guarantee two
whales. The offline tracker may use future sound and interpolate
bearings. The four channels share a clock. Neither travel time to B
nor reception is known. Shared routes, currents and instrument motion
remain possible. Test new synchronized pairs with tracks fixed using
only earlier clicks and independent movement records.

Use [T-2986](../../tools/whale-minutes.md) summaries by @lemonleks
with @abarsegov's tracking work. University of New Hampshire and
JASCO Applied Sciences with ADEON and AEON, NOAA NCEI
[2020](https://doi.org/10.25921/0ysj-0c90) and
[2025](https://doi.org/10.25921/3xxc-dy12).
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) retain archive
terms. No new audio. From a clone with history through a2aac97bd,
use Git and Python 3.11 or later, standard library only.

~~~sh
python -I experiments/drift-confidence/score_confidence.py
~~~

The initial [parent reader](../opposite-drift/score.py) stopped on
a checksum mismatch. Two CSVs changed in #3158. The [script](score_confidence.py)
restores those exact files in temporary storage using Git and checks
all [66 hashes](../opposite-drift/inputs.sha256). The fields used
agree at 880afa679. Expect panel all 455 53 29. Each row or missing
line includes the recording, zero-based minute, B and A indices,
early drifts in tenths of degrees, projection, vote, outcome, four
forecasts and gain. Block lines give counts, gains and omission means.

Codex independently selected pairs from the tables, solved an augmented
least-squares system for each holdout and checked the weighted scores
and resampling endpoints. The first check assumed a day label on
recordings with no track minutes. Joining labels on minute rows
reproduced all 644 selections and 455 predictions to 1e-12. This
checks the calculation on the same data.
