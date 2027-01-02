# Can rounding at two peak filters change the one-minute result?

27 December 2026 · @Serouce · measurement audit on reused recordings

The closest check, [#3831](https://github.com/DenisSergeevitch/whales2human/pull/3831),
moved the search grid on exactly these [T-2038](../slow-listeners/plan.md)
recordings. Here the grid stays fixed. A single filling of the rounded
values that loses the four-point decision would show that the released
scalar precision alone leaves that decision open. Conversely a bound
inside four points for **every** filling would rule that explanation
out, conditional on the other measurements.

I expect the [one-minute decision](../../theories/current/slow-click-summary.md)
to survive. I expect at least one start and direction to switch between
a strict fall and a strict rise with the same centre. An alternative
is that only changing the selected directions can reverse a sign.
Report these predictions separately.

## Known observations and scope

Use all 2022 AMAR511 and 2024 AMAR370 recordings in the six
[slow-listener tables](../slow-listeners/) and the corresponding
[two peak tables](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes).
[Checksums](inputs.sha256) include detector code and calibration
at revision `cbd66dd8fa541460ba8a0a3f6e274159a39ab97f`. Normalize
CRLF to LF in text. No new recordings. No training or holdout.
Eligible file dates in UTC span 2 May to 16 December 2022 (111 dates)
and 16 May to 11 December 2024 (71 dates). Use each file as observed,
including partial dates. Treat both products and all earlier audits of
these files as overlapping. Exclude the original 2023 development set.

Already seen are the [printed result](../slow-listeners/test.txt)
(1,047 cases at 512 starts, −1.0 percentage point), [T-3151](../slow-silence-selection/marks.md),
the calibrated zero-grid check in #3831 (1,038 cases, −1.084 points)
and six outcome-selected recordings. In one October 2022 example
rounding three correlations removed peaks and changed the grid sweep.
A preflight counted 5,524 possible admission switches in 470 files,
at most 49 in one file. No new search outcomes were computed.

This is a retrospective measurement at file end. A is a printed
slow bout. B is an acoustic direction of usual clicks. Zero extra
clock offset at the recorder. No identified receiver or arrival at
an animal. Echoes, source changes, motion and [masking](../../tools/known-faults.csv)
are retained. A guarantee here cannot cover those, missing detections,
unrounded geometry, refitting a caller or physically coupled errors.

## Lock the observations

Use [slow.py](../slow-listeners/slow.py). Sort printed begins in
each recording. Include every begin t at least 60 s from both ends
and strictly more than 90 s after the previous begin, even if that
previous begin was ineligible. The first has no previous constraint.
Keep files without printed listeners. Each selected direction counts
once per eligible start. Set i = round(t/5), ties to even. Five-second
bin j covers [5j,5j+5) at recorder seconds. At least two peaks means
active. Count active bins in i−12 through i−1 before and i through
i+11 after. For the published comparison read base-36 counts for
each row marked listener. For any new roster compute counts from
peak times. Sum after minus before into D over N start–direction
pairs. Score 100 D/(12 N) percentage points, undefined if N = 0.

Join by year and UTC stamp. Use [tables.py](../whale-minutes/tables.py)
and [lander.py](../adeon/lander.py). Keep seconds and the three
stored vector components. Convert the row vector v = (x,y,up)
as in the [calibration check](https://github.com/Serouce/whales2human/blob/3cf6923c9e8d959ad4b15b9384b101d49540a01a/experiments/listener-grid/calibration.py).
Vertices in order are (1,1,1), (1,−1,−1), (−1,1,−1), (−1,−1,1)
times 0.589/(2√2). For corner 3 subtract vertex 3 from vertices
2,4,1 respectively (one-based), dividing each row by the matching
x, y, up arm length in metres from [recorders.csv](../whale-minutes/recorders.csv).
Call the result R. Neither recorder moved or swapped. Compute
w = v solve(Rᵀ,Tᵀ) in double precision, with T and vertical u
from [array.json](../slow-listeners/array.json). Keep |‖w‖−1| < 0.12.
For unit h along w, azimuth is atan2(h·b,h·a) in degrees, with
a the unit vector along u × (1,0,0) if |u₁| < 0.9, else along
u × (0,1,0), and b = u × a. Keep circular distances strictly
above 15° from **every** printed bout bearing, including ineligible
ones. Round azimuth to a millionth of a degree, ties to even,
only after this screen. Check whether this changes grid memberships.
No other filters or use of track labels.

## Which peaks could pass?

The original listener detector compares two unrounded binary32
values against binary32 cuts, loud > 11.8 and alike > 0.4.
The release includes rejected peaks too. It rounds in
NumPy on binary32 arrays to one and two decimals respectively.
Locate the first and last binary32 inputs rounding to each printed
cut by monotone search over nonnegative float bit patterns. Check
their immediate neighbours and both sides of each strict cut.
A lower printed value on either field excludes the peak. Two higher
values force it in. Otherwise admit or reject the peak. Count it
once if both fields tie. Verify attainable values by rounding back.

Allow every subset of those optional peaks, independently by peak
but using the **same** choice across every direction and start in
the file. This is a set of possible inputs to the two comparisons.
It says nothing about how likely each choice is or whether a wave
could produce arbitrary combinations of all five fields.

For every choice count all peaks strictly within 6° circularly of
each integer centre from −180° to 179°. While any count is at
least 30, take the largest, earlier centre on ties. Accept it if
at least 20 successive gaps in its time-sorted peaks lie strictly
between 0.25 and 1.6 s. Regardless of acceptance suppress every
centre strictly within 13° of it. Keep the peaks. Always rerun
this whole-file rule before scoring.

## What could this study detect?

Use the [original](../slow-listeners/plan.md) small-change rule.
Require ≥300 pairs, ≥12 contributing weeks and the point and whole
interval strictly inside ±4 points. A week is floor(UTC file start
in days since 1970 / 7). Sort weeks having pairs. For k such weeks
draw NumPy default_rng(0).integers(0,k,(4000,k)), retaining each
selected week in full with multiplicity. Use linear percentiles
2.5 and 97.5 of the ratios. Recompute for each possible supported
set if needed. Report both seasons, pooled and pooled without the
week with most printed pairs (earliest tie). Pooled is primary.

Compare the printed answer, no optional peaks, all optional peaks
and sharp extrema across all fillings. Retain the feasible (N,D)
pairs per file. For each draw and the full sample minimize or
maximize the weighted sum of D−rN at trial ratio r, choosing by
file and enforcing any week support constraints. Update r to the
chosen ratio to equality using integer cross products. Report
the lower percentile of draw minima and upper percentile of draw
maxima. This outer bound can use different fillings for different
draws. If it passes along with support and point bounds, all fixed
fillings pass. A failure needs a single fixed filling, checked on
its own draws. Try the point extrema and the two uniform choices.
If the bound crosses and no fixed failure is demonstrated, report
unresolved. Compare this decision only. Do not infer absence of
response or biological replication.

## Minimum changes and checks

Starting from no optional peaks, charge one per admitted optional
peak. Find the minimum cost of a strictly positive pooled D by
maximizing D across files for each total cost, or show it impossible.
For each published direction and start, match a new centre within
6° inclusive. Abstain on absence or ties. Count opposite strict
signs from the baseline, the minimum costs and how often the same
centre can reverse. Also check for two opposite signs anywhere
at one identical centre within the matching radius. Separately
test the sum across fresh directions at each file–start using all
of them, including new ones. Neither zero nor missing counts as
an opposite sign. Count reversals missed by comparing only the
two uniform choices. Show a cheapest example, breaking ties by
UTC stamp, split, then increasing centre and increasing integer
mask (earliest optional peak is bit zero).

Collapse a set of choices only when the detector and all measured
bins are certified constant on it. Verify coverage and minimum
costs by an independent implementation, exhaustive small cases,
boundary and suppression tests, and direct replay of fixed witnesses.
If any part is unsolved, label its bounds and abstain from an exact
claim. As a mechanism check only, recover raw scalar decisions
for the same six previously examined files as #3831, stamps
20220825T220110Z, 20220927T160110Z, 20221011T200110Z,
20221017T062110Z, 20240812T012124Z and 20240812T110124Z.
Use [original checksums](../slow-listeners/sha256.csv), four channels
at 16 kHz, lander.usable(lander.detect(wave)[0]) cast to binary32.
Check released rows and compare the actual scalar choices with the
bound using the fixed vectors. Never generalize their frequency.

University of New Hampshire and JASCO Applied Sciences (2025),
[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). Terms unclear,
attribution requested, no warranty. No sound redistribution.
@yesetsissenov located the archive, @abarsegov developed the detector
and original tables, @lemonleks released the individual peaks,
@ivan-magda checked selection and @sergey-nechaev contributed
[the earlier projection](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275).
Codex prepared this plan and will implement and check the replay.
