# Does a pause in turning track the last click?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Why change the endpoint?

[T-429](../../theories/current/stillness.md) found slower turning 2 to
4 seconds **from the first click** than at nearby control moments.
A similar dip preceded the coda. [#551](https://github.com/DenisSergeevitch/whales2human/pull/551)
compared another voice's start with the wearer's own ending.
[#809](https://github.com/DenisSergeevitch/whales2human/pull/809)
moved the last click in a wearer study. [#1375](https://github.com/DenisSergeevitch/whales2human/pull/1375)
compared movement before an exchange. [#2818](../../theories/current/which-no.md)
warns that weak tests of movement often miss planted responses.

We predict a larger dip **2 to 4 s after the actual last click**
than after a borrowed ending with the same tag and click count.
Keep every start fixed. A common movement profile already locked to
the first click, different sizes of a first-click response, the
listener's own preceding motion and a forecast ending from initial
tempo must compete. A positive score says where a change fits in time.
A listener anticipating the ending perfectly could look identical.

The source is a coda credited to a non-wearer, the potential listener
is the whale carrying that same receiver. Identity, hearing and
causation remain open. This **retrospective** analysis sees the full
call, future wearer labels and the full pool of comparison durations.
No live or independent forecast, new encounter or progress claim.

This follows the [movement guide](../../theories/current/listener-summary.md).
[#3370](https://github.com/DenisSergeevitch/whales2human/pull/3370)
compares a preceding return rate with a call at the projected
onset in #642. Our target is the temporal location of a dip
within fixed starts as the duration changes. All S19A dates
and same-day S01 copies are spent. The #429 comparisons and
known clock issues were visible before the new timing test.
No independent split or test of a particular animal's knowledge.

## Recover the population first

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93 and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture), Dominica Sperm
Whale Project. Check [all 23 hashes](../heard-call.sha256).
Use the published [selection](../stillness.py) at
a2aac97bdf342700b94b5f4587fc325d2dbad2a6 and its
[second implementation](../stillness_check.py) exactly on the
**original uncorrected records only for membership**. Keep the union
of predictions 1 and 3, excluding prediction 2. See the
[original plan](../stillness-plan.md) and [lead](../heard-call-plan.md).


On each tag, start with Focal=0 codas of at least three clicks.
For the archived lead, require 3 s clear before onset, no wearer
start from 0 to +8 s, cover −13 to +8 s, and retain starts in time
order over 13 s apart. Allocate up to eight comparisons in rounds.
Try both directions 13 to 600 s away by whole seconds, earlier
first, no coda intersecting −3 to +8 s, 13 s apart from all
selected times, same direction and similar depth as below.
At least two comparisons make a lead start. For fresh and rest
keep ≥13 s away from these leads and ≥4 s from preceding kept
starts on the same tag. Rest also stays ≥4 s from all fresh starts.
No wearer start in [0,4] s. Use the archived finite prior rates and
coverage through +8 s, at least six seconds from record start.
Comparison moments are at ±5 to ±60 s (rest ±300 s), whole
seconds nearest first, earlier first. No other-voice start within
2 s, no wearer start from 0 to 4 s, spacing ≥2 s within this set.
Use up to eight, at least three (rest two). Require depth within
max(5 m, 25% of cue depth), same sign of prior 5 s vertical rate
with ±.3 m/s treated as level, both prior rotation logs within
.3 (.5 for rest). On uncorrected 10 Hz orientations these are
mean log(1 + net degrees in 1 s) over five prior seconds and
log(1 + net degrees over 2 s divided by two), as in T-429.

Before this plan both original readers agreed on **every target
and control list**, 302 + 297 codas, 1,653 + 1,357 comparisons.
Stop on mismatch. Sorting by (fresh or rest, S19A integer line)
with header line one and writing group, space, line, LF gives
SHA-256 e959f52b593563e549fa7ab1237ea26aa5fe482d067be80f3a985e7a8231366c.
No new score examined. We inspected the timing support. There are
422 five-click codas, three rows with a nonpositive gap and 239
calls on sw061b. At least 10 s apart with same count and tag gave
14,594 candidate pairs before cleaning. Same bout too left 934
and their median duration contrast was only .067 s. Therefore
cross-bout comparisons are primary, with a separate within-bout check.


## New screen and clocks

Require 3–41 clicks, positive finite printed gaps through click n,
duration d their decimal sum, d ≤3 s. Do not replace gaps with
the Duration field. Require [s−10,s+10] seconds from s=TsTo
inside the estimated on-whale interval, start inclusive and end
exclusive. Use the [T-1632 table](../behaviour-labels/deployments.csv)
SHA-256 a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee,
also taking the earlier of its end, any END in
[tools/s06.py](../../tools/s06.py) at a2aac97b, and file length/fs.
Exclude contact with any of its closed FAULTS intervals padded
one second either way, or the jumps at 6432 s on 091a and 16346 s
on 078c. Require finite, nonzero tag-frame A and M vectors throughout
the required movement samples. Tabulate successive exclusions.

Use local s with no TagOnTime translation. [#488](../../theories/current/coda-clock.md)
and [#429](../../theories/failed/next-click.md) describe why neither
11.23 s nor a between-tag drift correction is applied to a join
between the coda and sensor on that same tag. Sample zero begins
at zero. For A and M interpolate components linearly to 10 Hz on
134a (12.5 Hz), no angular interpolation. Use index floor(10s) as
zero. The main join shift is 0. Repeat at each tenth of a second
from −1 to +1 inclusive. This is a stability range, not a measured
calibration. Give the range when each tag can choose its own one
shift over the whole deployment, summing tag extrema. Do not
optimize the primary join.

Pair every two retained codas on the same tag with the same n and
starts ≥10 s apart. Count all pairs, targets with a partner, tags,
dates and linked dates. Same encounters on different tags remain
on one date. No independence attributed to pairs.


## A duration swap with explicit rivals

At k = 1.5,1.6,…,7.5 s let Y+ be log(1 + angle in degrees)
between the raw tag magnetic vectors M half a second either side
of +k. Y− uses −k. Shift both centers equally for clock checks.
Use natural logs and atan2 of cross-product norm and dot product.
An unknown fixed orthogonal change of tag axes, including a sign
flip, preserves this angle. A changing tag attachment can still
matter. Rotation about the field is invisible. This proxy differs
from T-429's compass-based full body rotation. Use A in place of M
as a diagnostic, since linear acceleration also changes A.

Let h(d) at k be the length in seconds of the overlap of
[k−.5,k+.5] with [d+2,d+4]. Denote a tempo forecast of the end
by p = min(3,(n−1) ICI1). Give this rival even the final count.
For each pair i,j take u=h(d_i)−h(d_j). Subtract its ordinary
least-squares projection on the columns 1, k, h(0), h(p_i),
h(p_j) to obtain w. Use SVD, retaining singular values greater
than 1e−10 times the largest. Set w to zero for norm below 1e−9.

The post score for a pair is the inner product of w with
Y+_j − Y+_i. The pre score uses Y−. The **primary** score subtracts
pre from post. The wearer's own mirrored movement is thus the
baseline. A fixed level and linear trend per event, any identical
onset-locked shape across that pair, and any amplitudes of the
specified onset and tempo responses cancel. This does not cancel
arbitrary duration-dependent shapes. For a planted log dip b h(d)
subtracted from each post profile the primary numerator increases
by b times the squared norm of w.

Average scores over pairs within each date, then sum across dates.
Divide by the corresponding sum of date means of squared norms of
w. Report the coefficient in log units and the retained fraction
of template energy against u before projection. The nominal number
of pairs can overstate information. Report each date's contribution.


## Inference and falsification

Keep the seven original linked-date groups from stillness.linked,
using all 22 tags even if unscored. Join dates transitively by their
modal Focal=1 wearer names. Exclude groups without template energy.
Require at least five contributing groups, ≥100 distinct targets
with a partner and nonzero information after every date deletion.
Otherwise stop at description. Use all sign flips of whole linked
groups' contributions to the primary numerator. The one-sided tail
counts flipped totals at least the observed minus 1e−10, including
the original. This is a symmetry reference, not randomized treatment.

A timing lead here requires positive primary coefficient, one-sided
tail ≤.05, positive post coefficient, positive primary after dropping
each date, and the same positive sign on the within-(REC,Bout)
restriction. Require nonzero information in the restricted test.
Report without other tests of significance the raw contrast using u,
the contrast projecting only on 1, k and h(0), a stronger pace control
also projecting on both h(min(3,(n−1) mean of the first n−2 gaps)),
the A check, separate fresh and rest pairs, and a subset dropping a
target whenever any Focal=1 coda starts from −8 to +8 s inclusive.
Keep the latter screen separate as it uses a future answer to select.

**Could an onset-only response deceive us?** Allow each tag an
unknown common onset dip, starting 1.5–2.5 s and ending 3.5–4.5 s
from the first click. Its shape at k is the same one-second overlap
as for h. Permit amplitude from zero through log(2) independently
per event, including dependence on duration. For the primary
coefficient on an otherwise zero trace, calculate the largest positive
contribution by using log(2) where the event's signed contribution
is positive and zero elsewhere. Use one shape per tag. Maximize over
the start and end rectangle at .1 s knots, including endpoints.
This covers the continuum because on each cell contributions are
affine and positive-part sums convex. Report how large such a false
endpoint signal can be, and the amplitude cap needed to mimic any
positive observed coefficient. This bounds one class of systematic
bias, without bounding noise.


## Sensitivity to real and false endings

First test noiseless mathematical traces. Require recovery of unit
log amplitude to 1e−7 and errors below 1e−7 on arbitrary common
onset profiles, different constant and linear trends and
duration-dependent amplitudes of h(0) and both pace templates.
An onset program setting its latency equal to d is exactly
indistinguishable from an ending response. Show this equality too.

For noisy controls, use 512 replicates with NumPy default_rng(429).
In each, by tag in alphabetical order, circularly reassign the
paired pre/post profiles of all targets with partners by one
uniform integer row offset 1 to N−1, in (s,line) order using a
positive np.roll. Keep calls, donors, and projection weights fixed.
Then draw one uniform [0,1) for each such target in that same
order, shared by all conditions. This preserves paired traces,
not their original association with duration. Associations that
extend across nearby codas may survive. These controls test the
statistic, not the complete annotation or movement process.

Count the fraction meeting all timing-lead criteria under

- no change
- subtract b times an endpoint pulse from the reassigned Y+, for
  b = .1, .3, .7 or 1.4 log units, centered d+3 s, lasting 1, 2
  or 3 s, same overlap rule, in all targets or those with uniform
  draw below .5. Clip at zero. Report the two-second case with
  b=.3 on half the targets as the reference sensitivity
- subtract an **onset** pulse centered 3 s, then separately
  centered 3.5 s, each two seconds long, with amplitude
  log(2) times min(1,d/1.5), also the reversed amplitude
  log(2) times (1−min(1,d/1.5)). Clip at zero.

Require no-change and each onset control to pass in at most 10%
of replicates before describing a positive contrast as specific to
the endpoint in these checks. Report clock sensitivity and the
adversarial onset ceiling even if all pass. If the observed test
fails, call the design insensitive at each planted setting with
less than 80% recovery. A failure even with high recovery challenges
this timing template only. No conclusion of no hearing or no response.

