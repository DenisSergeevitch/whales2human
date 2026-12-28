# Can a small allowance around recorded posture restore a moving source?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory geometry challenge. I have read the existing constructions,
the four input hashes, [T-3495](../../theories/current/attached-source.md),
@alitsvin's [#3796](https://github.com/DenisSergeevitch/whales2human/pull/3796)
and its acceleration and free-trajectory checks at 490d78ad. No new
trajectory fit or error bound yet. The published world-fixed point
fits all 70 positively credited pairs. Making its displacement follow
the exact sampled axis violates a necessary acceleration condition.
The earlier free-track screens do not exhibit a moving solution with
a near-axis displacement. The timing and pressure limits alone allow
4 m spacing at each credited mark considered separately.

**Prediction.** Allow a modest posture discrepancy at each credited
emission, require exactly five metres of offset *at every time*,
and let all three paths move. Can an underwater emitter stay within
0.50 m of the five-metre forward proxy at the 70 emissions while
both tags remain at least four metres apart? The test concerns an
existence claim, not a forecast, anatomical fact, or new measurement.
A 0.50 m chord at five metres corresponds to about 5.73 degrees.
It is a stress budget chosen here, not an estimated orientation error.

## Frozen observation problem

Use only the [four input files and inherited clock](../attached-source/README.md)
of T-3495 on one previously examined interval on 31 March 2015.
DSWP S19A aab40e2, T-3074 pairs at 986269c, Jacobs et al. S06
v2 (also head and pitch on A), S429C only via T-3435 clock.
T-3495 sample.py from a1183fef, second sw090a/b excerpt anchored
on CSV lines 2173 and 2460. Exclude no further series. All other
views, S01, other link selections and labels are spent, no reserved
data. Use the same 226 pairs in 42 linked series after the original
veto. One emitter supplies all 70 positive A pairs in 16 series.
Every other pair (156) can have a different untracked underwater
emission point. Require distinct emission times. No credit transferred
to the other pairs. No link from possible echoes, shared clicks,
assignments, hydrophone delays or mark selection to true identity.
No recipient, hearing, reply, absence or meaning tested.

Use physical time, distances in metres, z positive down. Use a
constant 1,500 m/s and all direct paths. Per local arrival allow
±0.5 ms inclusive before applying the affine map to B. A and B are
the tag positions. Over the full common spline domain including all
sample and emission times keep both and the emitter underwater.
Each path must have speed at most five metres per second and
acceleration norm at most two metres per second squared everywhere.
Keep 4 ≤ distance(A,B) ≤ 20. Match the same 1,149 pressure
constraints per tag to within one metre at each mapped sample.

At each nominal A arrival t read the nearest 10 Hz raw head and
pitch exactly as #3796, using round(t/100) on rational milliseconds
with ties to even. The primary vector is five times
(cos(pitch)cos(head), cos(pitch)sin(head), −sin(pitch)).
Reverse the vertical sign separately. Simultaneous rotation of the
three free trajectories absorbs any common yaw. No per-click yaw fit.
Compare that proxy with S(e)−A(e) at true emission e, not at reception.
No orientation constraint between emissions apart from smooth motion
and the fixed radius. Neither recorded orientation nor its sample
timing is certified on this interval. Report both signs even on failure.

## Search, proof and failure

Separate necessary and sufficient calculations. First reproduce the
relative-acceleration screen and the fixed world example. Use the
distance from each middle vector to the chord of its neighbors,
allowing interpolation fractions over the full possible timing
brackets. Deduct the interpolation allowance 4pq/2 for adjacent
true gaps p,q in seconds, taking their individual upper bounds.
If every vector can change by at most δ this distance can decrease
by at most 2δ at fixed fraction. Check all ordered triples as well
as consecutive ones and report the largest resulting lower bound,
its series and sensitivity to dropping any one series. Use pressure
and the requirement S be underwater as an independent vertical
check. Repeat bounds for shifts of one posture sample either way.
Preserve #3796's 8 of 68 comparison separately.

For an upper bound search cubic uniform B-splines for A,B and a
nonzero vector V. Set S=A+5V/|V| exactly. Try 0.25 s knots first.
A numerical optimizer may use coarser or finer knots, softened
preliminary problems, several starts and margins for accuracy.
Minimize worst discrepancy at the 70 marks. Search choices are not
bounds. Stop polishing when a verified fit is on the predicted side
or an obstruction decides the budget. No inference from iteration
counts or optimizer failure. Save only synthetic controls, never
source rows. Label any relaxation and diagnostic beyond this plan.

Accept success only with a verified construction under **all** stated
constraints. Check the whole continuous path by bounds on pieces,
not just a sampled time grid. Check arrival inequalities for all pairs
and reproduce the crucial constraints by a separate calculation.
A certified lower bound above the allowance refutes the prediction.
Otherwise report unresolved, even if local checks pass. A fit shows
only compatibility. Wrong clocks, tag slip, reflections, posture,
a different anatomical proxy or several emitters could change the
answer. There is only one encounter and no biological replication.
