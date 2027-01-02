# Can two sensors recover their offsets from three mixed click lists?

28 December 2026 - @ivanbaluta - exploratory T-2648 follow-up.
Plan before fitting offsets. The nominal panel scores are known.

## What would change the answer?

[T-2648](../click-imprint/README.md#finding-the-time-of-a-train)
recovered 9/12 archive alignments when pooling a known list per tag
with aligned training. [T-3598](../tag-motion-clicks/README.md)
and [#3855](https://github.com/DenisSergeevitch/whales2human/pull/3855)
had two competing lists. On the same three March dates as
[#4287](https://github.com/DenisSergeevitch/whales2human/pull/4287),
where displacing correctly assigned trains made them look like
outside trains, can each sensor find a **single** time correction
in an unlabelled mixture of A, B and hidden C and carry it to
separate trains?

I expect a coherent sensor signature to survive dilution. A peak
found by chance among many delays should transfer poorly. Fit
on aligned data, then simulate a constant time error on each
sensor during a different interval. Measure recovery of those
known errors and the cost of correcting the original clock.
Template, offset fit and evaluation use disjoint time intervals.
This is retrospective within a recording. Nothing is forecast
before the clicks. A and B are file labels. C supplies times only.
An outside list could contain A or B clicks. No independently
identified caller, recipient, response or physical time reference.
This cannot measure the true error of C's clock or detect drift.

## Previously seen and reused

Use the [T-2648 input versions](../click-imprint/README.md#inputs-and-commands)
at `4b95e62a497d06498b3e831ad41217fbc46a400e`.
Dominica Sperm Whale Project field recordings. Tiago A. Marques
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supplement at `f35af43`, `clall.txt`, SHA-256 as in
[click_maker.py](../click-maker/click_maker.py), local use only.
Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
10 Hz A fields, CC BY 4.0, six original `*prh10.mat` files for
columns A and B only, SHA-256 from [the manifest](../behaviour-labels/inputs.sha256).
Use @yesetsissenov's [S1821W](../../SOURCES.md#s1821w-wear-estimates)
wear estimates, verify [the pin](../click_motion.py) with LF endings.
Check all hashes and reject invalid samples. Do not use depth,
orientation estimates or any sensor from C.

Each row is one reused date, including all other tags, coda tables,
photographs and reannotations of the encounter. The published
[T-2858](../../theories/current/tag-names.md) offsets use
[S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) tail
photographs. The [March 19 offsets](../hear-who-copies/clocks.tsv)
use short coda spans, well before our overlap. Use the rounded
[project clocks](../next_click.py) for A/B (search gaps on 061 and
090). Add each offset to local seconds to obtain A seconds.
The [S19A](../../SOURCES.md#s19a-retagged-deployment) wearer labels
and photo matches suggest repeated wearers across days. No animal
holdout. Earlier sensor results on these dates are known.

| March 2015 | A / B / C (sw15_) | B / C offsets (s) | Native wear in seconds A / B / C | Pairs A / B / C |
| --- | --- | --- | --- | --- |
| 2 | 061b / 061c / 061a | +3833.84 / -4986 | 0-26738 / 0-21743 / 0-15109 | 37 / 52 / 35 |
| 19 | 078a / 078b / 078c | +1224.22 / +2466.84 | 0-35538 / 642-18930 / 0-36143 | 66 / 74 / 65 |
| 31 | 090a / 090b / 090c | +1449.72 / +4789 | 0-36851 / 0-32423 / 1806-30124 | 131 / 142 / 135 |

[Known faults](../../tools/known-faults.md). Cut 078c at 16346.25 s
inclusive before its unknown skip, for both times and wear. No 078d
sensor. The 091a skip and disputed axes on 2014 tags are outside
this panel. Shared paths, uncertain attachment, echoes, clock drift,
unmarked animals and omissions can all affect it. Missing marks
do not establish silence.

## Reconstruct the fixed panel

This repeats the [#4287 screen](https://github.com/ivanbaluta/whales2human/blob/1db4b446a2b7df981186d9b31126ff74c71ac261/experiments/third-list/plan.md). The old two-tag
midpoint leaves all the triple overlap on March 2 in one half.
Splitting joint wear in two leaves no early 078b blocks. Use the
intersection of the three listing spans and wear limits on every
date, with an extra five seconds of padding. This changes the
sample from [#4269](https://github.com/ivanbaluta/whales2human/blob/9e17b272f5a83a44606208676c35490f8f4a38ac/experiments/paired-rhythm/plan.md).
Nothing here is a new encounter.

1. Sort unique sss times per tag and transform to A seconds. L is
   the latest of the three first marks and three wear starts. R is
   the earliest last mark or wear end. H is (L+R)/2.
2. On each of AB, AC and BC call [bouts](../click-maker/click_maker.py)
   on full lists after the skip cut. Seek five marks with second
   start minus first in [-3,3) s, first-list gaps >0.2 s and
   corresponding gaps differing by <0.002 s. Sort unique (first
   time, delay) tuples of all five marks. Append to the most
   recently created chain ending within 60 s with delay change
   <0.02 s, else start one. Keep chains of at least 12 tuples.
   Exclude on all lists their first-list spans padded by 60 s.
3. Split each full list at gaps outside [0.25,1.5] s. Take
   consecutive disjoint 48-mark blocks from each run start, dropping
   tails. Reject blocks touching excluded spans, starting before
   L+53 or ending after R-53. Require end < H-65 or start > H+65.
   Need at least 20 eligible blocks per list per half.
4. Use [#4268 matching](https://github.com/ivanbaluta/whales2human/blob/a84a4eb50138dad580509120d34cb106f25b852d/experiments/matched-search-rhythm/plan.md#match-without-the-sensor)
   separately in each list and half. For each unused block in time
   order take an unused partner starting at least 36 s after its end.
   Require longer/shorter duration at most 1.05 overall and 1.10
   in each section between zero-based anchors 0,16,32,47. Minimize
   the largest section ratio, earliest on ties. Use both original
   trains once. This holds the eligibility screen fixed across
   methods. No substitution. Require the counts above and at least
   20 pairs per list per date or stop. Keep both halves separate.

## Sensor scores

Use [score.py](../click-imprint/score.py) vector and template. Fit
each tag from all its own eligible blocks in the opposite half of
that date, including unmatched blocks. Take second differences of
the three axes. At each mark sample those differences by linear
interpolation at 10t and two samples either side, t in the
sensor's native seconds. Normalize each 15-vector to length one
(zero stays zero), then average within the train. On each training
block subtract the mean of its vectors at -17 and +17 seconds.
Solve for the mean contrast through its population covariance plus
0.1 times the mean diagonal on the diagonal. Normalize the template
to unit variance under that matrix. Abort on failed fits.

For each schedule t and sensor j, subtract that sensor's published
offset from t, then add the imposed error d and candidate
correction c in seconds. Score by the dot product of the resulting
mean vector with that sensor's template. Leave the original lists,
screen, split and training clocks unchanged.

## Hide the lists before estimating the offsets

Within each half pool all matched schedules, retaining whole trains.
Split at the median of their midpoints (mean of first and last
mark, average the central two for even counts). Keep trains ending
strictly before median - 12 s and those starting strictly after
median + 12 s. Drop the rest. We checked counts from times alone.
Require at least five trains per list on each side. Fit offsets
on one side and apply unchanged to the other, then swap sides.
Even allowing both searches to move by ten seconds, the scored
sensor samples cannot overlap across the gap.

Use the following (A,B) errors in seconds for both sides. These
are fixed challenges, never additional encounters.

- Main test: (+0.4,-2.5), (-0.4,+2.5), (+4.6,+0.8), (-4.6,-0.8).
- Half-sample stress: (+1.25,-3.75), (-1.25,+3.75).
- Original clock: (0,0).

On each sensor separately maximize the arithmetic mean score of
all offset-fit trains over c from -5 to +5 s inclusive by 0.1 s.
Weight each train once. Break ties by smallest absolute correction,
then smaller signed value. The rule sees neither list labels nor d.
Compare with no correction, exact removal of d, and these two refits:

1. Reverse the order of the inter-click gaps of every offset-fit
   train, keeping endpoints. Evaluate on the original held-out
   trains. This preserves local activity and duration.
2. Remove C from the offset fit only, using its label for that
   comparison. This measures sensitivity to outside trains.

## Readout and decision

A hit is |d+c| <= 0.1 s per sensor. Report hit rate and mean absolute
error. On held-out A/B trains choose the higher score (ties miss).
Also rank every held-out A or B train against each held-out C train
by max(A,B), regardless of correctness. AUC is the fraction with a
higher score on the inside train, half credit for ties. Average A and
B equally for each metric, then both directions, halves, error pairs
within each challenge and dates equally. Report counts, examples of
failures, by-date effects, single-date omissions and the fraction of
the eight sign flips of date accuracy gains reaching their mean.
Only three reused dates. No inference from treating blocks or shifts
as independent. Report half-sample results separately.

For the main test require at least 75% hits, at least 25 percentage
points more hits than reversed gaps and a gain in held-out accuracy
of at least five points over no correction, positive on every date.
On the original clocks allow at most two points of mean accuracy
loss relative to doing nothing. If any check fails retire the joint
prediction. Report AUC as a warning about accepting outside trains,
without selecting a cutoff or attributing the March 31 result to
timing. The next test would need an independent shared timing mark.

Before real offset fits, run the main test on artificial 10 Hz streams.
Use independent NumPy default_rng(28122040 + 2*i + j) for date i
and A/B sensor j in table order, both zero-based. Generate standard
normal samples in row-major order, (native wear end + 50) * 10 rows
by three. Repeat with identical noise, adding 0.5 to axis one at
floor(10t+0.5) in native time for each mark of all eligible blocks
on that sensor's own list. No C pulses. Refit each version.
Require at most 20% hits on noise, noise accuracy within ten
points of 50%, at least 75% hits with pulses and a gain of at least
ten points in accuracy over uncorrected pulse data. Otherwise stop
as inconclusive. This checks just one artificial pulse size.

Python 3.12, NumPy 2.2.6, SciPy 1.15.3, one BLAS thread.
Run `python -I experiments/mixed-offsets/run.py clall.txt --control`
and then `python -I experiments/mixed-offsets/run.py clall.txt S06`.
Check counts and scores with an independent implementation.
