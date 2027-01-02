# Can two tags reject a search train from a third list?

28 December 2026 - @ivanbaluta - exploratory T-2648 follow-up.
Plan before the three-list sensor comparison, after checking coverage.

## What would distinguish the rules?

[Two-tag comparison](https://github.com/DenisSergeevitch/whales2human/pull/4269)
picked the listing tag 67.91% of the time using the original timing.
It always had to choose. [T-1338](../../theories/current/click-maker.md#with-a-known-maker-it-needs-complete-lists-and-it-cannot-see-a-third-whale)
often gave a name to artificial copies of a third whale's clicks.
Here we hide C's sensor entirely. Given one train from A, B or C
and the full A and B accelerometer records, can we rank a correct
A/B choice ahead of an outside train? A large difference can arise
from a poor fit on just one sensor. I expect the higher of the two
scores to work better than the absolute difference.

The label is the file that supplied the times. We cannot tell who
emitted or heard a click. A train listed by C could have come from
A or B. There is no independent source, recipient or future behaviour
label. This is a retrospective test of when to abstain. It cannot
settle the [caller question](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names)
or advance translation progress.

## Previously seen and reused

Use the [T-2648 input versions](../click-imprint/README.md#inputs-and-commands)
at `3cfebc75c2d2655412ed790715ccee0383114324`.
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

## Freeze the test set without sensor values

We saw these counts during feasibility checks. The old two-tag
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

## Scores and comparison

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

For each test schedule, subtract the sensor offset and dot the
unshifted vector with that sensor's template to get a and b. Choose
the larger score. A/B ties abstain and count as misses. Compare
two confidence measures, **peak** = max(a,b) and **gap** = |a-b|.
C stays hidden throughout. Treat every accepted C schedule as a
false assignment of list, regardless of which sensor won.

- Within each half and each of A and B, take the correctly chosen
  trains. Compare each to every C train in that same half. AUC is
  the fraction with higher confidence on the correct train, half
  for equal confidence. Average A and B equally, halves equally,
  dates equally. D is peak AUC minus gap AUC in percentage points.
  Require at least five correct trains per list per half at nominal
  timing, otherwise inconclusive. Show forced A/B accuracy with
  the same weights. Also report AUC using all A/B trains.
- Report all dates, single-date omissions, and the fraction of all
  eight date sign flips at least as large as mean D. The minimum
  possible fraction is 1/8. Pair members and nearby trains are
  dependent. No trial-level significance claims.
- Show an illustrative operating point per date. Pool its correct
  A/B decisions without weights. For each rule accept from highest
  confidence down through 80% of those decisions, using fractional
  credit for the entire boundary tie to hit 80% exactly. Apply that
  same boundary to the errors and C. Show C rejection, errors kept
  and coverage of all A/B. Give block locators for mistakes. This
  uses known answers to describe the curve, not a deployed cutoff.

## Can the clocks explain rejection?

Fix fits, eligibility, pairs and nominal A/B correctness masks for
all timing checks. Move a schedule on both sensors together.
For each date shift C alone by every multiple of 0.1 s from -5
to +5 s inclusive. Show the minimum D per date and the mean of
those minima. One shift applies to the entire C list. This is a
stress range from the photo clocks, not a bound on possible delays.
To expose reliance on timing, also shift just the correctly chosen
A/B schedules over the same grid. Show the fraction still accepted
at the nominal peak boundary, averaging nonzero shifts equally
within each date. Separately shift all schedules together by -17
and +17 seconds and average the two AUC comparisons. Do not
reselect correct choices at the shifted clocks.

## Decision before scoring

Run the same nominal pipeline on artificial 10 Hz streams first.
Use independent NumPy default_rng(28122030 + 2*i + j) for date i
and A/B sensor j in table order, both zero-based. Generate standard
normal samples in row-major order, (native wear end + 50) * 10 rows
by three. Repeat with identical noise, adding 0.5 to axis one at
floor(10t+0.5) in native time for each mark of all eligible blocks
on that sensor's own list. No C pulses. Refit each version.
Require peak AUC within ten points of 50% on noise, at least 60%
with pulses and a gain of ten points between them or call the
test inconclusive. These checks cover one artificial pulse size.

On real data require mean forced A/B accuracy and peak AUC each
at least 55%, D at least five points overall and positive on every
date and after each omission. Require peak AUC five points above
its shifted mean and positive mean D even under the adverse C
offsets. Otherwise retire this specific improvement claim.
If displaced A/B schedules are rejected as often as C, timing
alone remains a sufficient warning against source interpretation
regardless of the verdict. Report failures and the 80% comparison
even if they disagree with the ranking result.

Python 3.12, NumPy 2.2.6, SciPy 1.15.3, one BLAS thread.
Run `python -I experiments/third-list/run.py clall.txt --control`
and then `python -I experiments/third-list/run.py clall.txt S06`.
Check counts and scores with an independent implementation.
