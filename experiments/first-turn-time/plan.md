# Can a listener turn after the coda and be counted before it?

28 December 2026 UTC · @rocketmandrey with Codex · local audit.
[T-2642](../../theories/current/largest-hidden-effect.md) by
@NikitaZhidkov says the interval on 57 first calls speaks against
a doubling of turns just after a coda. Those exploratory counts
(16 after, 25 before, interval 0.27 to 1.55) and the related effort
and departure results are known. No new recordings. LOG, open PRs
on T-2642 and largest-hidden-effect checked. [#3087](../departure-own-history/)
and [#3703](../surface-order/) concern departure. Here the issue is
*where a turn is put on the clock*. A listener moving only after the
cue could affect the comparison before it. We will check whether
this actually happens to the measurement windows and whether it can
hide a doubling of prompt physical turn onsets in a known example.
No claim that such turns occur, and no new test of whale responses.

## Recover the one published comparison

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag,
Gero, Paradise and Diamant, Dominica Sperm Whale Project, and
[S06 v2](../../SOURCES.md#s06-depth-and-posture) by Jacobs et al.
Check retag.csv and the 22 MAT files against [the manifest](../inputs.sha256)
using [the tag list](../departure-own-history/audit.py) at 18d1cf73b2.
Never use 133b. All dates reused. Set S06_REPAIR=faults,end,compass
and S06_COMPASS=acc. Keep uncertain orientation, skips, shared
encounters and the exact parent on-tag cuts for reproduction only.
No cross-tag clock or identification of particular listeners by sound.

Follow [limit.py](../largest-hidden-effect/limit.py) and
[around in after.py](../largest-hidden-effect/after.py) at that commit.
On a tag take all listed calls with Focal filled, using TsTo in
seconds and Duration (blank duration becomes zero). Earliest first,
break ties by earlier end then other before own. A non-wearer call
(Focal 0) qualifies if first on the tag or starting at least 120 s
after every earlier call ends, any speaker. Put L=floor(start),
H=floor(end)+1. Require L−30 ≥ tag start+10 and H+30 < record length
in whole seconds. Use starts 9925, 3050, 697, 642, 5373 s for 106a,
114a, 119a, 078b, 091b respectively, zero elsewhere, as in the code.
An interval without marks is not verified silence.

At second s use the angle between normalized mean body axes in
seconds s and s+10. Pitch and heading in radians, missing zero,
axis (cos pitch cos head, cos pitch sin head, sin pitch). Whole
seconds from floor(sample index/fs). A high angle exceeds the linear
95th percentile in the tag's current depth band (edges 2,10,100,400 m,
ties deeper), from tag start+10 to n−41 inclusive. Require more than
200 such seconds in that band. Count only the first high second after
10 consecutive seconds below or equal to their thresholds, as in
[the method](../largest-hidden-effect/plan.md). Count events in
[L−30,L) and [H,H+30) per call. Stop if original counts, 11 dates,
57 calls or rounded interval fail. Recheck with a separate calculation
of turn events and the printed parent routine.

Report how many before events have s+10 ≥ L and how many ≥ H,
and the date breakdown. As one sensitivity, compare only angles
whose two complete seconds fit within the original 30 s before
or after. This means [L−30,L−10) and [H,H+20), 20 possible starts
each. Keep original events. This does not remove dependence of
the ten-second eligibility check or tag-wide cutoff on other times.
Report the same ratio and interval on these shorter windows and
the range of point estimates leaving one date out. No alternative
windows. If upper end ≥2, the original exclusion is sensitive to
keeping the measured changes fully inside the two windows. Otherwise
it survives that restriction only.

Use log((after+.5)/(before+.5)). Jackknife deleting whole dates,
including zero-event dates, multiply the sum of squared deviations
of leave-one-out logs about their mean by (D−1)/D. Take the square
root and use a two-sided 95% Student interval on the log scale with
D−1 degrees of freedom, exponentiate.

## Calibration before interpreting an interval as physical movement

[The original simulation](../largest-hidden-effect/after.py) adds
events directly to counts after a shifted cue. Instead run the
original detector on body directions. For each of these 57 cue
durations and date assignments construct independent artificial
traces, certainty about the caller, kept clock, no missing samples,
constant depth 5 m, zero pitch, one normalized axis per second.
Set n=1000, tag start=0, L=500, H=L+observed (H−L). Use yaw 0
through s=99, increasing 1.5 degrees per second in seconds 100
through 199 then constant. This distant background sets the
top-five-percent cutoff near 15 degrees over ten seconds. Add
one turn of 30 degrees in three equal increments in seconds u,
u+1 and u+2, holding the new yaw thereafter. No other movement
near the cue. Require the unmodified detector to count no act
there without the addition and one start in [L−45,H+30) with
it. Verify no assigned-before event actually requires any prior
change in yaw in the prompt example.

10,000 panels, default_rng(264201), 57 columns sorted by date,
tag, start. Draw U then V as independent (10000,57) uniform arrays,
shared between scenarios. U<.25 places a physical turn before,
.25≤U<.75 after, otherwise none. Thus a true doubling in expectation,
at most one local turn per trial. Before onset u=L−30+floor(28V).
Compare two after schedules, prompt u=H+2 and diffuse u=H+floor(28V).
Both keep the full three seconds of movement on their own side.
Compute the parent interval on detector marks and on physical
onsets themselves as a positive control. Report how often the upper
end lies below two, how often the interval contains two, and how
often the lower end exceeds one. Require ≥80% coverage of two on
physical onsets and ≥80% probability of a lower end above one at
a true doubling for a powered test of an increase. If underpowered
do not infer any field effect. The timing counterexample is
deterministic and does not require power. If over 10% of prompt
panels falsely exclude two from above while at most 10% do so by
onsets, the published timing check cannot support that exclusion
for prompt physical turns generally. Otherwise leave it open.
No transfer to real movements or to the other three acts.

## Effort extension before the recount

28 December 2026 UTC, after the turn check at `ba884a4e6`. The auditor
pointed out the forward window in the other row of the same table.
The published 14 after and 16 before, ratio 0.88 [0.55, 1.39], are
known. No effort recount in that check. LOG and open PRs searched
again for T-2642 and “swims harder”. The departure question in
[#4266](https://github.com/DenisSergeevitch/whales2human/pull/4266)
is separate. This is a local timing audit of the same exploratory
57 other-coda opportunities only. Retain all cue, tag, uncertainty,
date, threshold and interval rules above. No inference about physical
onsets from a detector mark. No change to the planned comparisons.

Follow [limit.py](../largest-hidden-effect/limit.py#L31-L50).
Use Aw if present, else A. Replace NaNs by zero and use NumPy's
nan_to_num defaults for infinities. Divide all axes by 9.81 if
the median Euclidean norm exceeds 5. At sample j subtract the mean
of each axis over j−h through j+h inclusive, clipped to available
samples, h = floor(floor(10 fs)/2). Sum the three absolute residuals
and average within each complete second, binned by floor(j/fs).
The score for start s is the mean of the ten second-level efforts
from s through s+9 inclusive. Use current mean depth at s, the same
per-band 95th percentile and the same ten clear preceding seconds
as for turns. Verify all marked seconds against the parent program
and require the published effort result before proceeding.

For earlier marks count those reaching L or H, separately for the
ten effort seconds and for all accelerometer samples used directly
or in their centred means. Also count later marks reaching back
before H. Compare these fixed marks in the original 30 s windows
and two nested checks, each using the same constraint on both sides.

- Keep all ten effort seconds inside the window, 21 possible starts.
- Also keep their accelerometer support inside. For any half-open
  window [U,V), the samples from ceil(s fs)−h through
  ceil((s+10) fs)−1+h after clipping must be in
  [ceil(U fs),ceil(V fs)). At 10 Hz that leaves 11 possible starts.

Print date totals, intervals including zero-event dates, and
leave-one-date-out ranges as before. If an upper endpoint reaches
two, the exclusion does not survive that restriction, otherwise it
holds only for those marks. This second rule concerns the score,
not the preceding eligibility history or tag-wide calibration.
Independently check timing by direct sample times at the ends of
each window and count with the published detector.

As a deterministic timing check use n=1000, fs=10, constant depth
5 m, direction fixed, start=0, L=500 and all observed H−L.
At rest use acceleration (0,0,1) in g. During seconds 100…199
alternate +.01 and −.01 on the first axis at successive samples
to give the detector a nonzero background threshold. Add a burst
alternating +.10 and −.10 at successive samples for three seconds
from H+2. Count the first local mark in [L−30,H+30), if any,
both with and without the burst. A mark before L with none there
in the absence of the burst supplies a counterexample for effort.
No new power or species claim from this constructed signal.

## All codas, post hoc check requested in review

28 December 2026. The first-coda results and an auditor's all-coda
estimates (4.14 for turns and 2.72 for effort) are known. Check the
separate [all-coda table](../largest-hidden-effect/after_review.py)
before revising its interpretation. This is a reproduction on the
same tags, with no new field prediction.

Reuse the pinned input checks, event rules and strata above. Use
every listed non-wearer coda whose end is in the parent's valid range.
In the published comparison each integer second s is classified by
coda **ends**. For end e, after means floor(e)+1 through floor(e)+30
and before means ceil(e)−30 through ceil(e)−1, inclusive. Exclude
seconds on both sides from either exclusive set. The comparison is
neither, also excluding the 30 seconds after an unlisted signal as
in after_review. Keep this reference, the only-after set, eligibility,
labels, denominators by stratum and date interval method unchanged,
except for recomputing exposure and dropping strata with no time in
one arm when restricting only-before.

For the main check allow only-before if the score ends by the onset of
the first non-wearer coda whose end is later than s. Check all overlapping
codas too. At 10 Hz require s+11 <= onset for the complete direction bin
at s+10, s+15 <= onset for the ten effort bins and centred means. Do not
restrict the beginning of the score to 30 seconds before onset in this
all-coda check. Also report the ten effort bins alone (s+10), and, for
turns, the less strict convention of comparing the **start** of the
terminal bin to onset (s+10 < onset). As a boundary check re-anchor the
30 s look-ahead to onset instead of end, still excluding the published
after seconds and retaining the published reference. Keep the two
first-coda effort restrictions separate throughout.

Compare an independent construction of the exposure cells to
after_review.cells and report the parent's ratio and date limits. Show
dates and leave-one-date estimates. If the full-support only-before
lower limit exceeds one for an act, an excess before calls persists.
If the point estimate also exceeds only-after, describe that ordering
without claiming a significant difference between the two estimates.
No independent identification of the sender or of movement onset.

Before the all-coda count, the sampling-rate assertion stopped the
first run. Of 22 tags, sw16_134a samples at 12.5 Hz and the rest at
10 Hz. Keep the same whole-second rule for all. At 12.5 Hz the centred
mean reaches 62 samples ahead, less than 5 s. The last effort sample
is strictly before s+10, so the s+15 bound still covers the input.
The earlier first-coda calculation already used measured rates.

### Boundary audit after the count

The original rows repeated (3.59 for effort in the parent output).
The strict cut gave 4.17 and 2.14, different from the reported
4.14 and 2.72. Keep these results. To locate the difference, distinguish
the published 30 s before an end from 30 s before a start, scoring
against any qualifying coda from scoring against the nearest, and the
two 10 s conventions from the complete sensor inputs. Reproduce
the original reference throughout. As a diagnostic also anchor
the guard at an end. Do not select a new main result by agreement.

**28 December 2026, post hoc check planned before the exclusions.** Repeat the two known `whole` turn rows (3.90 complete score before, 1.91 only after) with the same thresholds, preceding quiet rule, matching and date intervals, dropping sw16_115b and every start s with s < j < s+11 for any [s06.jumps(tag)](../../tools/s06.py#L85) boundary j from events and both sets of risk seconds. Separately also drop [s,s+11) overlapping [16754,19904) on sw14_106b or [3329,7168) on sw16_115a if present. Retain evidence for an increase only where the lower limit exceeds one.
