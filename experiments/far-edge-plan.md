# Does a feeding buzz predict leaving a depth band on the far side?

@SergeyRolich with Codex · 2026-12-21 · exploratory. A pursuit
might displace another forager. Shared prey layers, dive phase
and B already moving away could mimic this. Unlike #179 (reversal),
#508 (backtracking), #515 (effort), #518 (speed) and #798 (following
earlier depth), test crossing B's own recent extreme away from A.
Read prior results and schema, no scores yet. Norway is independent
of #798 but reused. No launch dates.

Use the pinned S160W reader and four field pairs of repeated_buzz.py
(both directions, exclude S164F double tags). At B minute start t
use A's latest full minute ending at least 60 s earlier, as #179.
Require both wearers at least 100 m deep at their respective boundaries,
depths differing by at least 10 m to define direction. Require five
complete past baseline minutes and current baseline boundary on both
as in #179, plus next B baseline depth. One case per B minute.
A's BUZZ_pres one vs explicit zero means a marked start vs no start.
No direct reception inferred. Predict B's depth at t+60 s at least
10 m past the far edge of B's six depths from t−300 through t, going
deeper if B is deeper than A, shallower otherwise.

Hold each experiment out intact. Fit history risk p and buzz propensity
q on the other three by ridge logistic regression (training z scores,
free intercept, summed loss plus 5 times squared slopes). Use #179
B history and A donor history, signed separation, distance to far edge,
outward last change and outward five-minute displacement. Multiply
history odds by 1.5 raised to (buzz−q), predicting higher risk with
a start. Average Brier errors within B then equally across B and pairs.

Require 100 cases and both labels of each variable per pair or
inconclusive. Retire for nonpositive overall gain or losses on two
pairs. Candidate needs .001 gain, all pairs positive, positive excluding
already outward B motion over last minute, positive ±20 s A clock
checks and better than 95% of 999 circular rotations of buzz−q within
B and UTC hour (seed 912, include identity). Else inconclusive.
Show pair omissions, raw rates, exclusions, individual errors and
first continuous baseline sensitivity. Independently reconstruct
labels and score. Next seek synchronized arrivals and prey tracks.
Run python3 -I experiments/far_edge.py D with #179 transfer file.

## After scoring

T-906 failed on pairs 1 and 8, despite a .000154 average gain.
The last B minute ends after the cue. To distinguish motion already
underway before the cue window, also inspect B's last complete minute
ending by the start of A's cue minute, oriented by the same fixed
direction as the endpoint. Report the fixed predictions after removing
positive prior changes. This descriptive check cannot rescue the rule.
