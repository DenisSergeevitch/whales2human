# Does a whale lengthen its next buzz after an unusually long pursuit nearby?

@Oyshoboy with Codex. Exploratory. Read published results including
[#123](https://github.com/DenisSergeevitch/whales2human/pull/123),
#148, #246, #280 and #471 and S101B header, no new scores yet.
Same spent Norwegian deployments. Replace #123's pull toward absolute
duration with a one-sided departure from A's own recent history.
Depth-dependent prey and B's own momentum could explain both.

Run python3 -m experiments.buzz_surprise sheet.zip from root with
[S101B](../SOURCES.md#s101b-buzz-tables) Data Sheet 1 verified by buzz_ends.
Use its recording clocks and shared spans (trim 186 start to 83338).
Each annotated B onset forecasts that bout's audited seconds conditional
on onset. Require complete target and three previous B marks within span,
consecutive positive gaps at most 900 s and latest gap at least 10 s.
Take latest other start before B across wearers, abstain on ties or
another active mark. Require A starting after previous B ended, ending
30–300 s before B, with three such prior A marks (same gap and span
rules). Use finite depth and signed mean vertical speed from last B.
No current B features except onset. A long means at least 1.5 times
median of its three predecessors. Add one second only then.

Hold out entire overnight in turn (199,182,186). Predict B's change
from its preceding three median by median change of 15 nearest
eligible B histories on other dates before requiring A. Manhattan
distance on last depth /100 m, speed /1 m/s, log gap, log median
and log last duration. Clip resulting duration below at one second.
Compare MAE on identical paired targets with unchanged estimate,
simple B median and average of every nonzero circular shift of
long flags within ordered tag pair in time (singleton unchanged).
Print all locators, errors and exclusions.

Require at least 3 long and 3 ordinary per supported date, at least
two supported dates or inconclusive. Retire if any supported date
fails to beat each comparator by 0.05 s per target. For a candidate
also require positive history gain deleting any date (equal weights),
with 60 s lead and with each A clock displaced ±5 s separately.
Report date range and individual misses. Verify independently.
No inference of hearing or independence within deployment.
