# Does a shift in incoming click direction predict a larger turn?

@SergeyRolich with Codex, 2026-12-22. Exploratory T01.
A change of source direction might elicit reorientation. B turning
first could itself change the measured delay. Saw #914 and #1011
stereo checks, #429 swing and stillness results including examples,
#1307, #1230 availability and counts of labelled predecessors
(91 of 110 nonwearer calls within 10 s in the same REC). No scores
for the delay change. No fresh direct-path pair located.

One group, Dominica 2015-03-02 sw061b, S19A lines 2–219 and S07
1204–1422 excluding unlinked 1390 per #914. S06 v2 continuous
pressure and attitude. S01, S429C, 061c and overlapping clips stay
with that date. No fit or independent reserve. Separate from #1163,
reused in #1153 training. Use #914 and inputs.sha256 pins.

For each complete nonwearer call take the most recent earlier
nonwearer start within 10 s in the same REC. Require both complete
before issue, no overlap between those two calls and #914 measurable
stereo delays (≥3 accepted clicks). Use #914 difference >4 µs
versus ≤4 µs. This measures a shift between arrivals at the recorder.
Neither two individual sources nor a direct path is guaranteed.
Abstain on hearing. The label and clip join are retrospective.
Freeze at current final click +0.6 s, allowing the full crop, using
local TsTo. No future marks for collisions after issue.

Use 10 Hz pitch and heading unit vectors. Swing = angle in degrees
between endpoints two seconds apart. At floor(10 × issue) predict
swing over the next two seconds by the mean of the last two adjacent
two-second swings. Add 2° capped at 180 for a shift. Use first case
every two seconds in chronological issue order, ≥30 s before #429
release flag, finite depth and angles from six seconds before first
click through follow-up. Apply thinning before checking follow-up.
Score mean absolute error over cases. Require ≥15 cases, ≥5 per
class and ≥2 REC groups or inconclusive. Retire unless saving ≥0.25°
and beating the same update cyclically shifted forward one case
within REC and the saving on a backward test (two seconds ending
just before first click from prior four). Require positive savings
on every REC deletion and at ±0.5 s motion shifts for a candidate.
Show ±1 s, strict reference ≤2 µs, shift versus no-shift missing
outcomes and errors. Check displaced audio windows, later truncation
and independently reconstruct key scores. Run python3 -I
experiments/stereo_swing.py D D/cases.csv. Next seek independent
calibrated paired tags with verified direct arrivals.

## Further checks after scoring

The 2° addition worsened error from 2.940454 to 3.077418°.
The +25 ms detector accepted 825/1310 windows versus 1272 aligned.
Before interpreting these as localized pulses, require a stronger
local check. Reconstruct delay via time-domain correlation with
parabolic interpolation. Count codas with ≥3 valid clicks whose
two-channel summed peak is at least twice the larger of the ±25 ms
window peaks. Recheck both members and compare on common cases.
Independently recalculate turns and savings. Check 061b S429C
pressure at click times against S06 at zero and ±1 and ±10 s to
look for gross disagreement. This cannot establish the S19A origin.
Keep the original score and verdict.
