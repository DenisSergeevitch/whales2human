# Will two or three profiles predict the other recorder?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[The disjoint-click test](https://github.com/DenisSergeevitch/whales2human/pull/3302)
could not resolve a third source on 31 March 2015. On the same two
conversations, can a third level learned without the current series
improve prediction of its other-tag IPI in **both directions** beyond
two levels and a continuous offset? This tests recurrence, not just a
fit to the current values. [#747](https://github.com/DenisSergeevitch/whales2human/pull/747)
warns that separation can be bout-specific. [#3308](https://github.com/DenisSergeevitch/whales2human/pull/3308)
transfers profiles between landers on different material.

Every measurement here was available to us in earlier analyses. We know
the medians, overlaps, lags, disagreement and disjoint-click results of
[#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
and #3302. This plan precedes the new prediction scores. One spent
recording date. Blocks measure within-bout stability, not independent
encounters. No progress claim. No individual names, caller tracking
ground truth, behavioral prediction, listener or silence inference.
Different whales may share IPIs and a moving whale may have several.
The prediction is of a masked measurement of an already matched sound,
conditional on its existence. The main competitor is continuous
covariation of the same click between recorders.

## Views

Rebuild [#3302's inputs](https://github.com/weals-theater/whales2human/blob/7d46b48b4c5aed122b003bf6d005efe2fb375c4a/experiments/disjoint-clicks/README.md)
from Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
at 986269cf39559b823b2d07670f07982158bcd7b7. Header line 1.
Use S19A links between sw090a and sw090b with both endpoints unique
within this pair of tags. Require matching Tag, REC and Bout to
2092/2377 or 2173/2460 respectively. These positions and next three
on each tag form the two focus windows. The candidate is 2184/2471.
Order all links per bout by TsTo on a then line. Assign zero-based
rank r of n to quarter floor(4r/n) before exclusions.

From TsTo in seconds add successive positive finite ICIs until the first
invalid or missing gap or nClicks. Mark start and end as the first and
last original times. Match by time relative to own first click within
1 ms inclusive, unique both ways. Then drop the pair if either mark
lies within 1 ms inclusive of another series on its recorder (all rows
of the tag). Only timing determines this mask, with no absolute clock
assumption. Round finite IPIs above 2.72 ms other than 65535 to the
nearest 1/120 ms tick, half up. For each series, separately on each
view take the median of at least three valid aligned IPIs. Require both
medians to score a link. No screen for agreement between measurements.
No supplied speaker, type, identity or focal flags. No claim that a
tag was attached, that every series was pure or that echoes are absent.

## Fit and predict

For a completed test series, hide the response recorder's IPIs. Use as
training only eligible links in the same bout whose original last clicks
precede the test series' original first click strictly on **both** tags.
Recompute for each link. Fit each direction separately. Sort training
rows by predictor median x then line on a. For k=1,2,3 cut this list
into k consecutive groups with at least three series each and no cut
between equal x. Choose the minimum sum of absolute deviations from
within-group x medians, breaking ties by lexicographically earliest
cut positions. A group's two centers are the x and y medians of its
training rows. On test, pick the closest x center (lower on ties) and
predict its y center. Rank labels from low to high in x, local to each
fit. No fitting or assignment sees the current y. Baselines: raw x,
x plus median training y minus x (median of paired differences), last
eligible training y in onset order, and k=1. Report an abstention if
training is inadequate. Use only test rows where k=3 is feasible in
both directions for all comparisons. Report coverage, also for the
disputed calls. No replacement of an abstention by later observations.

For each bout and direction separately, score mean absolute error per
series in ticks and give paired win/tie/loss counts for 3 vs 2. Report
quarter contributions, 2 vs 1, and the number assigned to the same
rank across views. Report predicted rank and signed or absolute error
for the two windows and 2184, plus distance to nearest assignment
boundary (midpoint of adjacent x centers). Report links assigned to
the middle in both directions. As a negative control, rotate the test
x by one scored row (use previous with wrap) within each quarter of
each bout keeping the fits frozen. Compare to unshifted on quarters
with at least two scored series. Temporal association can persist.

Count k=3 as visibly better within a bout only if it beats k=2, all
baselines and its own rotation on the respective common rows in both
directions, and beats k=2 in at least two quarters in each direction.
Apply the analogous rule to k=2 against baselines including k=1.
An unavailable comparison is inconclusive. Otherwise retire that
predictive preference where it fails. A third profile for 2184 also
needs a forward middle assignment in both directions, a strict error
improvement over k=2 on that row both ways and another joint middle
assignment in a different quarter. No count of animals follows.

## Stress tests and stopping rule

1. Delete each eligible series in turn from training and tests, keeping
   original quarter labels. Refit forward and report the full range of
   2 minus 3 mean errors and reversals by direction on the new common
   sets. Show 2185/2472 separately given prior anomalous readings.
2. For a full-bout map leave out each quarter in turn, training on
   eligible links entirely before or entirely after its full time span
   on both tags (strict inequalities, span uses all links of the block).
   Same methods and scores. Explicitly retrospective. Show how the
   views label the candidate and whether they agree. The last-y
   comparator here means the last training row, possibly in the future.
3. To break reuse of the exact same clicks, use the first, third etc.
   aligned clicks on a and second, fourth etc. on b, then swap parities.
   Count positions after time filtering but before IPI filtering.
   Allow two valid IPIs per half, no other change to the forward fits.
   Report coverage and 2 minus 3 differences. No new independent data.

All checks are descriptive, with no p-values or selection of favorable
variants. Check the primary scores separately and stop. The next
decisive evidence would require independently localized sources.
