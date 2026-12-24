# Ten calls improve the label estimate for the same tagged whale and date

T-769 · [#769](https://github.com/DenisSergeevitch/whales2human/pull/769) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan b70c868](https://github.com/weals-theater/whales2human/commit/b70c868a99afd550d32f4d413b18ca2a6da23f1c) · [Replay](../../experiments/README.md#daily-first-label-mix) · [Independent code](../../experiments/dayvoice_check.py)

## What ten calls tell us

A sample from the same tagged whale and date reduces error relative
to a rate estimated in a different region. Much of the gain is also available from another
Dominica date. A stronger claim that the day itself is informative
remains fragile.

This was selected from a screen of 50 questions recorded before
those scores. The original Galápagos simulation gave a 35.50% error
reduction. Exact averaging gave 35.38%. Both were known before the
[transfer plan](../../experiments/dayvoice-plan.md). Here the target
is the proportion of first-click **a** labels in a separate random
sample of ten. [#676](https://github.com/DenisSergeevitch/whales2human/pull/676)
concerns unseen rhythmic types and [#745](https://github.com/DenisSergeevitch/whales2human/pull/745)
reconstructs an internal label in one call. The latter uses many of
these same records. These tests do not establish independent findings
about animal behavior.

## Dates and labels

Read the first letter of the automatic a/i string in
[Beguš S03](../../SOURCES.md#s03-galapagos-codas). On the first 12 dates
in 2023, ten have at least 20 eligible calls. The mean of their ten
daily a fractions, .316410, is the fixed baseline. Test it unchanged
on the last 11 dates and then on earlier recordings in a different
region, [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels),
Dominica 2014–16. These archives have disjoint dates and the same
field name. Equipment, filtering and automatic labels may differ.
Other projects have used these Dominica dates.

Of 1,375 S58B rows, six lack a complete join and twelve fail letter or
length checks. Coda numbers, durations within 1 ms, tag day and calendar
date use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).
Seven of 14 dates have multiple eligible recorders. Selecting the
recorder with most valid calls, with ties in ascending tag order, gives
1,126 calls. The 20-call minimum leaves 1,087 calls on 11 dates.
Selecting the last eligible tag alphabetically changes four dates.

## Score all splits

Let p be the full day's fraction, n its size, q the baseline and X
and Y the fractions in disjoint random tens. Both sample means have
variance V = p(1−p)(n−10)/(10(n−1)). Their covariance is
C = −p(1−p)/(n−1). Expected squared loss against Y is
(q−p)² + V for q alone and (q−p)²/4 + 1.25V − C for (q+X)/2.
These are averages over all splits, with no use of row order or
knowledge of p in the forecast. We also draw X from another eligible
test date, averaging equally over those dates. The independent code
enumerates both draws using exact hypergeometric probabilities.
It checks all 44 date-panel rows. Date weights are equal.

| Test | Dates | Calls | Baseline | With another date | With same date |
| --- | ---: | ---: | ---: | ---: | ---: |
| Galápagos | 11 | 333 | .060061 | .052104 | .038812 |
| Dominica | 11 | 1,087 | .190790 | .086270 | .066556 |
| Before 1 April 2015 | 7 | 906 | .198159 | .087666 | .068190 |
| From 1 April 2015 | 4 | 181 | .177893 | .083828 | .063698 |
| Alternate tag | 11 | 919 | .185215 | .091041 | .065197 |
| Dominica local calibration | 11 | 1,087 | .040850 | .049924 | .029072 |

The fixed-rate comparison passes the exploratory criteria. In
Dominica the 65.12% reduction holds on all 11 days. The absolute
gain .124233 has a 95% interval [.071800, .185179] from 10,000
paired date resamples conditional on the baselines. Single-date
omissions give .105500 to .133837. Error also declines on both
sides of 1 April 2015 and with the alternate tag.

**Plan verdict — advance the sampling estimator only.** We apply
the 5% margin, positive lower limit and date omissions to the
fixed-rate comparison, and require lower mean loss in the other
listed checks. The results above meet these conditions. A stricter
reading requiring a positive interval for every comparator would be
inconclusive. The intervals against other dates and after local
calibration include zero. Neither reading establishes a day effect.

## How much depends on the specific day?

Against a sample from another Dominica date, the same day wins on
only four dates. Its mean advantage .019714 has a date interval
[−.005053, .050126]. On 10 April 2015, using the same day costs
.043857 against .029923. On 24 April 2014 it costs .108794 against
.224765. Removing the two largest advantages, 24 April 2014 and
1 April 2015, **post hoc** while holding predictions fixed reverses
the comparison on the remaining nine dates (.057177 versus .055495).

With the mean of all other eligible Dominica days as q, the sample
reduces loss 28.83%, winning on six dates. The absolute gain .011779
has an interval [−.000294, .026399]. This calibration uses dates
on both sides of the one being estimated. Its interval treats the
fitted rates as fixed. The largest gain is against a poorly matched
regional reference. Independent local calibration and new days with
separately labelled clicks would better test any day-specific effect.
The letters may reflect the recording and annotation process. These
are unordered samples with no evidence about hearing or response.

## Same named wearer on a different date

**Post hoc, suggested and scored by the maintainer before this replay.**
The plan overlooked `focal` and `whale` in S58B `codamd.csv`. All 1,375
metadata rows are focal. Selecting one recorder per date therefore
also selects one tagged whale’s attributed calls. All 369 on
2 March 2015 are labelled ATWOOD. Nine retained dates give seven
distinct names. On 29 April 2014 and 12 April 2016 the name is blank.
We never match two blanks. Attribution comes from the table, without
independent acoustic verification.

Only FORK and JOCASTA have two retained dates each. Keep the fixed
Galápagos rate q and use the same donor formula, now with the named
wearer’s other date alone. For its fraction u and sample variance W,
the expected loss is ((q+u)/2−p)² + V + W/4, where W is the variance
of the ten-call mean. The same-date comparison keeps both samples
disjoint. We also verified the four scores by direct hypergeometric
enumeration.

| Wearer | Target date | Calls | Same date | Other date of same wearer |
| --- | --- | ---: | ---: | ---: |
| JOCASTA | 2014-04-24 | 27 | .108794 | .223357 |
| JOCASTA | 2016-05-12 | 31 | .058987 | .017303 |
| FORK | 2015-03-19 | 69 | .058039 | .039013 |
| FORK | 2015-03-26 | 194 | .073147 | .098259 |
| Equal date mean | | | .074742 | .094483 |

The same date wins twice in four directions, once per wearer.
The two directions for each wearer reuse the same two dates.
A difference between days cannot be separated from a difference
between animals in the full comparison.
