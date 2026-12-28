# Can ideal tag readings decide which of two turns was smaller?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory follow-up to @lazarevtill's
[T-429](../../theories/current/stillness.md).
See [movement and hunting](../../theories/current/listener-summary.md)
and [listener forecasts](../../theories/current/listener-map.md).
A rotation dip 2–4 s after a non-wearer coda also appears before
the event. [Compass repair](../../discoveries/compass-repair.md)
left the third prediction standing. [T-551](../../theories/failed/turn-timing.md)
used a different comparison within exchanges. We ask a prior question.
Can two motions with identical measurements give opposite rankings?
The rival is a small horizontal acceleration mixed into apparent tilt.
There is no forecast, identified listener, assumption of hearing,
independent sample, claim of a response or progress change.

## Two separate claims

1. **Exact synthetic counterexample.** Construct two smooth rigid-tag
   motions giving identical ideal pressure, three-axis specific force
   and magnetic readings at all times. Require equal speed magnitudes,
   position and velocity reunited outside the perturbation, yet opposite
   signs versus a 3.7°/s control in the 2–4 s net rotation comparison.
   At the main amplitude below require horizontal speed between 1 and
   2 m/s, forward-axis error below 10° from velocity, total acceleration
   below .21 m/s², jerk below 1 m/s³ and angular speed below 12°/s.
   These are explicit kinematic conditions, not validated species limits.
   Failure of an equality or bound retires this example.
2. **Scale on measured orientations.** Keep the corrected T-429
   selections and match indices fixed. At .20 m/s² ask whether the
   two sign choices below **straddle .50** for prediction 3 and after
   leaving out each recording date unit. Require strict inequalities in
   every comparison or the empirical sensitivity prediction fails. Give
   prediction 1, both together, a constant sign, and .05 and .10 m/s²
   as secondary comparisons, including failures. This tests a size of
   perturbation on the measured angle series. **We do not fit either
   synthetic trajectory to the field accelerometers or depth.** The
   existence argument alone therefore cannot overturn the measured dip.

We have read those comparisons and sensor corrections, worked with
S06 and S19A on other questions and inspected input schemas. We know
the geometry and have not scored these perturbations.

## Motion and intervention

Use metres and seconds, g=9.81, vertical unit vector z and field
h=(c,0,s), c=cos(−38°), s=sin(−38°), a fixed local scenario.
Write H(t,b,w) for cos²(π(t−b)/w) on |t−b|≤w/2, zero outside.
After an event at zero put

    W(t) = H(t,2,.8) − H(t,4,.8)
         + (40/51) [H(t,4.7,.6) − H(t,1.3,.6)].

Each pulse occupies [1,5]. Its integral and first moment vanish.
Set a_y=A W(t). For a turn u about h of magnitude near zero require
a_y=g c sin(u)/(s²+c² cos(u)). Choose the sense of the y axis so
that this component has positive sign. In a right-handed rotation
matrix about (c,0,s) the component is −a_y. Use the principal branch
through zero. Apply the rotation on the world side of the nominal
body-to-world frame. The alternative applies its inverse. Scale the
nominal vertical specific force to g/(s²+c² cos(u)). Show that this
generates identical observations, even continuously. Include a
general test of when gravity, a known vertical acceleration and the
magnetic vector can leave two possible attitudes.

For the exact example use constant depth, initial world velocity
(1.5,0,0) and nominal rotation about h by
3.3° × [H(t,2,2)−H(t,4,2)] from the identity. Use unit field, a rigid
point sensor and no current or attitude prior from the velocity vector.
Use an independent rotation matrix computation and analytic bounds.
Confirm that a rate gyro would see a difference.

## Fixed data and matched sets

