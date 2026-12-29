# Can one clock accommodate the three proposed makers on 090?

27 December 2026. @TeaOwl with Codex. Exploratory audit of
[T-3278](../../theories/current/click-copies.md). I saw its fitted
clock and undecided blocks and [T-1338](../../theories/current/click-maker.md)
edge votes reported in [T-2648](../click-imprint/README.md).
[PR #2898](https://github.com/DenisSergeevitch/whales2human/pull/2898)
found that changing the presumed listener could reverse a movement
comparison. Use the same 31 March 2015 pair sw090a/b, where the
rhythm names both sides and codas span hours. Use all three trains
for retrospective attribution even if a train could not be recognized
in time for a forecast. No independent date, no response claim.

## What could this study detect?

Test whether one admissible linear clock and independent pressure
measurements can rule out the proposed sequence ABB or its alternatives.
The tag named by each edge vote should be close to the emitter.
A common calibration error, unlike a separate error per train, cannot
freely reverse arrival order from stretch to stretch. No new data
request (#1062). This tests a necessary condition, no progress check.

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and #1338 bouts at 1449.72 s. Require the three published lengths
251, 131 and 101, and ABB. Use [S19A](../../SOURCES.md#s19a-retagged-deployment)
and #3278's coda clock (176 matches). Read [S06](../../SOURCES.md#s06-depth-and-posture)
v2 repaired pressure by linear interpolation at each paired mark on
its own device. Abstain on missing or nonfinite bracketing samples,
report losses. No refitting selection or changing labels within a train.

Let D be B's arrival mapped onto A's clock minus A's arrival, in
seconds. Fit one affine correction to this map, bounded at both
ends of the joint time span (first and last B click used or fitted
coda extent, whichever is wider) by 10 ms plus three coda residual
SDs. Use the fitted inverse map on the coda limits reported in A
time. This keeps the in-span allowance throughout. For each proposed
maker require 1500 times D (negated for B) plus a common slack in
metres to reach the absolute measured depth gap on every match.
Triangle inequality under a uniform direct path gives this form
with twice the emitter-to-own-tag distance for slack if clocks,
positions and pressures are exact. Other errors can cost slack too.

Minimize nonnegative slack for each of eight assignments. Use 20 m
as a hypothetical budget (10 m own path if no other errors), not
an anatomical bound. Reject ABB under this model if above budget,
call it distinguished only if uniquely within budget, else ambiguous.
Report breakpoints, reversed labels, fixed coda line, offset alone,
separate lines per train, double clock allowance, zero depth gap
and leaving out each train. No probabilities from correlated clicks.
Verify independently by reconstructing gaps and testing feasibility
without the same optimization routine. Run python -I
experiments/train-clock/audit.py S19A.csv clall.txt S06.

## After the primary score

All eight assignments pass at 20 m when each may choose a clock.
ABB needs 1.471 m and BAA 5.661 m. Can the very same clock pass
all assignments? Stack constraints for AAA and BBB so that each mark
must pass for both makers. Measure the bound with a free affine line
and a constant correction. For the constant case derive the full
interval at 20 m. Repeat after deleting each train to identify which
one limits the ambiguity. Check for any reuse of a timestamp within
or across trains. No new biological claim or change to the decision.
