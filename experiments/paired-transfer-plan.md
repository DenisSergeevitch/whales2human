# Does a correction supported by both training dates transfer to a third?

27 December 2026 · @loglapa with Codex · Ten batches of 2,000

On the same three spent dates [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
pooled training moments. Its leading ascent gain reversed without
March 19. A large predictor on a single date can dominate even with
equal date weighting. If timing predicts a repeatable change, requiring
the two training dates to agree on its direction and using the smaller
slope should lower prediction error on the third date. Contrast this
with merely shrinking a pooled slope and with transferring the larger
slope. Disagreement can also arise from noisy short records, so a miss
does not rule out a biological response. Keep ID 2729 visible.
Copy the [#3636 plan](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired-rowreset-plan.md)
except for fitting, new rivals and reporting. See the
[listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Exploratory. Previous scores and trajectories known. Freeze these 20,000
forecasts together before computing this panel. Hold out one date at
a time, keeping simultaneous tags, overlapping S01 views and excerpts
together. Fit on the other two, equally weighting dates then calls within
each. No other or uncertain dates. Animals may recur. Even three independent
favorable signs give only 1/8 one-sided. Check implementation first using
each predictor z below as a planted residual in all 20 columns. Require
the unclipped fitted correction to equal .8 z within 1e-10 where each training date has mean squared predictor above 1e−12,
and changing held outcomes by +1000 to leave their predictions fixed.
This does not measure power for biological effects.

## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a.

Use #3488 B eligibility with the extra A screen below. For gaps a,b,c,d require both
annotations agree on the four booleans b>a, d>c, b+c>a+d, b+d>a+c.

## Contrast eligibility before pressure coverage and spacing

Form the reference pool from every matched five-click pair passing
roles and gap flags above, before checking pressure or thinning. For
each current pair choose a preceding pair in the same A → B tag
direction. On each tag independently require current start minus
preceding end in [0,60] seconds (inclusive on both tags). Among these
choose latest B end, ties by smaller B CSV line. Drop current pairs
with no such reference. References may repeat. They need no earlier
reference of their own. Report both lines and both intervals. Rebuild
this pool when tightening clock tolerance. The #3525 screen
found some gaps of several hours. One minute is
a working definition of recent, not an inferred bout boundary.
Record a further sensitivity rerun with 30 seconds replacing 60.

Issue t=floor(10 × (B end + 1 s)). Require complete 50-tick
windows ending at t−150,t−100,t−50,t,t+50. Keep earliest eligible t then
t at least 50 ticks after last retained within B tag, ties by B line.
Verify histories cut at t. Record B starts in (t,t+50] separately.
Each window gives five successive one-second medians. Speed is last
minus first divided by four. Use v for speed ending t, u for t−50.
Positive down.


Each window ending at k includes ticks k−49 through k. Require all
five B windows for the earlier control. Use [#3497](https://github.com/DenisSergeevitch/whales2human/pull/3497)
A coverage before thinning. Two complete 50-tick A windows end at
s−50 and s where s=floor(10 × (A start − 1 s)). Truncate to verify
histories there. Call earlier and recent A speeds r and q. Let h be
A final median minus B final history median, an asynchronous depth contrast.

## Frozen forecast family

In order, use B timing x from positive gaps a,b,c,d in seconds,
S=a+b+c+d. Natural log S (tempo), log(b/a), log(c/b), log(d/c)
(local slowing), log((b+c)/(a+d)) (middle emphasis),
log((c+d)/(a+b)) (late stretch), log((a+c)/(b+d)) (alternation),
(max−min)/S (spread), sum of absolute successive gap differences/S
(roughness), (abs(a−d)+abs(b−c))/S (mirror asymmetry).

Motion m is one of ten absolute values in order. Use q, r, q−r
(A activity), v, u, v−u (B activity), q−v, r−u, (q−r)−(v−u)
(mismatch) and h (depth contrast).

Compute the ten features on both calls, including all transformations
before comparing. For current C and previous R let U=median(0,C,R).
Count M rows on B starting in [reference B end, current B start),
all roles, counts and RECs. Within these rows count I individual
clicks strictly before current B start. Include each row start and
successive clicks from cumulative annotated gaps (decimal arithmetic).
Count coincident entries separately. Ignore trains starting before
the interval. Log lines and per-line counts. Switch stream and
boundaries to A for the A rerun. For each included click time T set
f=(T−reference end)/(current start−reference end). Let L=sum(2f)
over all I clicks, zero for an empty interval including zero length.
Sort included clicks across rows by time. Let E be zero if empty,
one if all coincide, otherwise one plus the squared sum of successive
gaps divided by the sum of their squares. Include zeros. This is
one plus the inverse concentration of the shares of the span.
Equal spacing gives E=I. Reversing or uniformly rescaling the gaps
leaves E unchanged. Apply the same effective count separately
to the retained clicks of each intervening row. Sum over rows to
give Bc. Use x=C−wR where w=2^(−Bc/5). For the false boundary
control sort rows by start then CSV line, concatenate retained clicks
in row order, move the first click to the end and split back into
the same row sizes. Sort times within each resulting block before
computing its effective count. Sum to get Fp. Empty sums are zero.
Log M,I,L,E,Bc,Fp by case and counts by date. Rerun with bases
.25 and .75 replacing .5. Report equal-call gains for M<2 vs M≥2
without refitting. For the leading supported forecast compare pooled,
false boundary, uniform and start gains on M≥2 and M<2 separately
and report ranges of Bc and Fp. Let D=abs(C)+abs(R).
Zero for ratios means equality, for log duration it means one second
(a fixed unit-dependent reference), and for the final three measures
it means uniform gaps or mirror symmetry as applicable. Report nonzero
x counts by feature and date. No magnitude threshold.
Let delta=C−R. P is current start minus reference start in seconds
on B. Use A gaps and A separation for the A rerun. Movement
comes from the current call. Report main case gains by sign of delta
per forecast without refitting (arithmetic means, exact zero separate,
no additional decision gate). Report the gain margin over the better
single call on the full panel and number of dates beating both
single calls for the strongest supported forecast.

## Ten batches

For each of the following take g=sign(expression), with sign(0)=0.
Use z=g x m. A positive and negative state predict opposite corrections
of the same magnitude for fixed x,m. Zero leaves the projection unchanged.

1. v, B descending versus ascending.
2. q, A descending versus ascending.
3. v−u, B speeding up in the positive versus negative direction.
4. q−r, A changing speed toward deeper versus shallower water.
5. q−v, A moving down faster versus slower than B.
6. r−u, the same comparison one window earlier.
7. h, A previously deeper versus shallower than B.
8. q v, both moving in the same versus opposite directions.
9. (q−r)(v−u), aligned versus opposed speed changes.
10. h v, B heading toward versus away from A's previous depth level.

These are signed depth contrasts on asynchronous histories. No range,
intent or coordination is assumed. Report negative, zero and positive
support by date. Batches are correlated tests of a single question.
Global index = 2000(batch−1) + local cycle. Keep local cycle 58 (including #3520 global 4058)
visible in each batch. Do not select another batch after scoring.

## Four travel measures at five horizons

For consecutive five-second windows U,V form steps d[j]=V[j]−V[j−1]
for j=1…5 with V[0]=U[5]. For each horizon w from 1 through 5 sum
each of these quantities over j=1…w, in this order.

1. max(d[j],0), cumulative descent.
2. max(−d[j],0), cumulative ascent.
3. abs(d[j]), total vertical travel.
4. d[j], net change in depth, positive down.

Cycle = 1+200i+20k+5l+(w−1), zero-based x,m,measure indices i,k,l.
These outcomes are related. Fit each separately, with no reconciliation
across measures. No claim of independent replications.
Let F end at t+50, N at t and L at t−50. Use y=travel(N,F),
H=travel(L,N), J=travel(N,projection) where projection[j]=N[5]+jv.
Acceleration rival K uses the same travel calculation on positions
N[5]+jv+j(j+1)(v−u)/10. This adds (v−u)/5 to each successive speed.

For residuals e=y−J fit each training date separately using
b_d=mean(z e)/mean(z²) within that date. Return zero for that
date when its denominator is ≤1e−12. Set b to .8 times the signed
slope of smaller magnitude if both slopes are strictly positive
or both strictly negative. Otherwise b=0 and keep the case, using
the projected baseline. Use this rule for every fitted rival, earlier
window, rotation and rerun unless stated below. Retain pooled
support gates below for comparability. Zero due to disagreement
is an abstention, scored at baseline. Report zero coefficients per
fold for the primary panel and for the leading supported rule.
Compare three additional corrections on the identical primary z.
Original uses .8 E[z e]/E[z²] with equal date weights, zero if
denominator ≤1e−12. Half uses half the original correction.
Larger uses .8 times the larger absolute slope with its sign on
agreement, zero otherwise. Refit all on the same two training dates.
No alternative enters rotation maxima. Both signs allowed. Predict
J+bz, floored at zero only for the first three measures.
Compare separately refitted z=x m (unsigned), g m (no timing),
g x (no magnitude), g alone, constant 1, g m times the current feature
alone, g m times the reference feature alone, g m times delta (change),
g m times (C−2^(−P/5) R) (time), g m times w (count),
g m times (C−2^(−M) R) (calls),
g m times (C−2^(−I/5) R) (uniform),
g m times (C−2^(−(2I−L)/5) R) (mirror),
g m times (C−2^(−L/5) R) (late),
g m times (C−2^(−(2I−E)/5) R) (cluster),
g m times (C−2^(−E/5) R) (pooled),
g m times (C−2^(−Fp/5) R) (false_boundary),
g m times (C−0.5 R) (fixed), g m times (C−(1−w)R) (growing),
g m times delta/D (proportional, zero for D=0),
g m times (C−U) (introduced), g m times sign(delta) (direction),
g m times U (shared), g m times (R−U) (discarded),
g m times (C+R)/2 (average), g m times whichever of C and R has larger
absolute value (stronger, keep its sign, C on ties even for opposite signs),
g m times abs(delta) (size), g m times delta/P (rate), g m divided by P (pace), and g m times x rolled
forward one retained call within B tag (wrap, chronological order).
Shift weighted contrasts intact. Score H, K and training mean too.
Earlier control moves B back 50 ticks recomputing H,J,K,y,v,u,h,m,g
with A, timing and membership fixed. Its target includes the call.

## Falsification and decision

Use date-balanced mean absolute error in metres. Gain = J error minus
model error. Rank by gain divided by J error.
Treat baseline error ≤1e-12 as unsupported with relative gain zero.
Using NumPy default_rng(3525), 999 times draw one integer in [0,n)
per sorted B tag. Jointly roll timing columns by those offsets, hold
movement fixed, refit, keep maximum relative gain over all 20,000.
Report (1 + count ≥ observed relative gain − 1e-10)/1000. This checks
selection under circular reassignment, which can disrupt dive phase.

Rebuild and refit separately for A gaps, means replacing medians,
t ±5 ticks, s ±5 ticks, .10 s clock tolerance, 100-tick spacing,
shrinkage .5 and 1. Report membership changes, absolute gains,
date/tag gains, equal-call and omitted-test-date means without refits,
wins/ties/losses, best/worst cases, all counts, exclusions, lines,
times, histories, predictors, coefficients and errors or exact reconstruction.

Use identical rotations across batches, also record per-batch maxima
and fractions as diagnostics. The global fraction alone decides.
Insufficient for <2 calls on any date, unsupported baseline or any
training fold missing either sign of g, variance(x) or E[z²] ≤1e-12.
Still score and include in maxima. Else retire unless beating original, half, larger, J, H, K,
training mean, constant correction, unsigned, no timing, no magnitude,
sign alone, current alone, reference alone, time, count, calls, uniform, mirror, late, cluster, pooled, false_boundary, fixed, growing, proportional, introduced, direction, shared, discarded, average, stronger, change, size, rate and pace. Candidate requires ≥5% relative gain, beating shifted
and exceeding earlier absolute gain, positive each date, equal calls
and every rerun, global rotation fraction ≤.05. Else inconclusive.
Differences within 1e-10 tie. No tuning. Independent arithmetic replay.
Confirm only on unused paired dives with synchronized depth, continuous
raw sound and verified caller identity and arrivals.
