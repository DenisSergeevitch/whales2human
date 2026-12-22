# T02 · Whose typical pace helps?

@Nafarion with OpenAI Codex · [#1267](https://github.com/DenisSergeevitch/whales2human/pull/1267)
· [Parent](shared-rhythm.md) · [First plan](https://github.com/Nafarion/whales2human/blob/c169a73a70d1005e6f7db97ec5faa267e4638439/experiments/typical-pace/plan.md)
· [Replay and outputs](../../experiments/README.md#typical-pace)

**A halfway adjustment predicted the next start well, but shuffling
the periods gave nearly as many returns toward center.** Separate
records of clicks within series favored individual history. That
advantage reversed across years when the two references came from
the same day. Keep personal stability open. Retire the attraction
and same-unit rules tested here.

## H1 · Is there an extra pull after an extreme?

In [#1260](https://github.com/DenisSergeevitch/whales2human/pull/1260)
a typical period helped forecast both returns after a gap. Here use
only a single local role's successive starts. Take each development
date's median period and use the median across other dates as center.
At a start following a period at least 20% off center, predict the
next period halfway between the last one and center. All timing
features are known at issue conditional on the supplied label.
Scoring requires a bounded next period and a run long enough to
shuffle. This is a selected retrospective sample.

Of 2,280 consecutive links in [S01](../../SOURCES.md#s01-dominica-dialogues),
350 fell outside 1.5–8 s and two had ambiguity or overlap. Break
there. All 1,928 valid periods contribute to daily medians. Drop 251
links in runs shorter than three periods from scoring, leaving 244
runs. The next period moved closer in 343/477 extreme cases.
The control tries each other position in that run as successor,
including the actual one. A randomly chosen period can be closer
simply because we selected an extreme. Equal weight per date gives
77.77% vs 76.86%, below the required five-point excess. Pooled
counts and date averages have different weights.

| View | Cases | Closer % | Shuffled % | Halfway / repeat / center error, ms |
| --- | ---: | ---: | ---: | --- |
| 2014-04-16 106a | 11 | 90.9 | 86.5 | 660 / 1263 / 940 |
| 2014-04-24 114b | 3 | 66.7 | 66.7 | 384 / 302 / 969 |
| 2014-04-29 119b | 5 | 100 | 88.6 | 306 / 244 / 856 |
| 2015-03-02 061b | 279 | 71.3 | 73.7 | 1042 / 1296 / 1152 |
| 2015-03-19 078a | 42 | 71.4 | 70.5 | 933 / 1084 / 1184 |
| 2015-03-26 085a | 92 | 68.5 | 74.8 | 949 / 1131 / 1183 |
| 2015-03-31 090a | 45 | 75.6 | 77.2 | 715 / 1012 / 1038 |
| S01 equal dates | 477 | 77.8 | 76.9 | 713 / 905 / 1046 |
| 2016-04-12 103a | 12 | 91.7 | 86.2 | 675 / 1231 / 685 |
| 2018-05-20 140a+b | 53 | 73.6 | 79.1 | 859 / 1131 / 972 |
| 2018-05-23 143a | 12 | 75.0 | 82.6 | 1237 / 1874 / 962 |

On S01 the 192 ms gain over repetition exceeded 100 ms, yet the
shuffle gave 301 ms gain. Dropping one date and refitting gave
112–241 ms gain and −2.29 to +2.35 points over shuffled returns.
Dropping both FORK dates gave 233 ms and +3.15 points. Fast and slow
periods gave +0.94 and −0.38 points. In sw061b001_124 rows 6–8,
3,266 ms was already short relative to 4,374 ms. The next period
was 3,069 ms, farther away. Halfway missed by 751 ms vs 197 repeating.

[After scoring](../../experiments/typical-pace/plan.md#challenges-after-primary-scoring)
we required a move away from center and excluded both defining
intervals from the shuffle. This removed 89 cases without history
and 120 without that change. Following speedups, 101/148 moved back
(73.03% vs 77.20% by date). Following slowdowns, 106/120 did
(90.79% vs 81.36%). The slowdown excess ranged from 2.44 to 11.79
points dropping a date. It disappeared on the previously seen later
panels, 6/7 on 103a (85.71% vs 88.49%) and 21/23 in May (88.73% vs
88.84%). No new threshold or claim.

## H2 and H3 · Same clock, very few repeat visits

In [S19A](../../SOURCES.md#s19a-retagged-deployment), compare the
median focal start interval on each day with that predicted by the
other day or the median of date medians outside the focal unit.
Among five usable development tags only FORK (5151, unit U) repeats.
Its medians were 4.505 and 4.570 s on March 19 and 26. Cross-day
error was 65 ms vs 258 and 323 ms outside. Only unit A provided
different wearers on separate dates (5720 and 5586). Same-unit error
was 378 ms both ways vs 6 and 383 ms outside. Both directions reuse
one comparison. **Neither direct test has enough independent examples**
for the planned five individuals or three units.

## Separate clock · Clicks within a series

The historical catalogue lacks start times. For each series divide
the sum of the click intervals by their number. Predict the median
for a caller, date and type. Unlike [#1195](individual-repeat.md)
and [#1201](../failed/id-verification.md), the target is absolute
spacing within type. This conditions on completed labels and cannot
establish an individual tempo between series.

Hold the entire target date out. For each donor use the median
across dates, then median across donors per unit. H2 compares
self with other members of the same unit. H3 excludes self and
compares unit mates with the median of other units in the same
clan. Require both options. Average absolute errors within date then
across dates. Only three Dominica units (F, J, U) contributed.

| Test | Targets / dates | Matched source error | Comparison error |
| --- | ---: | ---: | ---: |
| H2 personal, 12 callers | 79 / 32 | 29.20 ms | 39.47 ms |
| Earlier dates only | 54 / 26 | 38.22 | 45.00 |
| Other years only | 70 / 31 | 32.07 | 36.39 |
| H3 home unit, 13 callers | 81 / 32 | 39.93 | 32.13 |
| Earlier dates only | 51 / 19 | 35.90 | 30.02 |
| Other years only | 80 / 32 | 37.08 | 31.41 |
| H3 Hellenic probable unit, 10 units | 374 / 34 | 34.94 | 25.99 |
| Hellenic other years | 299 / 26 | 23.87 | 19.75 |

H2 cleared the planned 2 ms and favored self on 20/32 dates.
Removing a date and rebuilding all references left 6.25–12.51 ms
gain, removing a target caller 6.37–10.86 and a unit 4.44–14.09.
For 1+1+3 the gain was 15.61 ms vs just 0.76 for 5R1. One miss was
caller 5560 on 2005-01-23. Its 1+1+3 median was 265.7 ms, closer
to peers (262.2) than self on other dates (300.3).

**Challenge using the same recording day for both donors.** In the
post-score comparison of single reference days, personal error was
35.88 vs 40.70 ms. Requiring both callers on that reference date
reduced the gain to 1.62 ms (47.67 vs 49.29, 61 targets on 29 dates).
Using earlier matched days gave 0.81 ms. Matched days from different
years reversed the sign (46.92 vs 44.93, 54 targets on 29 dates).
Removing F, J or U left 0.56–2.75 ms in the all-year matched test.
Only 49 of 81 cells could exchange labels within day, unit and type.
Shuffling reference labels 999 times left a median 4.45 ms of
apparent advantage, range −2.31 to 12.23. Age, recording context
and uneven availability remain credible alternatives.

H3 lost on Dominica by 4.17–10.14 ms after any date deletion and
0.34–14.31 after removing one unit. Sampling a single reference per
side still lost 41.38 vs 39.12 ms. Pooling types gave a 20.88 ms
home advantage (personal gain 12.29), compatible with different
repertoires. Within 1+1+3 the unit lost by 11.97 ms and in 5R1
gained 0.26. The Hellenic comparison also lost after any date
deletion (6.61–11.57 ms). It uses probable units with no individual
IDs. No conclusion about absence of dialects follows.

## Inputs, limits and next test

* [Sharma et al., Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
  supplied S01. Gero and DSWP collected and annotated the calls.
  Use 103 dialogue excerpts on the seven development dates above.
  Exclude the six spent dates and multiple views. The separate
  2005–10 catalogue follows [#1195](../../experiments/individual_repeat.py).
  Of 4,388 rows, 2,443 met the two type, five-click and positive-gap
  filters. Exclude four duplicate rows, 1,549 unknown and 55 outside
  the ID list. The 835 remaining calls give 81 cells.
* [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  supplies 103a for H1. For H2/H3 use the reannotated focal label
  on five S01 dates only. Remove whole [conflict dates](../../experiments/translator/README.md)
  119 and 090, three incomplete excerpts as in #1260 and collapse
  zero gaps. Of 633 focal links 545 fit the bounds. Never pool views.
  [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
  supplies 17 May sheets after eight blank-role and two disputed
  exclusions per [#272](../failed/duet-history.md). Role zero can
  group callers. Use S01 training only on later dates.
* [Hersh et al., S782M](../../SOURCES.md#s782m-mediterranean-dialects)
  and the Hellenic survey team supplied the Mediterranean check.
  Of 5,291 analyzed codas, 2,195 had eligible Hellenic labels after
  excluding compound and unknown labels per [#856](../failed/hellenic-substitute.md).
  Match type and click count. The 503 cells include 129 lacking
  a matched comparison. These derived Mediterranean summaries are
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

See the replay for versions. The other tables have unclear separate
redistribution terms. No source rows are distributed. Assignment,
echoes, receiver effects and missed marks remain unresolved. Date
ranges are sensitivity checks on reused observations. Seek new
continuous, independently localized recordings of several known
pairs within each of several units on the same days across years.
Compare equally sampled self, peer and outside histories before
the next start, matching activity and age.
