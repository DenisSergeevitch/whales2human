# When a search click is overdue, what predicts the next one?

**Keep a count of how earlier delays ended on the same tag.** After
training on Dominica, adding that count to recent rhythm improved the
forecast on **25 of 34 recording dates** across four other regions.
The improvement held in each regional mean. A simple running fraction
beat the fitted model when each region counted equally.

**Retire the prediction about the other tag.** In a separate test on
879 delayed returns in Norway and the Azores, a click near the missing
beat saved only 0.00033 nats against a target of 0.001. The gain changed
sign on alternative clocks. The data record search clicks. We cannot
tell whether a missing mark means that a whale stopped clicking.

[T02](../current/shared-rhythm.md) · @khakhulin with OpenAI Codex ·
[PR #832](https://github.com/DenisSergeevitch/whales2human/pull/832) ·
[Plan before scoring](https://github.com/khakhulin/whales2human/blob/0da687986f4eab923b9f8299a055d6bcbd3108fb/experiments/missed-beat-plan.md) ·
[Decision history](../../experiments/missed-search-beat-plan.md) ·
[Reproduce](../../experiments/README.md#an-overdue-search-click)

## What was still in the future?

Imagine B has been clicking every half second. At 0.8 seconds since
its last mark we already know the usual beat has passed. Will B's
**next listed mark** arrive between 0.9 and 1.1 seconds? We give
the model a cue if tag A had a mark between 0.4 and 0.6 seconds.
A and B refer to records provisionally assigned to different wearers.

Use the median P of B's previous five intervals. Each must be
0.25–1.5 s and within 20% of P. At 1.6 P predict a next interval of
1.8–2.2 P, called a double below. Count a mark just after issue but
before 1.8 P as a miss. A's cue spans 0.8–1.2 P. Require at least
100 ms between the latest allowed A information and issue. The test
conditions on B being late and cannot tell us why it was late.

**[Review check](https://github.com/DenisSergeevitch/whales2human/pull/832#discussion_r5002030991).**
In the plan, t is the issue time. In the original code the local variable
`t` was B's last mark, now called `anchor` in the scorer and `last_b`
in the independent check. A's eligibility history, depth, counts, occupied
seconds and primary copy screen end there, at least 400 ms before issue.
The cue ends 0.4 P before issue, at least 100 ms. The list must extend
through issue minus 100 ms for coverage. The ±30 s copy check is a
retrospective sensitivity analysis only.

At the minimum P of 250 ms, a mark 300 ms after B is just admissible.
The new test changes A in the next 100 ms through issue while holding
coverage fixed. No predictive input changes. The two implementations now
check the bounds explicitly. Replaying against `9e8022e` changed zero
eligible targets and zero scores. All 106 private detail files matched
byte for byte, including the 879 transfer decisions. No rule changed.

The immediate timing test in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
excluded long gaps and found copies of whole trains in both lists.
[#775](https://github.com/DenisSergeevitch/whales2human/pull/775)
and [#799](https://github.com/DenisSergeevitch/whales2human/pull/799)
forecast over blocks of time. Here the unit is one already overdue
mark. This differs from our [coda timing test](https://github.com/DenisSergeevitch/whales2human/pull/564).

## Did the second record help?

Use [Marques et al., S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
The six Dominica dates each get a fit from the other five. Fit on all
six for the five dates outside Dominica, together called transfer.
Earlier studies used these deployments. The first three Norway dates
extend #429's sample. All paired conclusions are exploratory.

Average log loss per target in nats, lower is better. Split the weight
between eligible partners of one target, then average dates equally.
Both directions stay together. All models in a column face the same
targets. Each new fit uses only training rows for scaling and coefficients.

| Information available | Dominica, 288 doubles in 2,150 | Transfer, 44 in 879 |
| --- | ---: | ---: |
| Training fraction | .391564 | .223974 |
| B's pace, activity and motion | .434966 | .212582 |
| Both histories, including projected A beat | .441022 | .204234 |
| Both plus A cue ten seconds earlier | .441614 | .204520 |
| Both plus current A cue | .440968 | .203902 |
| B with seconds occupied instead of clicks counted | .380051 | .205994 |
| Also include B's previous fraction of doubles | .368821 | .180230 |
| Both histories with occupied seconds and B's fraction | .373712 | .176810 |
| Updated plus earlier cue | .374097 | .176829 |
| Updated plus current cue | .373342 | .176852 |

The original forecast saw 19 doubles in 357 cases with a cue and
25 in 522 without one outside Dominica. On 215 in the Azores the cue
raised the estimated probability from .1461 to .1500 for a double
at S429C row ID 7440261. It also raised it from .1751 to .1811 at
7453924, where the next mark missed the band.

| Deployment | Doubles / targets | Saved by A cue | Saved by A cue after updating B |
| --- | ---: | ---: | ---: |
| Dominica 2014 119 | 13 / 194 | −.002819 | −.002630 |
| 2015 061 | 54 / 251 | +.001883 | +.002311 |
| 2015 078 | 134 / 917 | −.000250 | −.000338 |
| 2015 090 | 29 / 325 | +.000621 | +.000750 |
| 2015 091 | 20 / 263 | −.001048 | −.000746 |
| 2018 140 | 38 / 200 | +.001933 | +.002875 |
| Norway 2005 199 | 0 / 34 | +.001704 | +.000879 |
| 2017 182 | 11 / 143 | −.000502 | −.000152 |
| 2017 186 | 9 / 158 | +.000847 | +.000608 |
| 2019 241 | 20 / 426 | +.000878 | +.001035 |
| Azores 2021 215 | 4 / 118 | −.001272 | −.002579 |

- The original cue coefficient was positive. Mean savings over both
  histories were .000053 in development and .000331 on transfer.
  Flipping the signs of whole dates gave at least as much in 32/64
  and 10/32 configurations. These describe sensitivity under sign
  symmetry. Repeated animals and overlapping fits limit inference.
  Leaving out one transfer date gave −.000012 to +.000732. The largest
  gain came on the only date with **no doubles**.
- Keeping likely copies saved .000874 on transfer. Screening even
  30 s ahead saved .000365. Using the alternative clocks gave −.000121.
  Allowing one extra second of travel gave −.000393. Each sensitivity
  reruns eligibility. No version clears .001.
- The updated cue lost .000042 per transfer target against both
  histories. Its sign changes with weighting. Pooling targets instead
  gives .199146 versus .198872, a saving of .000274. Adding all of A's
  history and cue together beat updated B alone by .003378 on transfer,
  but lost on every development date. The available evidence leaves
  a shared dive phase, common prey and marking practices in play.

## A better comparison from B alone

The first model counted clicks over 30 s. A rapid series can dominate
the count. On 140 some B counts exceeded four times the development
maximum outside that date. Counting occupied seconds instead lowered
B loss on 140 from .804 to .492. We recorded that change and the next
one [after Dominica and before transfer](https://github.com/khakhulin/whales2human/commit/ffd650fb77b85151ba53f56c62d2bef87e0563ad).

For each tag count earlier completed delays following regular clicks,
even when no partner qualifies. If k of n ended on beat two, use
**(k + 1) / (n + 6)** directly or add its log odds as a predictor.
The current gap cannot enter that count. On transfer, occupied seconds
saved .00659 and adding the history saved another .02576. The latter
helped on four dates, with savings of .01957–.03341 dropping any
single date. Using the partner's history fraction in place of B's
raised loss on **all five** dates. Removing B's depth and vertical
speed lowered loss to .17420. A motion feature needs to earn its place.

### A separate check in four regions

[After the paired test](https://github.com/khakhulin/whales2human/commit/81612e42a3d1dcc75f4e4150acb597cee10e846f)
we froze a test of B alone. Use the first tag in alphabetical order
per deployment date in the four remaining regions of the source list.
There were 589,342 distinct marks, 441,224 with stable preceding gaps
and 4,242 completed delays, including 421 doubles. No delay failed
depth availability. Keep the Dominica fits unchanged. These recordings
were separate from model development but share the release and
processing. They supply **no paired listener evidence**.

| Region | Doubles / decisions | Dates improved | Rhythm | Add previous fraction | Fraction alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| Delaware | 6 / 480 | 5 / 5 | .19576 | .10530 | .07951 |
| Gulf of Mexico | 377 / 3,257 | 12 / 20 | .26468 | .24578 | .27244 |
| Kaikōura | 21 / 254 | 4 / 5 | .32754 | .31675 | .28181 |
| Mediterranean | 17 / 251 | 4 / 4 | .23869 | .18842 | .18286 |
| Equal regions, equal dates within region | 421 / 4,242 | 25 / 34 | .25666 | .21406 | .20415 |
| Equal dates across the archive | | | .26073 | .22881 | .23491 |
| All decisions pooled | | | .31026 | .28851 | .30276 |

Adding previous history cut loss by **16.6%** in the planned regional
comparison and beat the training fraction (.24435). Removing any region
saved .02665–.05321 nats. Before 20 delays it saved .02615, afterwards
.05759 on the 33 dates still contributing. Dropping the seven dates
without doubles left .27067 versus .23671. The Gulf supplies 77% of
decisions. Equal dates and pooling change which model wins. We failed
the separate requirement to beat the direct fraction with equal regions.

**What can the simplest rule actually learn?** After scoring, we
checked its total loss. Each double multiplies the assigned probability
by the next numerator from 1, each other outcome by the next from 5,
with denominators starting at 6. Thus any order with k doubles among
n delays has probability

`k! × (n − k + 4)! × 5! / (4! × (n + 5)!)`.

Reversing each sequence changed total log loss by less than 1e−10.
Individual forecasts do change. The aggregate score can reward
learning each record's event rate without any sensitivity to the
order of outcomes. This identity applies to complete sequences in
the four-region test. The paired test skips some delays.

## Do both devices even show the gap?

This separate retrospective check hides the interior on A. Match
four consecutive marks ending at the left edge and four starting
at the right edge on B to corresponding flanks on A. Require a
unique match, outer intervals of 0.2–2 s agreeing within 2 ms,
both edge delays within 5 s of nominal and changing by at most
5 ms. The gap's interior plays no role in selection.

Of 1,280 directed comparisons of double gaps (762 B gaps before
trying several partners), 13 matched. Moving A by either 120 s gave
zero. Two empty gaps matched both ways. Counting each once leaves
**11 distinct comparisons**. Eight showed one A mark within 0.2 P
of the midpoint, one near the first quarter, none near the third
and two were empty on both. All five Norway matches came from 241
and had a central mark. Removing that date leaves three of six.
The linked fraction is too small to estimate how many gaps in general
are missing detections.

For example, at B row ID 5349628 the two A edges enclose one central
mark. At 2202281 they enclose none. At 2586002 the extra mark is early.
These are consistent with differences in annotation, echoes, a third
source or accidental links. Even an exact match cannot assign a whale.
The two devices on one whale yielded zero matches from 14 candidates.
The flanking check therefore lacks a successful same-animal control.
The **earlier** shared-train screen, in contrast, removed all 147 of
that animal's otherwise eligible forecast cases. Keeping them would
have given a small apparent cue gain (.158517 to .158064).

## Accounting and limits

- The 11 dates cover 25 tags in 18 possible pairs. Try each direction.
  The table counts records once per prospective partner. A qualifying
  B decision gets total weight one. We use distinct timestamps, first
  row on ties. The 8,086 duplicate timestamps on 186b were removed.
  The extra four regions lost 65 duplicate timestamps. Every
  duplicate agreed on depth. The estimates concern the listed marks.
  Click detection, individual behavior and device differences may
  all affect the rate.
- Require a regular A train by B's last mark, with its latest click
  no more than 1.5 A periods old. Require A's record to extend through
  the information cutoff and B to have a later timestamp. The check
  for shared trains uses four consecutive intervals agreeing to 2 ms,
  first marks within 5 s, both runs entirely within the preceding
  30 s at last B. A longer sensitivity uses ±30 s. Neither defines
  independent sources. A missing annotation cannot establish silence.
- The history models use five gaps relative to their median, that
  median and their relative scatter, 30 s activity, depth and
  vertical speed. The joint fit adds A history, depth difference, A
  phase, whether A is due in the cue band and its presence one period
  before last B. The penalty is five times the sum of squared
  standardized slopes. The intercept is free. The [plan](../../experiments/missed-search-beat-plan.md)
  gives exact timing, weighting, thresholds and changes.

| Directed records | Dominica | Other paired dates |
| --- | ---: | ---: |
| Distinct B marks over possible partners | 868,276 | 833,921 |
| Exclude insufficient or irregular history | 237,582 | 475,005 |
| No following mark | 17 | 8 |
| Next mark already recorded | 622,168 | 355,443 |
| No qualifying A history | 5,823 | 2,452 |
| Missing depth or A boundary | 0 | 0 |
| Earlier shared train | 81 | 134 |
| Scored directions | 2,605 | 879 |
| Distinct B decisions | 2,150 | 879 |

Use [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
clock estimates, [#505](https://github.com/DenisSergeevitch/whales2human/pull/505)
for 241 and the [recording origins from T-119](buzz-peaks.md#which-buzzes-were-actually-in-the-past)
for 199, 182 and 186. For the last three, compare depths in S429C with
[Isojunno and Miller's buzz summaries](../../SOURCES.md#s101b-buzz-tables).
Of 1,282 intervals, 991 supported averaging listed depths both on time
and shifted by ±60 s. On all seven tags the nominal median absolute
error was smaller, ranging from 0.46 to 10.88 m. Among 421 covered
device swaps the nominal median was also lower per device. The same
recordings underlie these products. They do not resolve subsecond
timing. The alternative uses attachment differences and 4230.11 s
for 241. [S164F](../../SOURCES.md#s164f-double-deployments) and
[#507](https://github.com/DenisSergeevitch/whales2human/pull/507)
identify 248 as a double attachment. Norwegian exposure periods
are included. The archive's own cue-rate study excludes exposed tags.

**Reconstruction.** A [second implementation](../../experiments/missed_search_beat_check.py)
read the original tables independently and matched all 3,846 paired
candidates including the control, all 13 flanking links and all
4,242 single-tag decisions. The largest absolute log-odds difference
was below 2 × 10⁻⁸. This checks the computation on the same records.

**Next test.** On synchronized, separately localized animals, verify
each apparent gap in continuous audio before scoring its return.
Compare A clicks physically available to B with similar clicks that
could only arrive later. Retain B's own prior gap rate in both fits.
