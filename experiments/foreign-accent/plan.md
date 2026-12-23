# Plan · Do whales sound more like a neighbouring clan just after it was near than just before?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · 23 December 2026 · committed before the score. The real contrast between before and after had not been computed. The commit is local and was not public at that time.

## Question

Sperm whales of one clan share a repertoire of codas. In the Pacific several clans use the same waters. **If whales pick up what they hear, a clan's codas should lean towards the neighbour's in the days after that neighbour was near. In the days before, there was nothing to pick up.** The next move here is what a group says in the following days.

| Explanation | What it predicts |
| --- | --- |
| Whales borrow codas they have just heard | More of the neighbour's codas after than before |
| Clans that share water are alike anyway, or the days are partly mixed or mislabelled | The same lean before and after |
| Whales stress their own style after meeting others | Less after than before |

## Closest work, shared recordings, and what is new

[#1334](https://github.com/DenisSergeevitch/whales2human/pull/1334) and [#1314](https://github.com/DenisSergeevitch/whales2human/pull/1314) ask on the same catalogue whether clans differ **where** a neighbour is. Neither settles it. [T-1115](../../theories/failed/company-signals.md), study 8, compares units off Dominica on the **same day**. None compares the days after with the days before. **The order in time is the observation that separates borrowing from living in the same place.** We found no page that uses it for another group's calls. All dates of the catalogue have been used for other questions, so this is exploratory.

## Data

[S02](../../SOURCES.md#s02-pacific-codas) version 2, digest in [inputs.sha256](inputs.sha256). Used: clan, place, date, position, number of clicks and the authors' coda type. Rows without a clan or a full date are left out. The row dated 1986-06-03 with year 1987 keeps its date.

- **Day**: ten or more codas of one clan at one place on one date. 193 days, 7 clans.
- **Case**: a listener's day and a neighbour clan recorded within 7 days and 300 km, only earlier (*after*) or only later (*before*). Days with that clan on the same day or on both sides are left out.
- 84 cases on 70 days, 36 after and 48 before, in **14 place-years**. The Galápagos give 7 of them and 63 cases.

## Score

- **Lean** of a day: mean over its codas of log(share of this form in the neighbour clan / share in the own clan). A form is the number of clicks with the coda type. Shares come from **other** places and years only, days weighing the same, with a small prior.
- **Contrast**: after minus before, within each pair of listener clan and neighbour clan, pooled.
- **Share borrowed**: the contrast over what it would be if the after-days held the neighbour's own codas. 0 is none, 100% is a full change.
- **Chance**: all 2^14 ways of swapping before and after in whole place-years, since neighbouring days may be one group of whales. One-sided p. Limits are the shares that the swaps do not reject.

## Reading

| Reading | Condition |
| --- | --- |
| **Carried over** | p at most .05, above 0 without any one place-year, and more than the lean towards clans never recorded at that place in that year |
| **No borrowing as large as 25%** | otherwise, if the upper one-sided 95% limit is below 25% |
| **Undetermined** | anything else |

## Can it succeed?

200 worlds each, before and after dealt out at random, then a share of the after-days' codas replaced by the neighbour's own.

| Planted | Carried over | 25% excluded | Undetermined | Median estimate |
| ---: | ---: | ---: | ---: | ---: |
| 0% | 3% | 93% | 4% | 0% |
| 10% | 30% | 62% | 8% | +10% |
| 25% | 85% | 6% | 8% | +25% |
| 50% | 100% | 0% | 0% | +49% |

The first line of defence in these worlds is that whole codas are copied. A subtler accent, the same form spoken a little differently, is not tested.

## What could fool it

- **Left-over neighbours.** Whales of the other clan may still be around and be recorded as the listener's. They may equally have arrived early, so this should raise both sides.
- **Season.** After-days are later in a stay than before-days. If a clan drifts through a season, that is not borrowing. The clans absent that year are the check.
- **The label.** Clans were assigned from the codas. A day full of borrowed codas would be filed under the neighbour. This can only hide borrowing.
- **Hearing is assumed.** Nobody knows whether these groups heard each other. 300 km in a week is within reach of a travelling group, not of a call.

## Reported, never in a reading

Windows of 3 and 14 days, 100 km, and each listener clan with five or more place-years.

## Order of work

This plan, scorer and digest are committed, then `--score` runs once. A second agent recounts from this plan without the code. Every result is reported.
