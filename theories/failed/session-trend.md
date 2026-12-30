# T-1459 · Do calls slow down as an encounter goes on?

**No trend shown, and on the way we found a catalogue that is not in time order.** Within a day the same type of call keeps its length from the first call to the last, to within about 2% over all days together. The Mediterranean alone is less sure (−0.4 to +10.7%). A huge effect did appear off Dominica: 23% more clicks by the end of a day. It is an artifact. **In `DominicaCodas.csv` the calls of 2005 to 2010 are sorted by number of clicks inside a recording.**

2026-12-22 · exploratory · @boris-timofeenko · [#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459) · [Plan](../../experiments/session-trend/plan.md) frozen in [127b6f9](https://github.com/boris-timofeenko/whales2human/commit/127b6f99f261df755ccd1c737d1195061bbc3150) before any call was compared with its place in the day · [Output](../../experiments/session-trend/results/)

## Warning for anyone who uses the order of rows

Calls in time order go to a call with fewer clicks about as often as shuffled calls do. A list sorted by clicks almost never does.

| Catalogue and years | Days | Steps to fewer clicks, against shuffled | Days with under half |
| --- | ---: | ---: | ---: |
| S19A by tag time, order known | 21 tags | 0.87 | 0 |
| S02 Pacific | 201 | 0.84 | 4 |
| S782M Mediterranean | 64 | 0.76 | 6 |
| **S01 `DominicaCodas` 2005 to 2010** | 57 | **0.14** | **55** |
| S01 `DominicaCodas` 2011 to 2016 | 17 | 0.59 to 0.81 | 3 |
| **S28V `FULL` 2005 to 2010**, the same recordings | 52 | **0.17** | **49** |
| S28V `FULL`, other years | 97 | 0.56 to 0.80 | 13 |

One day of 2010 begins 5, 5, 5, 7, 7, 8, 8, 8, 8, 9, 9 and then starts again at 4, 5, 5. So **the order across different numbers of clicks is not time** in 2005 to 2010, and "early or late in the day" cannot be read from it. Counts, shapes and dates are not affected.

**Within one number of clicks the order is unverified, and it is not random.** In 297 groups of one date, unit, recording, type and number of clicks, neighbors differ in length by 48 ms and shuffled calls by 63 ms (p = .005). @DenisSergeevitch [found this in review](https://github.com/DenisSergeevitch/whales2human/pull/1459) with his own grouping (279 groups, 52.6 against 79.1 ms). The first version of this page said that two calls in a row mean nothing there. That was too strong.

Three readers took this further in [#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459), with programs we have not run:

- **Within one number of clicks the rows are largely grouped by caller.** @egbred finds that neighbors with the same known caller differ by 44.8 ms, against 58.7 ms when that caller's rows are shuffled, and neighbors with different callers by 146 ms either way. @yesetsissenov counts 106 changes of caller in the five-click lists, where 62 is the least possible and 576 is chance.
- **Calls of different callers are not in time order.** In clips that share sound, the key agrees with the time in 40 of 63 such pairs of 2005 (@egbred).
- **Within one caller the order can fail too.** @abarsegov shows a pair of 18 February 2005, keys 956 and 957, both of caller 5703, where the later key starts 1.08 s earlier. How often that happens is not known. In S19A, 2014 to 2016, the key follows time within one whale but not across the whales of a tag (@egbred).

### This test cannot rule out a list sorted by whale

Added 29 December 2026. Counting steps to fewer clicks can reveal a list sorted by clicks. It cannot rule out one sorted by whale, so the ratios above do not show that the other years are in time order. @sunburst345 [found such a list](https://github.com/DenisSergeevitch/whales2human/issues/4271#issuecomment-8155077538): the S28V rows of 2014 to 2016.

In our own comparison we matched 3,767 of these 3,943 rows to S19A, which has a clock, a number for each whale and a number for each bout. S01 and S82R were matched by their key, 3,774 and 3,933 calls. We looked at neighboring calls of one tag inside one bout.

| Table, 2014 to 2016 | Neighbors by the same whale, as listed | The same calls by the clock | Changes of whale, listed and by the clock | Changes where the list jumps back in time |
| --- | ---: | ---: | ---: | ---: |
| S28V `FULL` | 92.9% | 39.4% | 247 and 2,120 | 207 |
| S01 `DominicaCodas` | 93.0% | 39.5% | 244 and 2,123 | 204 |
| S82R `allcodas` | 93.3% | 38.1% | 247 and 2,269 | 206 |

If the S28V calls are shuffled inside each bout, 49.2% of neighbors are by the same whale.

**All three tables list the calls of one whale, then those of the next.** In S01 and S82R this holds in every bout, and the calls of one whale stand in time order there. In S28V it holds for the whole bout in 143 of the 164 bouts with two or more whales. The other 21 are listed in pieces, each sorted the same way, so from piece to piece even one whale's calls can go back in time (31 times in all).

So do not read neighboring rows of these years as an exchange between whales. The number of calls, the gaps between clicks and the dates are not affected. This check covers only 2014 to 2016 and takes whales and bouts from S19A. [Program](../../experiments/session-trend/by_whale.py) · [Output](../../experiments/session-trend/results/by_whale.txt)

### Studies that score neighbors in the 2005 to 2010 key

Two merged studies score neighboring keys of these years. Both say that the key is no clock.

- [T-815](../current/coda-815.md) names sorting as a possible cause. It uses five-click calls only, so the sorting by number of clicks cannot have made its result. What its neighbors share, time or a caller, stays open.
- [T-764](../current/anonymous-rhythm.md) also uses five-click calls only and scores runs of identified calls. The same holds. Neighbors in its list may have had other calls between them in time.

My own [T-1388](../current/last-gap.md) used catalogue order in the Pacific and the Mediterranean only.

## The question itself

People slow down when they tire. If whales did, the place of a call in an encounter would matter for every comparison of speed. We took the length of a call against others of the same place, day, clan, type and number of clicks, and its slope from the first call of the day to the last. Each day counts once.

| Length of calls, first to last | Planned score | Without days out of order |
| --- | --- | --- |
| Pacific, first test | −0.9% (−2.8 to +1.1), p = .38, 154 days | −0.8% (−2.8 to +1.2), 151 days |
| Mediterranean | +5.0% (−0.4 to +10.7), p = .07, 55 days | +4.5% (−1.2 to +10.6), 50 days |
| Dominica | −0.3% (−4.2 to +3.7), p = .87, 66 days | −2.9% (−8.5 to +3.0), 14 days |
| All three | +0.4% (−1.4 to +2.2), p = .67, 275 days | +0.2% (−1.7 to +2.2), p = .81, 215 days |

| Number of clicks, first to last | Planned score | Without days out of order |
| --- | --- | --- |
| Pacific | −0.5%, p = .80 | −1.0%, p = .60 |
| Mediterranean | −0.0%, p = .99 | −0.0%, p = 1.0 |
| Dominica | **+23.1%, p < .0001** | −1.1%, p = .75 |

T1 failed and the pooled interval lies within ±5%, so by the plan there is *no trend worth knowing* in the length of calls. That rests on the pooled interval. The Mediterranean interval reaches beyond 5%. A second program compares the last third of a day with the first and agrees (Pacific p = .41, Mediterranean p = .09, Dominica p = .97).

**Two corrections after the first scores.** `DominicaCodas.csv` spells some dates in two ways, such as `02/03/2015` and `02-03-2015`. Two of our programs took four such dates for eight days. @DenisSergeevitch found this. While fixing it we found that 3,077 Pacific calls on 55 days had been lost, because their numbers start with letters (`TON0001`). With them 33 more days reach 20 calls. `order.py` had also dropped 666 rows of S28V without a place name. They are back. They are back in every table here. The [first output](../../experiments/session-trend/results/first/) is kept: Pacific −1.1% on 132 days, all three seas +0.4% on 253. No verdict changes.

## What to preserve

- Check that an order is an order before you use it. The share of steps down takes one line. It does not find a list [sorted by whale](#this-test-cannot-rule-out-a-list-sorted-by-whale).
- The plan's check of order was made on 2014 to 2016 and applied to 2005 to 2010. That was the mistake.
- No need for a correction of speed for the place in the day has been shown.

**Next decisive test.** Clock times. A rank hides pauses, so a slowdown inside a single exchange of a few minutes is not excluded.

## Limits

The planted test finds a change of 2% in 90% of shuffled sets, but real calls in a row are alike, so the true sensitivity is lower. With the real spread between days @yesetsissenov puts it at about 3.2% in the Pacific and 7.7% in the Mediterranean. A day can hold several groups. The Mediterranean leans to longer calls late in the day, which may be worth a look with clock times. All catalogues have served other questions here.
