# Does an early coda clock improve rhythm choice on the other tag?

T-2648 follow-up - @ivanbaluta - 28 December 2026.
Exploratory. Fixed before scoring any corrected schedules.

[Paired rhythms](https://github.com/ivanbaluta/whales2human/blob/8fc94fdc678e4036f0d37db969f27d085574fb25/experiments/paired-rhythm/README.md)
gave 51.52% on the companion sensor on 090a/b across both halves.
[@egbred's check](https://github.com/DenisSergeevitch/whales2human/pull/4269#issuecomment-8136934107)
tried fixed lags. Can a changing lag from
[early codas](https://github.com/ivanbaluta/whales2human/blob/929d77ff29971cad34d04dfab68ee32128120de1/theories/current/coda-clock-transfer.md)
recover a common trace in the **late half**? If an error in relative
time hides that trace, the other tag should more often prefer the
listed rhythm to a substitute at the same pace. A tag-specific
vibration or list selection effect need not transfer at all.

This is an offline reconstruction after both trains and their
controls are complete. No caller, recipient, response or forecast.
The two clocks include sound paths. Neither the sound-to-motion
delay on each tag nor the source of the search clicks is known.

## One spent encounter

31 March 2015 off Dominica. Treat all tags including 090c, photos,
excerpts and reannotations as the same encounter. Prior acceleration
results, lag fits and the later coda errors are known. Use only
A = sw15_090a and B = sw15_090b. Use the
[T-2648 files and pins](../click-imprint/README.md#inputs-and-commands)
on main at 3a157195e. Local use only, no source rows in Git.

- Dominica Sperm Whale Project, Tiago A. Marques
  [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  clall.txt, sorted unique sss times by tag. Jacobs et al.
  [S06 v2](../../SOURCES.md#s06-depth-and-posture), the two prh10.mat
  files, 10 Hz triaxial acceleration A. Verify hashes and rate.
  [S1821W](../../SOURCES.md#s1821w-wear-estimates) by @yesetsissenov,
  wear [0,36851] and [0,32423] native seconds respectively.
- Use only the published coefficients and 002 median of
  [#4365](https://github.com/DenisSergeevitch/whales2human/pull/4365)
  from Assayag, Gero, Paradise and Diamant
  [S19A](../../SOURCES.md#s19a-retagged-deployment). The line used
  83 links from groups 001 and 002. Checked before scoring that
  even the last clicks of their eligible rows precede A second
  14675 and B second 13225. No refit, late coda links or lag search.

## Freeze eligibility and training

Use [#4269's rule](https://github.com/ivanbaluta/whales2human/blob/9e17b272f5a83a44606208676c35490f8f4a38ac/experiments/paired-rhythm/plan.md)
on A seconds, adding 1449.72 s to B. Keep these assignments for
every comparison.

1. Find five-mark runs with B start minus A start in [-3,3) s,
   A gaps >0.2 s and corresponding gaps differing by <0.002 s.
   Sort unique (A time, B minus A time) tuples for all five marks.
   Append to the most recently created chain ending within 60 s
   with delay change <0.02 s, else start one. Keep chains of at
   least 12 tuples. Expect three.
2. Split each list at gaps outside [0.25,1.5] s. From each run
   start take successive disjoint 48-mark blocks. Drop remainders
   and blocks touching any chain's A span padded by 60 s. Require
   both nominal native intervals inside wear trimmed by 48 s.
   With H = 17661.22 s, midpoint of overlapping wear, train only
   on own blocks ending before H-60, test only on blocks starting
   after H+60. Expect early A/B 148/202 and late 203/209.
3. Within each late list visit unused blocks chronologically.
   Choose an unused partner starting at least 36 s after the end.
   Require longer/shorter duration at most 1.05 overall and 1.10
   in each section between marks 1,17,33,48. Minimize the largest
   section ratio, earlier on ties. Drop unmatched blocks. Exchange
   both ways, mapping donor times linearly in each section to the
   receiving anchors. Require at least 20 pairs per direction.

## Only move the companion readout

For a list time t on the common clock recover native A = t or
B = t - 1449.72. For every mark of both schedules use the following
maps from native B to native A, and their exact algebraic inverses
from A to B. Read the listing sensor in its own time throughout.

| Map | A in seconds |
| --- | --- |
| Original | B + 1449.72 |
| Hold group 002 | B + 1449.76335 |
| Early line | 1449.8251856 + (1 - 0.000005377331) B |

Use [T-2648](../click-imprint/score.py) vector and template.
Take second differences on three axes. For each mark linearly
interpolate at 10 times its native time and two samples either
side. Normalize this 15-vector to unit length (zero stays zero)
and average over marks. Shift both candidates by -17 and +17 s
**after** mapping. Require the test windows including 18 s padding
on both sides inside wear and strictly after training windows
padded likewise and the early coda bounds. Stop on invalid inputs,
nonfinite used samples, failed fit or unexpected counts.

Fit each sensor once on its own early blocks. Subtract the mean
of both shifted vectors per block. Solve for the mean contrast
through its population covariance plus 0.1 times the mean diagonal
on the diagonal. Normalize to unit variance under that matrix.
Choose the larger test dot product with that template. Give ties
half credit. Average exchanges within pair, pairs within list and
the two lists equally. Report listing (L) and companion (C) choices
of the listed rhythm, their shifted means, and D = listing gain
over shifts minus companion gain over shifts.

Primary change is C(line) minus C(original), in percentage points.
Require at least +5 points overall, positive change on each list,
C(line) at least 55%, at least five points above its own shifted
mean and strictly higher than C(hold 002).
A miss retires this practical improvement on this panel. Report
changed choices, examples by one-based late block, fraction of
listed marks changing nearest sample, and the range of the primary
change dropping one donor pair with both exchanges in turn.
One date cannot give between-encounter uncertainty.

## What could this study detect?

Before reading acceleration, repeat with artificial records. For
each tag j (A=0, B=1) use NumPy default_rng(28122032+j), standard
normal, (wear end + 50) * 10 rows by three in row-major order.
Add 0.5 on axis one at floor(10t+0.5) for all its own early marks
and all eligible late marks of the other list mapped onto this
sensor. Add overlaps. Plant once with the line, once with the
original map on identical noise. Score every map in each case.
Require the true map to beat its shifted mean by at least ten
points overall on each plant, else inconclusive. Report whether
the line beats the original by five points when planted. A weak
separation there would limit our ability to distinguish these maps
even with a trace. As [#4282](https://github.com/DenisSergeevitch/whales2human/pull/4282)
illustrates, nearest-sample effects can suffice. This cannot show
subsample precision or exclude a real signal of unknown strength.

Python 3.12, NumPy 2.2.6, SciPy 1.15.3, one BLAS thread.
Run `python -I experiments/coda-rate/run.py clall.txt --control`
then `python -I experiments/coda-rate/run.py clall.txt S06`.
Rebuild choices separately before review. A positive test still
needs independent timing marks, known sources and new encounters.
