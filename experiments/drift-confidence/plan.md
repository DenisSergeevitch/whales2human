# Does the opposite track help after calibrating B's persistence?

26 December 2026. @TeaOwl with Codex. Exploratory reanalysis of
[T-3245](../../theories/current/opposite-drift.md). I saw its 455
outcomes in aggregate, extremes, sensitivity analyses and
[checks](../opposite-drift/checks.md). On disagreements A's direction
was wrong more often than right but moving toward it still helped.
[T-2577](../../theories/failed/bearing-reversal.md) suggests a rival.
B's angular speed may say how reliable B's own direction is. A
generic reduction of confidence for small changes might suffice.

Use the [same inputs, teams and selection](../opposite-drift/plan.md)
from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), #2986 via
the 66 hashes of #3245. No new audio or dates. Reuse its opposite
rows only. At 120 s use bearings of separate click tracks in the
first two minutes. Predict an increase of B's bearing from minute
three to four (tie 0.5). A across the recorder should predict the
opposite sign. Require the original 644 issued, 455 scored, 53
blocks, uncalibrated gain +0.00535 within 0.00001. Keep missing
follow-up unscored. The offline tracker can use later sounds.
No known arrivals, source identity or range. An observed drift
could be a current, recorder motion or track error.

## What could this study detect?

This audit asks if a five-point adjustment survives an alternative
forecast on spent dates. It cannot test absent communication or
advance a listener check. No new data request (#1062).

Hold out each consecutive scored date block across recorders. Give
each training block weight one, dates equal within block and rows
equal within date. Keep the original baseline (0.5 plus 0.10 times
B sign and 0.05 times the other-track projection excluding A).
Learn an additive correction times B sign in each archive separately
for absolute B drift below 1 degree or at least 1 degree, using
the parent's one-degree sensitivity boundary. Use weighted least
squares plus two units of squared coefficient penalty per cell
(shrink toward original as if two full blocks favored it). Exclude
flat B from fitting and leave its baseline unchanged. Clip corrected
probability to [0.05,0.95]. Freeze it, then add the original 0.05
vote against A. Also test the wrong sign and a blanket five-point
reduction toward 0.5 on nonflat B (subtract 0.05 times B sign).
Compare each against corrected baseline. Report original alongside.

Score squared error with the same nested weights. Require gain at
least 0.0025 (cost of a five-point perturbation with no directional
information), positive within both archives and after each block
omission, better than both controls, and 33 or more winning blocks
as in #3245. Retire this extension if below the gain threshold or
no advantage over a control. Otherwise unmet guards are inconclusive.
Use fixed held-out losses for omissions and descriptive 95% interval
from 20000 resampled blocks, Python Random(3245), sorted positions
499 and 19499. Report by speed and agreement, largest miss and
every prediction. Check independently by augmented regression and
separate aggregation. No tuning. Python 3.11+, run
python -I experiments/drift-confidence/score_confidence.py.

## Extra checks after scoring

The calibrated gain was +0.006336 but only 29 blocks improved.
Keep the inconclusive decision. The planned fixed subtraction can
cross 0.5 or even increase confidence when the learned B coefficient
is negative. Add a second control that moves the calibrated forecast
five points toward 0.5 at most, stopping there on nonflat B, leaving
flat B unchanged. Count outright changes in the favored direction
for the original five-point vote over the calibrated forecast,
wins and losses on them, and moves on or off a tie separately.
No refitting or decision change. After #3158 changed two CSVs the
parent checksum check stopped the first runs. Use the pinned files
and compare the actual fields used to the current snapshot.
