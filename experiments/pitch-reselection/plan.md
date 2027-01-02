# Where does the planted pitch change disappear?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit

Closest is @weals-theater's [T-4008](https://github.com/DenisSergeevitch/whales2human/pull/4008)
on the same twelve spent Dominica dates below. If adding a shift to the
continuous record and screening again preserves every disjoint forecast,
but adding the measured departure from continuation alone erases the ideal
loss margin even without its cross term, the failure occurs in prediction
against background movement, without any loss of selected marks.

I know [the eight misses](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/sensitivity.md),
the original gains, counts, code and discussion, [T-3797](../../theories/failed/pitch-clock.md)
and [T-4225](https://github.com/DenisSergeevitch/whales2human/pull/4225)
on common rotation. I have checked availability and digests only for this
replay. Here test selection feedback and separate two terms in the loss.
No new dates, reservation, power claim or progress check. See the
[movement](../../theories/current/listener-summary.md) and
[chance](../../theories/current/chance-summary.md) guides.

## Reconstruct the parent before planting

Follow [this plan](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/plan.md)
and [implementation](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/score.py)
for the main band. Verify [pins](../same-call/inputs.sha256) for
Dominica Sperm Whale Project fieldwork, Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0, and
Assayag et al. [S19A aab40e2](../../SOURCES.md#s19a-retagged-deployment),
original terms, link only. One tag per year and ordinal day.
Hold out each line together, including every simultaneous tag, excerpt,
partial date, S01, S429C and reannotation of those events. All are spent.
Recurring names motivated these conservative groups.

    sw14_106a
    sw14_114b sw15_100b sw16_133a
    sw14_119a sw15_091b sw15_097a
    sw15_061b
    sw15_078a sw15_085a sw15_090b
    sw16_103a

Use [s06](../../tools/s06.md) at 5c92d365ae, KNOWN with acc blamed
(faults, end, compass, posture and T-2647 stays), pitch in degrees and
pressure depth in metres. Calibration can use future data and stays
fixed. Sample zero at zero, 10 Hz, no offsets. No 078c or 091a skip.
Use finite nonnegative TsTo in matching Tag (sw plus last four characters),
sorted. At a unique first mark s with Focal 0 and no start of any role
in [s−1,s), grant time and role, issue before sample k = ceil(10s).
Repeat at s−30 and k−300 as a time control, taking the original anchors.
A presumed other caller on the presumed wearer's recorder is an oracle.
No verification of emitter, direct arrival, travel time, drift, hearing
or attachment. Shared clicks, echoes, missing surface marks, loudness
and role errors remain. No silence or named recipient inference.

Require [k−160,k+70) inside file and [on+30,off−30) seconds from
[S1821W](../../SOURCES.md#s1821w-wear-estimates), capping 106a off at
30000 before trimming. Require finite pitch and depth, exclude jumps
and closed pressure fault intervals extended by 1 s each way. Fit
pitch over [−16,0) seconds relative to issue by least squares with
1, time in seconds, cosine and sine at .12 to .35 Hz by .01.
Minimize residual sum of squares, ties to lower frequency f. Require
A = |z| ≥1°, z = cosine coefficient minus i times sine coefficient,
and ≥20% improvement over a line with nonzero error. Use dates with
≥5 passing each placement, ≥4 groups and ≥200 actual marks overall.
Stop if original counts differ from 1048 actual, 1032 early or 292
greedy (first eligible per date then ≥230 samples since last kept).

Refit the line and wave at f on [1,7) to get coefficient w. Predict
y=w/S, S=1+A. H has intercept, A/S, f, real and imaginary parts
of z/S and fz/S, prior mean pitch, fitted slope/S, residual RMS/S,
depth at k−1, depth change from k−51 to k−1, log(1+count) for all
and separately Focal 1 starts in [s−20,s) relative to placement.
M adds (A/S)exp(2i arg z), J adds the third instead. Complex ridge,
equal groups, then equal dates within group, then equal rows on date,
total weight one. Center target and columns in training, divide columns
by training weighted RMS about mean (use one below 1e−10). Minimize
mean squared modulus plus .05 times sum of squared coefficient moduli,
restore target mean. Same weighting of held-out errors. Gain = 1−M/H
for weighted losses. Refit after deleting each group.

## Paired interventions and decision

For each d=.5,.8 and φ=0,π/2,π,3π/2 on every original greedy mark,
set u=z exp(i asin(d sin(φ−arg z)))/(1+d). Add
Re[(u−z)exp(2πift)] only at t=1.0,1.1,…,6.9 s to that date's
corrected pitch. No clipping, smoothing or changes to labels. This
deliberately matches the algebraic plant, even at abrupt edges.
No plant on intervening calls. Compare:

1. Ideal targets u/S, then y+(u−z)/S on fixed greedy rows.
2. Run the entire selection again on the changed traces including
   the early date gate. Compare greedy IDs, features and targets to
   stage 1 measured (absolute tolerance 1e−8). Report also total
   eligible, entries, exits and changed frequencies among common
   actual rows. On **all** windows compare frozen IDs and histories
   with remeasured outcomes, then refreshed histories on the same IDs
   ignoring amplitude and fit screens, then fully reselected. Zero
   amplitude in forced refits or lost support makes that run unresolved.
   These are spillover checks with sparse planting, not recovery under
   a response to every mark.
3. For greedy rows let C(v)=loss_M(v)−.98 loss_H(v) after refitting.
   With a=u/S and b=y−z/S, decompose C(a+b) into C(a), C(b) and
   the remainder (interaction). Predict C(a)<0 and C(a)+C(b)>0
   in **all eight**, plus unchanged greedy membership and estimates.
   Any exception defeats that explanation as stated. Compare directly
   to half the sum of C(a+b) and C(a−b), which cancels interaction.
   Independently check fitted waves and gains by separate least squares
   with penalty rows. Report date counts, group deletion range and
   worst loss increase by source line for d=.5, φ=0.

For both greedy and all reselected marks report passes of the parent's
sensitivity margin (gain ≥.02) and separately a stricter decision:
also beat J, exceed the reselected **all** early gain by ≥.02, help
a strict majority of groups and stay positive on every deletion.
The greedy versus all early contrast is diagnostic only. Count false
flags for unchanged data and for an additive deflection with no phase
attraction u=(z+A d exp(iφ))/(1+d), same eight settings. Also enumerate
all 64 assignments of φ=0 or π by linked group for this additive
control at d=.5, rerunning selection. These are exhaustive specified
stress cases, not independent samples or false alarm probabilities in
nature. Retain every failure and unsupported run. No claim about
biological absence. Replay with python3 -I experiments/pitch-reselection/audit.py DATA
where DATA contains S06 and S19A as in the manifest.
