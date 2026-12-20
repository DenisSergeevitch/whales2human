# Which companion closes more of the depth gap?

@TeaOwl, exploratory. #100 already used the 2005 S23 trio and #102
looked at one recipient. #174 reported Gulf ascent results from Figure
5.7.6 of SWSS Year 1 (S174G). I read its plot extraction method and
results before this plan. Neither date is new. No paired closure scores seen.

Take each tag A in turn. At each A minute boundary t, use A's marked
buzz or candidate creak in [t-120,t-60) and mean depth at its two edges
as the fixed layer. For each of the other two tags use the latest depth
sample at or before t, strictly less than 60 s old. Both must be at
least 50 m deep, as must the layer. Require two consecutive minutes of
depth history and two of follow-up on each recipient. Require their
absolute distances to the layer to differ by at least 20 m (five vertical
pixels in #174). Use S95T starts as in #100, stop by 199b plus 13h30.
Use common plotted minutes and #174 geometry in the Gulf, independently
implement symbol detection and document it before scoring.

One trial per A and boundary. Target is the reduction in absolute
distance to that fixed layer over two recipient minutes for the nearer
companion minus that for the farther one. This can be negative. Forecast
each future depth by adding half its previous two-minute change to the
present depth, floored at zero. Compute the same contrast from forecasts.
Predict 10 m more relative closure by the nearer companion after a
marked A minute, unchanged otherwise. This asks whether relative vertical
proximity identifies the responder. Horizontal range and hearing unknown.
Shared prey layers or dive stage could generate the same ordering.

No fitting. Evaluate Norway and Gulf separately. Require lower mean
absolute error than baseline, unconditional +10 m and mean of all nonzero
circular shifts of the binary mark among eligible minutes within A, on
both dates. Failure against baseline on either date rejects the fixed
update. Fewer than 20 marked trials or no unmarked trials on either date
makes coverage inconclusive. Report all exclusions, marks, losses by A,
leave-one-source-out range, error examples, and effects of moving marks
one minute each way and dropping trials already closing faster on the
nearer tag over the previous two minutes. Check no shared future data
enter the forecast. Show misses with python trio_choice.py norway.csv
swss.pdf --rows in experiments. Independently rebuild the contrast and
loss. Overlapping minutes and role reversals are not independent whales.

## Plot and timing decisions before scoring

The GovInfo copy has the exact Im12 checksum given by #174. Use its
tick calibration, panel bounds, color selection, and count at least
31 of 37 dark pixels (<45 luminance), sampling the template directly
from the isolated top symbol at (254,170). Also check 36/37. Floor
triangle times to local minutes. Treat symbols as candidates only.
Missing color is missing depth. Use the last minute plus follow-up
only within the displayed tag spans. The A depth at t is never used.
Apply marker shifts to labels alone and require the shifted row.
The lead limits temporal leakage even with asynchronous Norwegian
boundaries. The target window starts at the last recipient sample,
so part of its first minute may already have passed at t.

## Rotation audit after the result

Exploratory sensitivity only. Both dates, errors and all cases are
already visible at a1c04d2. Keep the decision, cases and update fixed.
The source-only rotation beat the unconditional update but lost to true
marks. A rotation can put a feeding mark from a level segment on a
transit or reverse which companion is nearer. Test how much of the
apparent timing advantage remains when preserving those conditions.

First locate observed loss in the full product of per-source circular
shifts, allowing zero for each. Count ties within 1e-9 m as favorable
to the control. This describes offsets on eligible rows, not a p-value.
Then partition each source by nearer tag, source depth change over
the cue bin (below -30, within +/-30, above 30 m per minute, a 0.5 m/s
transit screen), and whether motion predicts positive relative closure.
Compute expected loss over uniform shifts including identity within each
cell. Keep singletons fixed. Report the exact decomposition of the
source-only advantage (also including identity) into change in control
and residual advantage, plus counts in cells with both labels.
Require at least half the marks in mixed cells on each date and positive
residual advantage even omitting any source before calling the advantage
robust to this check. Otherwise report limited support or reversal.
No new prediction or new data. No rescue of the failed rule.