Use only [S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs et al.,
DSWP v2, and [S19A](../../SOURCES.md#s19a-retagged-deployment) by
Assayag et al., DSWP aab40e2, with the exact 23 hashes and names in
[heard-call.sha256](../heard-call.sha256). Use the implementations of
the [lead](../heard-call-plan.md) and [two matched tests](../stillness-plan.md)
in [heard_call.py](../heard_call.py) and [stillness.py](../stillness.py)
at bcb66bea4. First require the original 302 and 297 sets and 44.7%
and 42.5% at one decimal or stop. Then repeat selection with
[tools/s06.py](../../tools/s06.md) at the same revision, repairs
faults, end, compass, posture, blame acc, using
[stays.csv](../nose-axis/stays.csv). Keep the original release caps.
Repeat blaming mag and also remove the three affected tags together
from the acc run.

* The tag clock is TsTo in seconds. At fs other than 10 Hz unwrap each
  finite angle series and linearly resample to 10 Hz as in the original.
  Use index int(10t). Cap 061b, 078a, 085a, 090b, 106a, 106b, 114b,
  119a, 119b at 30 s before respectively 26830, 35600, 34260, 32485,
  30655, 32175, 23390, 33470, 31620 s. Derive marked ends from the
  first min(nClicks,41)−1 intervals. Use all 22 listed tags and group
  by year and tag day. Pool sw15_090 and sw15_091 as one omission
  unit across midnight. Also report dropping groups linked by a
  common most frequent Focal 1.0 Name on tags, transitively, as in
  T-429. Dates and tags are reused and can share recordings.
* For the old lead exclude non-wearer calls with <3 clicks, any earlier
  call ending within 3 s or later, a wearer start through +8 s,
  incomplete movement from −13 to +8 s or a previous kept cue ≤13 s
  earlier. Match up to eight moments same tag, 13–600 s away by
  increasing integer offset, earlier first, one per cue per pass.
  Stay 13 s from all cues and claimed moments, avoid any coda
  intersecting [−3,+8], require coverage, depth within max(5 m,25%)
  and same direction (five-second depth speed above .3, below −.3
  m/s or neither). Keep leads with two or more matches.
* For prediction 1 keep Focal 0.0, ≥3 clicks, ≥13 s from those leads,
  no Focal 1.0 onset through +4 s and ≥4 s from the prior kept call
  within tag. At call and match require indices 60 through length−81
  and finite prior five-second and two-second rotations and each of
  the next four two-second rotations. Try 5–60 s integer offsets as
  above, no Focal 0.0 start within 2 s of the match, no Focal 1.0
  onset from it through +4 s, same depth and direction tolerances,
  prior rotation logs over five and two seconds each within .3.
  Keep up to eight at least 2 s apart, require three. For prediction
  3 additionally stay ≥4 s from prediction 1 calls. Use 5–300 s,
  .5 on both logs and require two. Controls may be shared.
* After matching on corrected records drop a whole set if on sw16_115b
  (unrepaired posture), or if any member's [−5,+5] s interval about
  its grid index includes a repaired posture jump or a recorder skip
  (6432 s on 091a, 16346 s on 078c). Keep 091a coda and movement times
  together. Do not use movement differences across jumps. Roles and
  received calls remain uncertain. No marked start does not mean silence.

## Shared trajectory and score

Compute the shortest rotation angle in degrees from the relative
body rotation, Euler convention Rz(head) Ry(−pitch) Rx(roll). At
each candidate or control, log(1 + angle/2) from +2 to +4 s minus
the mean of log(1 + angle) across the five preceding disjoint seconds.
Each call scores the fraction of its controls with smaller values,
half for ties (numerical tolerance 1e−10), then average over calls.

Superpose one pulse per **retained call** from predictions 1 and 3
together on its tag, centered by the same 10 Hz index. Require centres
at least 40 samples apart. Choose its sign for the larger +2 to +4
rotation of that call, positive on ties within 1e−10 degrees. For the
other trajectory reverse every chosen sign. Also show all positive
and all negative. This is an adversarial sensitivity check with full
knowledge of call times. Recompute **every** term, including history
and controls, on the same trajectory per tag. Never choose a different
sign for a shared sample. Do not rematch on a latent motion. Report
retention, date influence, effect of treating both sensor signs, and
score with pulses absent. Check rotations independently by quaternion
and matrix methods. Any disagreement above 1e−7 degrees or in ranks
stops interpretation. The next test needs independent rotation rates
or constraints on transverse acceleration at the actual tag.
