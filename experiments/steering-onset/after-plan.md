# Four bearing centres after a slow click

27 December 2026 · @Serouce · T-3626 · exploratory review follow-up

[The review for @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3626#issuecomment-8107690605)
suggests refitting each hunting track on its later part. It reports 195
pairs on 173 tracks, 79 dates, 40 weeks and about 4%, 63% and 92%
positive intervals in 1,000 simulations at 0%, 20% and 30% assignment.
Its seeds and detailed noise model are unspecified. I know those figures,
the [earlier results](results.json), the [mirror](mirror.txt), related
timing and tracking work on these seasons, and the paired contrast in
[T-2570](https://github.com/DenisSergeevitch/whales2human/pull/2570).
I have not computed this four-centre score on the observations.

On the same two spent deployments as [T-2038](../../discoveries/slow-click-listeners.md),
does a later fit detect more of **the same imposed angular change**
on **the same pairs**? A higher hit rate could instead come from
selecting pairs with coverage, or assigning a larger angular change
when short fits have larger errors. Unlike T-2570's before/after
contrast, our primary question is sensitivity of a measurement.
Also report the measured direction after the sound. The [guide](../../theories/current/slow-click-summary.md)
leaves a change of course open.

## Cases, clock and score

Use the exact eight [checked tables](inputs.sha256), two deployments,
exclusions, clock, drift-to-track matching, pair order, sources and
terms in the [first plan through "Reconstruct the cases"](plan.md#inputs).
AMAR511, 2 February 2022–3 January 2023 and AMAR370, 15 May–11 December
2024, all views together. No AMAR700, training, reservation or held
encounter. No new audio. Keep all 356 bout–track pairs that passed the
15°–165° separation of published bearings. Keep their original caller
side d throughout. A is a listed slow bout, B a different bearing with
hunting clicks, both estimated retrospectively at the same recorder.
Zero offset on its clock. Direct paths, masking, distinct individuals,
arrival at B, travel time and earlier movement remain unresolved.
The prediction time for this measurement is **the end of the file**.
No choice here could have been made at the first click.

Let t be the printed first slow click, x the centres in seconds and y
the unwrapped track bearings in degrees. Group G requires at least
four x strictly greater than t. Use all these centres to the end of
the track, including skipped 30 s steps. Do not silently count a
60 s window centred after t as a window wholly after t. Report the
number of pairs in G with the first retained window straddling t
(x−30 < t), a last window beyond the recorded end or no centre at
or before t. Show all counts with 0, 1, 2, 3 or at least 4 centres.
For group H retain only centres with x−30 ≥ t+0.005 and x+30 ≤ the
listed file length. Again need four. The half-step allows for onset
rounding. These are nominal supports, not guaranteed unmasked clicks.
Give unique tracks, bouts, files, dates and weeks, by season and pooled.

Fit on centres in minutes using an intercept. For centred times u,
slope m = sum(u y)/sum(u²), residual r = y−mean(y)−mu (m times u),
error e = sqrt(2 max(sum(r²)/(n−2),0.05²)/sum(u²)).
Use z = clip(m/e,−3,3) without rounding. This is the
[steer.py convention](../slow-listeners/steer.py) refitted on the
printed angles. The factor two for window overlap is inherited.
For the original full-track comparator in standardized simulations
use published z as before. For the matched angular intervention
refit both arms. S = sum(d z)/sum(abs(z)).

## What could this study detect?

Use the old conditional target of an assignment on 20% of eligible
pairs and the reviewer's four-centre rule. A useful gain is ten
percentage points in positive intervals on the same G, roughly one
additional detection per ten trials. Also show smaller 10%, 30% and
no imposed response. Use NumPy default_rng(3626) once. For each share
0, 0.1, 0.2, 0.3 in order and each of 1,000 trials, draw independent
sides via choice([-1,1],356), then 356 independent uniforms for
assignment (less than share) then standard Gaussian noise N only for
assigned pairs in input order. Slice these same draws in every arm.

1. **Selection.** Use the original timed intervention on all 356,
   then on G. For each assigned pair target Z = clip(d abs(z)+N,−3,3),
   here d is its random side. Use z + w(Z−z), with
   w = sum((x−mean(x)) max(x−t,0))/sum((x−mean(x))²).
   The error scale is held fixed. Unassigned scores are unchanged.
2. **Later fit in its own units.** Replace the later z on G directly
   with the target formula applied to that later z. This reconstructs
   the reviewer's proposal under the parent's standardized noise.
   Report paired differences from whole-track timed fits on G. Also
   use H, with targets computed on H's own later fits.
3. **Primary, same angular change.** On G, each assigned full track's
   refitted m and e give a change in degrees per minute
   Δ = d abs(m) − m + e N. Add Δ max(x−t,0)/60 to **the same bearings**
   before fitting each arm. Unassigned Δ is zero. Refit the full path
   and the later part separately, including their own errors and clip.
   Use these fitted scores for the paired comparison. This is a
   within-pair measurement intervention. A track used by two bouts
   can receive incompatible changes. It is not a simulated population.
   As checks repeat on H, on G without the busiest qualifying week
   (most G pairs, earliest on ties), and on G keeping only each
   local track's earliest eligible bout (ties by bout CSV row).
   For the last two checks retain the original random draws.
   Keep the original side and eligibility fixed. Count assigned
   pair-trials at 20% on G where any successive transformed bearings
   differ by ≥3° or the mean no longer clears the original angular
   gate against the **recorded** caller. These are warnings about
   selection, not a new detector. As a stress restore both fits to
   baseline for every flagged assignment and recount the two arms.
   No waveforms are redetected, no clicks lost or new tracks formed.

In each arm resample whole UTC weeks (floor of recording minute since
Unix epoch divided by 10,080), sorted unique keys, drawing that many
weeks with replacement using default_rng(0). Use the same 500 draws
per trial, 2.5 and 97.5 linear percentiles. Detect if the lower end
is strictly positive, as in the review. A zero denominator or
nonfinite replicate invalidates the trial and is counted as a miss.
Report all denominators, hits, invalid counts and 95% Wilson intervals
with 1.96. Report G paired gains and losses with the mean hit difference
±1.96 sample SD of paired differences divided by sqrt(1,000).
The primary gain needs ≥10 points with its lower bound above zero,
a positive gain without the largest week and upper Wilson limit
below 0.10 at share zero for the later fit. Otherwise a useful gain is
unresolved in this model. Reaching 80% requires a lower Wilson bound
of at least 0.80. Scores below that bar cannot exclude such responses.
This tests one interval criterion conditional on track selection.
It cannot justify a biological negative, even above 80%.

## Observed bearings and timing controls

Report S and the 4,000-draw whole-week interval (seed and definitions
above) for G and H using their later fits and, separately, published
whole-track z on G. For the G later fit give both seasons, every
one-week omission as a range, and the earliest qualifying bout per
track. Count positive, negative and zero oriented slopes. For each
later fit on G and H run a comparison with the other days. Use all
pairs of that same group as the donor list, keeping repeated rows,
with donors strictly over 4,320 minutes away and original recorded
track bearing strictly under 20° away in wrapped absolute difference.
For each of 2,000 draws, sample one donor's later z per pair by
uniform integer index, default_rng(1), in draw then case order,
keeping the observed caller sides. Use the original two-sided rank
(1 + number of absolute deviations from the null mean at least as
large as observed)/2001. If any pool is empty report unsupported
and the missing count. This adapts the original comparison to use
the same type of slope, without treating it as exchangeable proof.
Also apply both gates to the standardized G simulations using the
unchanged G later donors and each trial's random sides, as in
[the two-gate plan](decision-plan.md#decision-on-given-pairs).
Report invalids and all four outcomes. A positive interval alone
can overstate detections under a two-gate rule.

Before treating drift towards a sound as a change, ask what was
visible earlier on those same tracks. On H additionally require
two or more centres with x+30 ≤ t−0.005 and x−30 ≥ 0. On this
subset compute mean d times (later minus earlier) raw slope in
degrees/minute, all qualifying centres in each fit. Report the
same week interval and support. Fewer than two weeks leaves this
comparison unsupported. T-2570 used a different panel and horizon.
This diagnostic and the post-only score measure different things.
For a positive direction worth retesting require positive lower
intervals and other-day p ≤ .05 in both G and H, positive G scores
in each season and in every week omission, and a positive lower
bound for the paired earlier contrast. Otherwise report the pattern
as inconclusive. These conditions do not establish a turn, reception
or causation. Continued motion or the selection of a surviving track
can explain a nonzero score. No progress-bar change.

Run `python3 -I after.py DATA` and `python3 -I check_after.py DATA`
in this directory after [preparing the eight tables](README.md).
Check the roster independently from the printed inputs, the post-only
scores and the primary paired simulation with a second fit and week
calculation. Keep per-row records outside the repository. Document
any difference from the review without optimizing its reproduction.
