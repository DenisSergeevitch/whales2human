# Can timing distinguish a split click train from two apparent paths?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory instrument check

## Observation that could distinguish them

In [#2686](../../discoveries/who-clicks.md) two apparent whale
directions in the same minute could actually share a path. See
[@mussolene's example](https://github.com/DenisSergeevitch/whales2human/pull/2686#issuecomment-8046214564)
and @gulldan's [delay check](../who-clicks/split.py).
When two arrivals from each click compete, different clicks of
one train may survive under different directions. The two lists
then have few marks close together **even outside** the shortest
interval suppressed by the detector. Two independent sources may
have similar pacing and even similar spacing inside clicks (IPI),
yet have many close approaches between their trains.

Use one hydrophone for a timing score and compare against a label
from delay agreements across the array. Ask specifically about the
hard cases with IPI difference <0.10 ms. Earlier work checked
co-occurring directions and repeated intervals. [#3288](https://github.com/DenisSergeevitch/whales2human/pull/3288)
and [#3291](https://github.com/DenisSergeevitch/whales2human/pull/3291)
tested cross-site matches of the same clicks. We test *different*
clicks in two trains within a site. [#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
illustrates why counting lag paths alone cannot count individuals.

## Sample and known information

Use only [#2686's derived tables](https://github.com/DenisSergeevitch/whales2human/tree/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/experiments/who-clicks)
from Jörg Rychen et al., [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
northern Norway hunting trains, not Dominica codas. These are used
nights. Known prior results include 54 same-path candidates (51
within 0.10 ms), 1,541 different candidates (354 within 0.10),
84 ambiguous (74 within 0.10) on the full clear four-receiver
subset of [split.txt](../who-clicks/split.txt). Prior metadata check
found timing exports for 2,778 of 14,632 train keys. They come from
participants in tests 1 and 2 of #2686 and can depend on later minutes.
Timing availability by class and scores have not been inspected.
This is conditional on the selection and earlier direction fitting,
after a complete minute. No live prediction, silent intervals, hearing,
behavioral test, physiological minimum, identities, unused nights or
progress claim.

* Use voices.csv.gz with delays.csv.gz in matching order. First data
  row 2. Group by site and time, a UTC minute midpoint. A night starts
  on day (int(time)+14400)//86400−1 since 1970. Both sites together,
  20:00–04:00 UTC, nights starting 21 Nov through 15 Dec 2023 and
  29 Dec 2023 through 10 Jan 2024. No development files.
* Every unordered same-site same-minute pair with both share <.30,
  quality >=2 and voice >5.75 ms. Sort by source line. For each
  common receiver take its signed delay difference. At least four
  common receivers required. Take the greatest number of differences
  inside any closed 1.50 ms window, using exact hundredths. Label
  >=4 as similar paths (+), <=2 as separated (−), 3 unresolved.
  Report any changes from floating comparisons as in #2686.
  This is agreement of estimated paths on selected channels, never
  proof of one or two animals. The anchor has a fitted delay of zero.
* For each train require a unique (time, site, way) in voices and
  a unique corresponding hydrophone A1 on site A or B1 on site B
  in decisive-A.csv.gz or decisive-B.csv.gz respectively. Parse clicks
  as integer tenths of a millisecond from corrected minute start.
  Use no other channels for the timing feature. Require agreement
  of the saved length and strict order. Count missing and ambiguous
  links and dates. Require at least two ten-second blocks containing
  at least two clicks of each train. Exclude times outside [0,60 s).
  No evidence about non-exported trains follows.

## Timing score

Take each of six half-open 10 s blocks separately, origin 0 s.
Use **all** within-block cross-train pairs in these six blocks. With
times on a 10 s circle, count pairs with shorter circular distance
from 60 to 250 ms inclusive. Call the total C. The guard leaves
space above the nominal 30 ms detector competition zone. Per-train
selection already limits gaps below 300 ms. Count again for each
of the 100,000 cyclic offsets of train two at 0.1 ms steps, using
the same offset in every block. Include identity. Define the score

    S = (number with larger C + half the number tied) / 100000.

Large S predicts (+). Circular edges create artificial neighbors,
but ensure exactly preserved counts and circular gaps per block.
This score describes a rank across phases, not an exchangeable p-value.
No lag, position, IPI, direction or label enters the score.

Compare the negative absolute IPI difference, negative sum of click
counts and negative absolute median gap difference from the two printed
gap columns as competing predictors of (+). For the latter two also
report the opposite sign. Opposite sign equals 1 minus AUC.

## Scoring and limits

Primary condition is clear IPI difference strictly below 0.10 ms,
in printed thousandths. Also report all gaps and the complementary
>=0.10 subset. Within each site and night containing both classes
take the fraction of all (+,−) comparisons with a higher score on
(+), counting half for ties (AUC). Do not remove pairs which share
a training row. Average sites equally within night then nights equally.
Give per-night values. Also give pooled AUC and means by class, with
no decision on those summaries. Draw 20,000 bootstrap samples of n
whole qualifying nights with replacement using Python Random 3335
in sorted order, n calls to randrange(n) per sample, no reset between
draws. Give sorted means at zero-based indices 499 and 19500. Report
the range omitting one night at a time. These checks cannot remove
dependencies across nights.

Keep timing as a lead only with at least 10 examples per class on
matched site-nights across >=4 qualifying nights, mean AUC >=.70,
strictly above .50 after every night deletion and at the lower
bootstrap endpoint, and strictly higher mean AUC than smaller
IPI difference and either sign of both density and gap controls.
Otherwise retire this preference or report insufficient comparison
support. No fallback using unmatched nights. For one-sided panels
report distributions as coverage diagnostics only.

Recompute separately, no tuning:
1. Use one 60 s circle with every shift at 0.1 ms, keeping the
   original exposure screen.
2. In the six-circle version discard every phase with any within-block
   circular cross distance <30 ms. Abstain if identity fails or fewer
   than 1,000 phases remain. A strict screen is a sensitivity, since
   the real detector runs per block before refinement and correction.
3. Instead use ordinary distances in the original minute with no
   block boundaries, comparing contact counts at zero and after every
   nonzero whole translation in [−2,+2] seconds in 1 ms steps, no wrap.
   Include zero in ranks. Count contacts only around train-one marks
   in [2.25,57.75) s. Require at least five such marks. Reverse roles
   and average the two scores, requiring both.
4. Recompute the delay label omitting the timing hydrophone, still
   requiring four common channels.
5. Restrict both printed median interclick gaps to within 10% of
   each other (larger <= 1.1 times smaller).
For each report qualifying counts and AUC, not new decisions.
Show the 10 highest ranked separated and 10 lowest ranked similar
cases from the primary panel by voices lines, breaking ties by
smaller line numbers. Cross-check the full calculation independently
by recomputing the rank from the original click lists.

## Are close approaches identifiable in principle?

Two streams 1.2 s apart internally, offset by .6 s, are identical
as marked times to one stream at .6 s alternately split. Exhibit
this case for one minute beginning at .1 and .7 s. Neither the
timing rule nor any function of the identical lists can resolve it.

Synthetic calibration, conditional on the archived timing patterns.
Use every unique exported anchor train that passes the same share,
quality and voice screens, has >=36 clicks in [0,60 s) and no mark
outside. In original voices line order, construct a positive control
by alternating its successive marks into two disjoint lists, starting
with the first, and a second control splitting by independent fair
coins. For the latter use Python Random 33351, one randrange(2)
per mark for 32 replicates per train, in train then replicate order.
Require each list separately to have at least 15 marks, fewer than
10% of gaps strictly below 300 ms and a median gap strictly between
350 and 2,500 ms, plus the usual two-block exposure. Count all
attempts and exclusions. For each successful split make a placebo
by rotating the second list in every 10 s block by the same offset,
uniform on 0 to 99,999 tenths of ms, using a separate Random 33352
with one draw per successful split, alternating first then random
replicates within train. This placebo preserves the original counts
per block, so no second screen after rotating. Compare the two S
scores, half for ties. For each kind of split average within train,
then within night then over nights. Report the fraction with S >= .90
in each arm in the same order. The placebo neither simulates animals
nor reproduces the full extraction process. A single arrival stream
can serve as a counterexample to inferring two individuals. Even
great synthetic recovery cannot substitute for real path agreements.

Stop after the specified checks. Preserve every abstention. Further
work would need a new question and protocol.
