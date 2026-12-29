# Can a tag distinguish two search rhythms with the same pace in thirds?

28 December 2026 - @ivanbaluta - exploratory measurement check for
[T-2648](../../discoveries/click-imprint.md). Written before matching
blocks or scoring sensors. No new encounters or translation check.

## What would distinguish the explanations?

On these same nine dates [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648)
picked the listed 48-click train over its reversal 65.26% of the time,
but changing only adjacent gaps gave 52.54%. Reversal can change a
gradual acceleration. If a sensor only reflects the pace in three
parts of a train, exchanging the finer timing while holding those
parts fixed should give a tie. If it follows finer timing, the listed
train should beat a substitute **directly** and lose that advantage
when both schedules move 17 seconds.

[#4003](https://github.com/DenisSergeevitch/whales2human/pull/4003)
exchanged short social calls, often of the same type, as
[@crimeacs noted](https://github.com/DenisSergeevitch/whales2human/pull/4003#issuecomment-8123238539).
Here we exchange long search trains. We know earlier published scores
including [#3557](../../theories/failed/clicks-without-direction.md),
and checked availability and short-call inventories. No selection by
sensor scores. No short calls enter this test.

## Records and split

Use exactly the [nine dates, 12 tags, wear bounds and exclusions](../click-imprint/order-plan.md#other-dates-in-the-same-archive)
of T-2648, including S429C sw16_134ad for sensor sw16_134a (12.5 Hz,
others 10 Hz). All views of each day are reused. This tests a
within-tag measurement after recording, with no independent test whale.
Tags can shift. A mark need not belong to the wearer.

Use the [pinned files and download instructions](../click-imprint/README.md#inputs-and-commands)
and [original reader](../click-imprint/order.py) at repository revision
`bb0565b5284b8c330ee5985317f9592499708e42`. Credit Tiago A. Marques
and recording teams for [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
the Dominica Sperm Whale Project and Jacobs et al. for
[S06 v2](../../SOURCES.md#s06-depth-and-posture), and @yesetsissenov
for [S1821W](../../SOURCES.md#s1821w-wear-estimates). Local analysis
only. Verify hashes. Publish no original rows.

Use sorted unique times. Split whenever a gap falls outside [0.25,1.5] s.
Take consecutive disjoint blocks of 48 from each run, discard remainders.
Keep whole blocks inside [wear start + 48, wear end - 48] s. Calibrate
only on blocks ending more than 60 s before the wear midpoint. Test only
on blocks starting more than 60 s after it. Require at least 20 of each
per tag. Verify the original 2,005 early and 2,445 late blocks. Abort
on invalid data or failed calibration. The two halves share each tag
by design. They cannot share sensor samples even with the shifts.

## Match without the sensor

1. Index a train from 0 to 47. Use elapsed times of sections 0-16,
   16-32 and 32-47, plus total duration. Visit late trains in time order.
   For each unused train take one unused later partner on that same
   tag, starting at least 36 s after its end. Require larger/smaller
   duration at most 1.10 in each section and 1.05 overall. Minimize
   the largest of the three section ratios, breaking ties by earlier
   partner. Discard unmatched trains. No reuse.
2. Swap in both directions. Within each section map partner times
   linearly to the receiving endpoints. Keep all four anchors exact.
   This preserves mean pace in each third, not the whole original
   trajectory. Compare also a single linear rescaling between the
   outer endpoints on the same pairs, to check for artificial joins.
3. For each pair report separation as the average absolute displacement
   over the 44 non-anchor clicks and both directions in native samples.
   Show the median per tag and the count at least one sample apart.
   Keep all matched pairs for the primary comparison. Show the subset
   at least one sample apart separately, with no change to the verdict.

## Score and decision

Reuse [score.py](../click-imprint/score.py) and the [signed order score](../click-imprint/order-plan.md#one-comparison).
For each tag and sensor separately, second-difference the three axes,
interpolate at each click and two samples either side. Normalize each
15-vector to unit length (zero stays zero), average over clicks. For
each early block subtract the mean of its -17 and +17 s vectors from
its unshifted vector. Fit the mean contrast through the population
covariance plus 0.1 times its mean diagonal on the diagonal. Normalize
the resulting weight to unit variance under that regularized matrix.
No fit or tuning on late blocks.

On each late window compare dot products with that weight. One point
if listed wins, half on equality. Average both directions per pair,
then equally across pairs within tag, tags within date and dates.
Compute shifted scores at -17 and +17 s on the same windows, then
average those scores. Use the same rule on the magnetometer (M) as
a comparison. M shares the mount and is not an independent replicate.
Give directional win/tie/loss totals, examples by late block index
(one-based) and daily scores. For subset summaries drop empty tags
and dates and give coverage.

Primary = accelerometer (A), three sections. Require at least 100
pairs total across at least six dates, with at least five pairs per
included tag (omit smaller tags). With less support report inconclusive.
Use T-2648's margins. Require at least 55% correct and at least five
percentage points above shifted, overall and after omitting each date.
Require positive lift over shifted on at least three quarters of dates.
Also require positive lift with a single rescaling and when averaging
12-13 May 2016 as one date. Report the fraction of all date sign flips
of the primary lifts with mean at least the observed mean, descriptive
under exchangeability. Show the range on date deletion including
10 April 2015 (possible slip on 100b). No tuning or rescue by subsets.

## What could this study detect?

Before reading A or M, run the same calibration and scoring on a
synthetic three-axis record per tag. Use NumPy default_rng(28122026 +
zero-based tag index in T-2648 order), standard normal samples in
row-major order, three axes, ceil((wear end + 50) * rate) rows.
Use this noise alone, then add a pulse of 0.5 to the first raw axis
at every early and late block click, split linearly between its two
bracketing samples. Use the same noise. This tests the implementation
at one arbitrary signal level. It does not estimate biological power.
Require absolute null lift below five points and planted accuracy at
least 55% with at least five points lift overall. If this control or
coverage fails, the result is inconclusive. Otherwise a missed primary
requirement retires this fixed discriminator. Passing supports timing
information beyond the three averages on these records. It cannot
establish individual click detection, the caller, a listener response
or whether the tag or whale moved.

Run with Python 3.12, NumPy 2.2.6, SciPy 1.15.3, one BLAS thread.
First `python -I experiments/matched-search-rhythm/run.py clall.txt --control`,
then `python -I experiments/matched-search-rhythm/run.py clall.txt S06`.
Independently reconstruct pair counts and the main scores before review.

## After scoring - 28 December 2026

The main comparison gave 62.54% against 51.71% shifted and one
rescaling gave 66.55% against 49.57%. Both substitutes still stretch
gaps. Could rescaling or changing the precision of the listed times
make them easier to reject?

On the same pairs add one descriptive accelerometer check. Translate
each entire donor train by the difference between the two endpoint
midpoints, rounded to the nearest whole second (NumPy rint, ties to
even). No stretching or separate shifts of individual marks. Keep all
47 donor gaps and the subsecond positions. Use the same template, two
directions, shifts and aggregation. Check that the donor and receiving
midpoints differ by at most half a second and no gap changes by more
than 1e-9 s. This relaxes the endpoint and section constraints. It
tests whether rescaling is necessary for a preference, without changing
the primary decision or isolating a single cause.
