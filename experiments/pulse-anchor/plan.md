# Do timing and pulse spacing share a displaced mark?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory measurement study

## The distinguishing prediction

The same two exceptional sw090b series in
[#3321](https://github.com/DenisSergeevitch/whales2human/pull/3321)
contributed 91.8% of one direction's error. On these same observations,
a shift of the **beginning** of a measured interval by e, keeping its
other endpoint fixed, would move a timing mark by +e and the measured
spacing by −e. Picking a later second peak alone could change the
spacing without moving the time mark. If a shared first endpoint
dominates, adding the between-tag IPI contrast to the between-tag
arrival difference should make the latter locally smoother. The
opposite sign is a rival. A skipped intervening pulse with equal spacing
also predicts a twofold ratio. These are conditional models, not a
description of how the original annotation software works.

[#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717)
tried doubling one entire view of a transition. [#1958](https://github.com/DenisSergeevitch/whales2human/pull/1958)
studied one-view octave returns. Test cross-view **within-series**
co-variation here. [#3277](https://github.com/DenisSergeevitch/whales2human/pull/3277)
warns against inferring identity from a similar lag. A coupling would
challenge treating the two measurements as separate evidence. Failure
would rule out only a specific correction. No attribution, behavior,
hearing, silence, independent test set or progress claim.

## Sample and clocks

Use all S19A rows of [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
at 986269cf39559b823b2d07670f07982158bcd7b7 and the Assayag et al.
[table](../../SOURCES.md#s19a-retagged-deployment) at
aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. Same pinned inputs as
[#3302](https://github.com/weals-theater/whales2human/blob/7d46b48b4c5aed122b003bf6d005efe2fb375c4a/experiments/disjoint-clicks/README.md).
Header line 1. Dates by deployment: sw119 2014-04-29, sw078
2015-03-19, sw090 2015-03-31, sw091 2015-04-01 and sw133 2016-05-12.
All are previously studied. S01 duplicates them. Prior results include
the sw090 quartets, IPI outliers, paired lags and the alternating lag
at line 2184. No new coupling scores inspected before this plan.

Take links in given orientation, requiring each endpoint once within
its tag pair. Keep the three sw078 pairs on one date. Primary requires
equal nClicks, at least three, all earlier ICIs positive finite. Pair
by ordinal without using IPI or re-zeroing to a possibly faulty first
mark. Compute times in ms from TsTo plus cumulative ICIs (seconds).
Require max minus min of right minus left times <=10 ms over the whole
series. This deliberately allows a pulse-sized timing error. Omit a
position if either mark is within 1 ms inclusive of any other series
on the same tag over the deployment. Use both finite IPIs in [1,10]
ms (excludes 65535), rounded half up in 1/120 ms ticks. Keep only
triplets of consecutive original positions all passing. Count each
row link once even when it contains several triplets. No clock shift
or speed calibration, no timing claim outside a matched series.

## Local test

For each such triplet let d be time on right minus time on left, p be
IPI on right minus IPI on left, both in ms. For z=d or p define R(z)
as the middle value minus linear interpolation from its two neighbors,
using the mean of the two recorders' times as coordinate at each click.
A constant or linear drift drops out. Retrospective, after the third
mark. Score mean absolute R(d)+c R(p) (absolute value of the sum),
averaging first within link, then links within date, then dates equally.
Primary c=+1 vs c=0 and c=−1. Also compare +1 using all nonzero
cyclic shifts of the p list within that link, averaging over shifts.
Rotate among valid positions only, leaving holes, coordinates and
eligible centers fixed. Include rotations by a single place in either
direction. These controls keep the pulse values and their cyclic order.

Call a full first-endpoint correction supported here only with >=3 dates
having >=5 links each, lower error than all three rivals in the equal-date
mean and after each individual date deletion (include all dates with
at least one link), and improvement over zero on a majority of dates.
Otherwise retire it for this sample or mark coverage insufficient.

A secondary partial correction allows averaging of peaks or other
attenuation. Select c on the other dates from −1 to 1 in steps of .05,
minimizing equal-date error. Tie break by smaller absolute value then
smaller signed c, rounding scores to 12 decimal places in ms for ties.
Report coefficients, held-date errors vs zero and vs the same c on
all rotations, and held-date differences after removing each date from
the reported averages (no refit for the latter summary). Retain only as
a lead if all nonzero coefficients point the same way, >=3 are nonzero,
both comparisons win overall and in each deletion average, and more
than half of dates beat zero. No per-series selection of the sign.
Repeat all observed comparisons with timing range <=1 ms and with
both IPIs strictly above 2.72 ms (separately, latter on raw ms).
Repeat main analysis without the entire sw090 date and also requiring
one unique link per endpoint globally (not per pair). Show exclusions.

## Calibration and case audit

Synthetic sensitivity, conditional on the primary measured design.
Generate 2,000 panels. In each choose independently for every eligible
link a uniform cyclic rotation including zero of its valid p list
(Python Random seed 3321, in catalogue order). Keep d residuals and
timing masks fixed. Simulate R(d)* = R(d) − h R(rotated p) at h
0, 0.25, 0.5 and 1 on the same draws. Reapply both decision rules
including coefficient selection, averaging the controls over all
nonidentity rotations of the simulated p input. Report pass counts
and coefficient ranges. These are sensitivity scenarios conditional
on measured lags, not generative physics, calibrated error rates or
p-values. Check the primary observed scores independently.

For 2184/2471, 2185/2472 and 2187/2474 on 31 March report all available
positions, timing range and support on valid click pairs for matched
IPI (within 0.10 ms), a single skipped interval (larger divided by
two within 0.10 ms of smaller), and the looser #1958 ratio of 1.9 to
2.1 inclusive. Also report larger divided by three within 0.10 ms.
Use no divisor selected from the outcome to correct a record.
Report analogous click counts by date on eligible links. If a target
fails the primary coverage rule report it separately. As an accounting
check on #3321 rerun the fixed forward comparison on sw090's second
bout removing **both** extreme series from training and scoring, keeping
the original quarter assignments. Report the result beside the original,
including the common scored rows. This deletion was chosen after #3321.
Do not discard the observations from the primary analysis.

Stop the planned tests after these audits. Log any further diagnostic
separately with its rationale before computing it. Independent
waveforms and known direct arrivals are needed to distinguish a reused
mark from actual acoustic path effects.
