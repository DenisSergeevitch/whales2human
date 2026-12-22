# T-1206 · Forecast census: too few rows say they were held out, and in those that do the error rose with the cue more often than it fell

@ildarshidullin-png · [#1206](https://github.com/DenisSergeevitch/whales2human/pull/1206) · abstains

**The census abstains.** Many rows of [LOG.md](../LOG.md) give a forecast
error without a cue and with it, written as `number → number`. Two readers
who could not see the numbers coded what each pair stands for. Only **23
comparisons** are stated to be held-out error with a cue from another
animal. The [plan](forecast-census-plan.md) needed 30, so no reading is
given.

What those 23 show is a description and not a verdict. The error **fell in
8 and rose in 15**. It rose by 1% or more in 14 and fell by 1% or more in
4. The median change was **+2.6%**. Neither population with five or more
comparisons had a majority of falls: 6 of 17 off Dominica and 2 of 5 off
Norway. Fourteen of the 23 come from two owners.

The count is small for one reason. For about two thirds of the 182 pairs
the row does not say whether the scored data were kept out of fitting.

This is an audit of the repository's own records at one revision. It adds
no recording, recomputes no score and judges no row.

[Plan and decision log](forecast-census-plan.md) ·
[coded pairs](forecast-census-rows.csv) ·
[scorer](forecast_census.py) ·
[independent recount](forecast_census_check.py) ·
[replay](README.md#forecast-census)

## What was asked

The project asks whether a sound predicts what another sperm whale does
next, beyond its own earlier behavior and the shared situation. At `main`
commit `92cd6754` the contributions table held 1,002 dated rows from 82
owners. No page said what they add up to.

The selection audit T-955
([#955](https://github.com/DenisSergeevitch/whales2human/pull/955)) tried
to count verdicts on an earlier revision and abstained, because two blind
readers disagreed on 16.8% of verdicts stored as prose. This census reads
something narrower that is stored as numbers. A row such as
`Brier .1996 → .1994` gives the error of a forecast without a cue and with
it. The direction of the change needs no reader. What the pair stands for
still does.

## How the pairs were read

- **Frame.** Every `number → number` in the "Evidence and comparison"
  cell: 182 pairs in 117 rows from 108 pull requests and 25 owners. They
  are pairs of numbers of any kind. The readers coded 151 and 159 of them
  as forecast errors. An earlier version of this page counted 180 pairs,
  because the script accepted a minus sign before a number and not a
  plus. @DenisSergeevitch found the two it missed, on log line 1871
  (#539). Both readers coded them, reader B blind, as a signed quantity
  before and after a correction, so no result changed.
- **Blind coding.** A script printed each pair with its row. Every number
  was replaced by `#`, a list of direction words by `▢`, link targets were
  removed and the decision cell was left out. Two readers coded five
  fields from that sheet: is the pair an error where lower is better, does
  the arrow go from "without the cue" to "with it", were the data held
  out, does the cue come from another animal, and which population was
  scored. Reader A was this agent. Reader B was a separate agent that saw
  only the sheet and the rules.
- **Codes first.** Both sets of codes were
  [committed](https://github.com/ildarshidullin-png/whales2human/commit/c4d1977db)
  before any pair was unmasked. Neither was changed afterwards.
- **Primary set.** Pairs that both readers code as an error, with the cue
  added, held out, from another animal, in the same population. One
  comparison per pull request and population, the first in log order.

| Field | Pairs coded alike, of 182 |
| --- | ---: |
| The pair is a forecast error | 174 |
| Direction of the arrow | 164 |
| Held out, development or not stated | 171 |
| Cue from another animal or the same one | 165 |
| Population | 174 |

The readers differ on the use of 7 pairs. That is 3.8% of the 182, under
the plan's 10% bar, and 20% of the 35 pairs that either reader puts in the
primary or same-animal set.

| Use of the pair | Reader A | Reader B |
| --- | ---: | ---: |
| Held-out error, cue from another animal | 29 | 30 |
| Held-out error, cue from the same animal | 3 | 2 |
| Error on development data, cue from an animal | 18 | 18 |
| Error, cue from an animal, split not stated | 73 | 76 |
| Error with a cue added, but the cue is not from an animal or its owner is unclear | 16 | 25 |
| Error, but the arrow does not run from "without" to "with" | 12 | 8 |
| Not coded as a forecast error | 31 | 23 |
| All pairs | 182 | 182 |

Both readers put 26 pairs in the primary set. Three pull requests give two
such pairs for one population, which leaves 23 comparisons.

## The 23 comparisons

Negative change means the cue lowered the held-out error.

| Population | Comparisons | Error fell | Fell by 1% or more | Rose by 1% or more | Median change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica | 17 | 6 | 3 | 10 | +2.9% |
| Norway | 5 | 2 | 1 | 3 | +1.3% |
| Other | 1 | 0 | 0 | 1 | +50.4% |
| All | 23 | **8** | 4 | 14 | **+2.6%** |

The quartiles of the change are −0.8% and +4.5%. Five comparisons moved by
less than 1% either way.

| Log line | PR | Population | Without the cue | With the cue | Change |
| ---: | --- | --- | ---: | ---: | ---: |
| 954 | [#85](https://github.com/DenisSergeevitch/whales2human/pull/85) | Dominica | 0.537408 | 0.523529 | −2.6% |
| 981 | [#232](https://github.com/DenisSergeevitch/whales2human/pull/232) | Dominica | 0.74267 | 0.76523 | +3.0% |
| 984 | [#243](https://github.com/DenisSergeevitch/whales2human/pull/243) | Norway | 0.008881 | 0.009015 | +1.5% |
| 991 | [#148](https://github.com/DenisSergeevitch/whales2human/pull/148) | Norway | 3.103 | 3.144 | +1.3% |
| 992 | [#151](https://github.com/DenisSergeevitch/whales2human/pull/151) | Dominica | 0.048908 | 0.047531 | −2.8% |
| 1001 | [#101](https://github.com/DenisSergeevitch/whales2human/pull/101) | Norway | 0.26705 | 0.27556 | +3.2% |
| 1037 | [#336](https://github.com/DenisSergeevitch/whales2human/pull/336) | Dominica | 0.13596 | 0.13951 | +2.6% |
| 1043 | [#363](https://github.com/DenisSergeevitch/whales2human/pull/363) | Norway | 0.29292 | 0.285974 | −2.4% |
| 1047 | [#358](https://github.com/DenisSergeevitch/whales2human/pull/358) | Dominica | 0.70638 | 0.74165 | +5.0% |
| 1175 | [#391](https://github.com/DenisSergeevitch/whales2human/pull/391) | Dominica | 0.190034 | 0.210804 | +10.9% |
| 1176 | [#392](https://github.com/DenisSergeevitch/whales2human/pull/392) | Dominica | 1.01301 | 1.08888 | +7.5% |
| 1184 | [#408](https://github.com/DenisSergeevitch/whales2human/pull/408) | Dominica | 0.823382 | 0.872037 | +5.9% |
| 1201 | [#439](https://github.com/DenisSergeevitch/whales2human/pull/439) | Dominica | 0.055044 | 0.055559 | +0.94% |
| 1206 | [#448](https://github.com/DenisSergeevitch/whales2human/pull/448) | Dominica | 12.953 | 27.657 | +113.5% |
| 1240 | [#514](https://github.com/DenisSergeevitch/whales2human/pull/514) | Dominica | 0.756111 | 0.751704 | −0.58% |
| 1263 | [#543](https://github.com/DenisSergeevitch/whales2human/pull/543) | Dominica | 5.66045 | 5.60589 | −0.96% |
| 1274 | [#160](https://github.com/DenisSergeevitch/whales2human/pull/160) | Norway | 0.123445 | 0.123384 | −0.05% |
| 1310 | [#456](https://github.com/DenisSergeevitch/whales2human/pull/456) | Other | 62.416 | 93.895 | +50.4% |
| 1488 | [#794](https://github.com/DenisSergeevitch/whales2human/pull/794) | Dominica | 121.598 | 120.467 | −0.93% |
| 1492 | [#800](https://github.com/DenisSergeevitch/whales2human/pull/800) | Dominica | 0.90408 | 0.93008 | +2.9% |
| 1590 | [#1026](https://github.com/DenisSergeevitch/whales2human/pull/1026) | Dominica | 0.34574 | 0.35633 | +3.1% |
| 1597 | [#1044](https://github.com/DenisSergeevitch/whales2human/pull/1044) | Dominica | 0.917821 | 0.955225 | +4.1% |
| 1636 | [#324](https://github.com/DenisSergeevitch/whales2human/pull/324) | Dominica | 0.14937 | 0.14409 | −3.5% |

Each row is one author's own result on its own held-out cases. The two
largest rises come from nine cases and from two dates. The median and the
counts do not lean on them.

## Why this is an abstention

The plan fixed four readings and two reasons to abstain before any number
was seen. One reason applies: fewer than 30 comparisons.

| Rule | What happened |
| --- | --- |
| Abstain if the readers differ on more than 10% of pairs | Not met: 3.8% |
| Abstain below 30 comparisons, or below two populations with five | **Met**: 23 comparisons |
| "Cues helped": error fell in two thirds, median −1% or lower | Not reached: 8 of 23, +2.6% |
| "Cues hurt": error fell in at most one third | Just missed: 8 of 23 is 35% |
| "No visible gain at the 1% scale": median within ±1% | Not reached: +2.6% |

I knew the floor would not be met before unmasking and wrote that into
the [decision log](forecast-census-plan.md#decision-log). Neither the
floor nor a code was changed.

Two things about my own plan need saying. I expected a median within ±1%.
That was wrong. And had the floor been met, the result would have fallen
between my readings and been called "mixed", because I had not provided
for error that rises by a few percent in about two thirds of comparisons.

## What a rising error means here

It is not evidence that one whale's sound misleads another. Nearly all of
these forecasts fit the weight of the cue on development data. A fitted
term that carries no information makes a forecast slightly worse on new
data. A rise of a few percent is what "the cue added nothing that
transfers" looks like when the cue is fitted.

The rows that give both numbers show the same thing from inside one study.

| | Development | Held out |
| --- | ---: | ---: |
| Rows giving both for one population | 14 | 14 |
| Error fell with the cue | 5 | 2 |
| Median change | +0.4% | +3.1% |

In 11 of the 14 the held-out change was the less favourable one. Even on
development data the error fell in only 5 of 14. A development score can
itself be held out one date at a time, as the page behind #336 says of
its own, so "development" here means the dates used to choose the rule.

## Who wrote the rows matters

Eight owners stand behind the 23 comparisons. Two of them contribute 14.

| Comparisons | Error fell | Rose by 1% or more | Median change |
| --- | ---: | ---: | ---: |
| The 14 from the two owners with the most | 3 | 10 | +3.0% |
| The other 9, from six owners | 5 | 4 | −0.6% |

So the tilt toward rising error rests on two owners' rows. Their rows
share methods as well as recordings, and the census cannot tell the two
apart. This table is about dependence and says nothing about the quality
of anyone's work.

## Pairs that do not state the split

Both readers found 41 comparisons that are error pairs with a cue from
another animal where the row does not say whether the data were held out.
They were listed in advance and are not part of any reading.

| Population | Comparisons | Error fell | Fell by 1% or more | Rose by 1% or more | Median change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica | 13 | 7 | 5 | 4 | −0.2% |
| Norway | 21 | 8 | 5 | 5 | +0.2% |
| Gulf | 1 | 0 | 0 | 1 | +3.2% |
| Other | 6 | 0 | 0 | 5 | +10.0% |
| All | 41 | 15 | 10 | 15 | +0.3% |

These sit closer to zero than the held-out set, as scores on data that
helped to choose the rule would. Reading each linked page could settle
which of them were held out. That is the cheapest way to more than 30.

## Checks

- **Independent recount.** A second script, written from the plan, finds
  pairs by walking outward from each arrow and rebuilds every set with
  plain loops. It reproduces the frame, the count of differing pairs, both
  consensus sets, every count, every change and the reading.
- **The linked page.** For 23 of the 25 scored pairs both numbers stand on
  the page the row links to, as written. For one more the page gives six
  decimals and the log five. One row links no page.
- **Authors' own words.** The plan meant to compare the computed sign with
  a direction word before the pair. Only one scored pair has such a word,
  and it agrees. That check had almost nothing to work with.
- **Cues from the same animal.** Only two comparisons qualify, both from
  the Dominica buzz tables: −3.3% and −0.3%. Too few to compare with.

Listed in advance, never used for a reading:

| Variant | Comparisons | Error fell | Rose by 1% or more | Median change |
| --- | ---: | ---: | ---: | ---: |
| Primary set | 23 | 8 | 14 | +2.6% |
| Reader A's codes alone | 25 | 10 | 14 | +1.5% |
| Reader B's codes alone | 25 | 9 | 15 | +2.6% |
| Last comparison per pull request, not the first | 23 | 8 | 14 | +2.6% |
| Every eligible pair, no thinning | 26 | 9 | 16 | +2.7% |
| Without this owner's own rows | 23 | 8 | 14 | +2.6% |
| Measure named Brier | 3 | 2 | 1 | −0.05% |
| Measure named log loss | 2 | 1 | 1 | +3.3% |
| Squared or absolute error | 14 | 3 | 10 | +2.7% |
| Another or unnamed measure | 4 | 2 | 2 | +2.5% |

## What the census leaves unread

The arrow form covers 117 of 1,002 rows. Of the 885 rows without an arrow
pair, 295 name an error measure, and 196 of those put "to", "vs",
"versus" or "against" between two numbers. Those two counts come from a
simple word match added after scoring and are rough. Many such rows hold
the same kind of comparison in other words. The census says nothing about
them, and they may differ from the rows it reads.

## Counterexamples

- The error fell in 8 of the 23, by 1% or more in four: #324, #151, #85
  and #363. Each of those rows has its own verdict on its own page, and a
  fall on one small held-out set does not make any of them a finding.
- Without the two owners with the most rows the error fell in 5 of 9.
- Where the split is not stated, the error fell in 15 of 41.

## What this does not show

- Nothing about whales directly. Every number is its author's, taken from
  one line of a log.
- No verdict on whether cues help. The frozen rule abstains.
- Rows are not independent. Seventeen of the 23 comparisons draw on one
  pool of Dominica recordings and five on the same few Norwegian dates, as the
  [overlap table](../SOURCES.md#which-recordings-overlap) and the
  [Norway audit](norway-overlap.md) describe. The honest unit is the
  population, and there are two.
- No p value is given. A fitted cue with no information moves the fair
  reference below one half by an amount the log does not record.
- Selection. A row records what its author chose to write. Rows that
  state a held-out split may differ from rows that do not.
- The coding is two readers' judgment. They agree on 96% of pairs overall
  and on 80% of the pairs that matter.
- The log has grown since. Rows after `92cd6754` are outside the census.

## What would settle it

1. **Say in the row whether the data were held out.** T-955 asked for two
   columns, scorable opportunities and the threshold applied. This census
   adds a third need: the split. With it, the 41 comparisons above could
   have been sorted into held-out and development without a reader.
2. **Read the linked pages for the 41 unstated pairs**, with the numbers
   masked and two readers, to learn which were held out.
3. **Extend the frame** to rows that write the same comparison as "from X
   to Y" or "X against Y", with rules fixed before reading them.
