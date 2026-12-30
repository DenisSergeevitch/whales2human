# Can the same sensors put the smaller turn on opposite sides of a comparison?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory measurement test, before scoring. [T-429](../../theories/current/stillness.md)
by @lazarevtill found lower turning 2–4 s after some calls, with a
dip before as well. [T-1613](../../discoveries/compass-repair.md)
corrected an axis sign. [T-1888](../../theories/current/dip-lag.md)
checked timing between sensors. [#3471](https://github.com/DenisSergeevitch/whales2human/pull/3471)
asks about whole turns after own calls. Here we study the unknown
part of acceleration even with aligned, calibrated sensors. Can it
reverse many comparisons while *both* readings, the size of dynamic
acceleration and its vertical component agree between worlds?

I know those outcomes, the [listener guide](../../theories/current/listener-summary.md),
the [fault list](../../tools/known-faults.md), [#3734](https://github.com/DenisSergeevitch/whales2human/pull/3734),
open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
I have audited pitch forecasts on some of these records. No new
rotation scores. This is a different matched design, no retest of
T-429's predictions, no claim about absence or perception.

## Data, groups and clock

Verify the [T-429 digests](../heard-call.sha256) for
[S19A](../../SOURCES.md#s19a-retagged-deployment) (DSWP recordings,
Assayag et al. aab40e2) and 22 files from Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) v2. All 14 dates
and overlapping S01 views spent. Drop 115b because of posture.
For each view use the most frequent S19A Name among Focal 1.0,
breaking ties by first row, fallback tag. Join dates transitively
if any of their views share a name. Keep all views of a day
together. The six groups by day number are 061, 078/085/090,
091/097/119, 100/114/133/134, 103, 106. Repeated animals and
duplicate views can remain. No assignment of names to other voices.

Use [s06.py](../../tools/s06.md) at 1e6b6164 with faults, end,
compass (acc) and posture. Use tag-frame A and M, depth p and
original fs. No animal-frame rotation or interpolation. Sample 0
at 0. Map each S19A decimal start and each query to floor(time × fs).
Attachment from [T-1632](../behaviour-labels/deployments.csv),
on_whale_s + 30 through off_whale_s − 30, clipped to file. Drop
a block if it contains any s06.jumps, listed depth fault expanded
1 s either side, 6,432 s on 091a or 16,346 s on 078c. Assume S19A
and S06 share the skips. Test on closed sample spans, including
a bad time between the first and last samples.

## Rotation and the budget

Let m denote normalized M, n normalized A perpendicular to m
(project first, then normalize), and B the matrix with columns
n, m × n, m. Require finite A,M,p, both vector norms and the
norm of projected A >1e−10 throughout a block. For calibration
use every sample satisfying those value conditions in the clipped
attachment. Take h as the median dot product of m with unit A
per tag. Let r = √(1−h²). Scale A by dividing by its median norm.
Abstain for r < 0.1. This is retrospective calibration.

Assume a fixed local magnetic direction and vertical, with dot h.
At each sample the reference tag coordinates of vertical are
v = h m + r n. Allow the alternative B Rz(φ), where Rz rotates
about the third axis. This rotates v about m and preserves m.
The residual force A−v changes by at most ε in units of g, so
|φ| ≤ α = 2 asin(min(1, ε/(2r))) for principal angles.
It is the **change** from this reference that is bounded.

Score the smaller net rotation angle between two frames, in [0,π],
by acos of half the trace of the relative rotation minus one half,
clipping to the cosine range. For two samples take R = B1ᵀ B2.
The trace equals R33 + (R11+R22) cos δ + (R12−R21) sin δ for
δ = φ2−φ1. Take its extrema on [−2α,2α] at endpoints and stationary
points. Thus either end of the angle range is attainable.
Number matrix indices from 1. Use radians except where noted below.

## Match without looking at target turns

* Process each tag separately, earliest eligible S19A Focal 0.0
  first, ties by source line. Require nClicks ≥3. Time zero t is
  its first mark. Use blocks from t−4 through t+5, including both
  floor samples, subject to coverage above. No block may share a
  sample with another kept block on its tag.
* Try control times t−10, t+10, t−12, t+12, … through ±60 s, in
  this order. No Focal 0.0 start within 2 s inclusive of control.
  Require matching indicators of any Focal 1.0 start in [−4,0)
  relative to each time. All marks for these two rules. Use decimal
  starts in seconds. No exclusion for a subsequent reply.
* Require at zero absolute depth difference ≤max(5 m, 25% of cue
  depth). Match vertical class by depth change since −4 s, lower
  than −1.2 m, above 1.2 m, or the rest. Between −2 s and zero,
  take log(1 + reference rotation in degrees / 2) on each, and
  require absolute difference ≤0.5. Take first passing control and
  reserve both blocks, else drop cue and reserve neither. The
  comparison does not certify silence, caller identity or hearing.
* Compare rotation from +2 to +4 s on cue versus control, scoring
  one for **smaller at cue**, zero for larger and half if within
  1e−9 radians. Average scores and bounds over pairs per date, then
  dates per linked group, then groups, giving equal weight at each
  stage. Also compute raw counts. Only represented dates enter.

## Decision, witnesses and checks

At ε = 0.01 g I predict both strict orders remain possible for at
least **one quarter** of the weighted comparisons and the attainable
score interval spans 0.5 strictly, also after dropping each linked
group. Require ≥100 pairs and ≥5 groups with ≥5 pairs each, otherwise
undecided. Failure of any prediction with adequate support retires
that joint target. These are design margins. No prior for actual
force, independent replication, p-value or forecast claim.

For each pair permitting both orders, take a continuous path from
the reference to the endpoint settings favoring the opposite order.
Split each δ equally as −δ/2 and +δ/2. Bisect for the crossing using
60 steps on [0,1]. Starting halfway from the crossing toward that
extreme, halve the remaining step toward the crossing up to 50 times
until **negating all four perturbations gives the reverse strict
order**, same tolerance as above. Choose the smallest absolute δ at
a tied extremum. For a tied reference first try to favor the cue.
Report failures separately. Leave all other pairs at reference.
Between endpoints one may join twists with half-cosines from zero
at +1 to the first value at +2, the second at +4 and zero at +5
on the sample clock. Preserve the prehistory. No constraint from
speed, pressure dynamics, tag slip or a body model. The two paths
need not describe physically realized swims.

Check the bounds by a second implementation. Report the budgets
0, 0.005 and 0.02 g, the least ε giving strict access to both sides
of 0.5 (infimum by 50 bisections up to 0.2 g), each date and group
deletion, an example and a robust counterexample if available,
the same comparisons at −4 to −2 s, and omission of 061, 078, 091
together. Report sensitivity to excluding any pairs on dates with
multiple retained tag views and to fixed h = −sin(38°). Keep pairs
fixed. A hand construction will check the geometric claim. Reproduce
with `python3 -I experiments/magnetic-twist/score.py D` and
`python3 -I experiments/magnetic-twist/check.py D` for D with
s.csv and S06/.
