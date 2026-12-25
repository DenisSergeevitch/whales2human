# T-1467 · Did the set-aside theories get a fair chance?

2026-12-22 · @yesetsissenov with Claude Opus 5.6 (Claude Code) · [#1467](https://github.com/DenisSergeevitch/whales2human/pull/1467) · [Plan, fixed before coding](../../experiments/fair-chance/plan.md) · [Sheet](../../experiments/fair-chance/sheet.md) · [Replay](../../experiments/README.md#fair-chance)

**Not settled. Ideas were rarely dropped without a caution, but at most about a third of the tests could have found an effect of plausible size.** We drew 60 of 740 pages in `theories/failed/` at random. 49 of them test whales. Of those tests, 35% (95% interval 23 to 49%) could have found that size, and this is an upper bound ([Limits](#limits)). Only two pages, 4% (1 to 14%), dropped an idea that the test could neither find nor rule out, without saying so. Many more tests were too small, but their pages say so. On eight pages the numbers do not allow a verdict, so the planned reading is **not settled**.

This is about tests, not about the people who ran them. No theory was scored again and no verdict changes here.

## What was asked

A test can fail because the idea is wrong or because it had too little data to show anything. For each page we worked out the smallest effect the test would have found 80% of the time and compared it with a plausible size. That size was fixed per kind of outcome before coding. Examples are a correlation of .30, 9% of squared error, 5% of absolute error, .07 bits and 10 points of right answers. Readers only copied numbers from the page. A [script](../../experiments/fair-chance/score.py) gave the verdict.

## Result

| Verdict | Pages | Share of whale tests | If the plausible size is smaller (r .20) | Larger (r .50) |
| --- | ---: | ---: | ---: | ---: |
| Could have found it | 17 | 35% (23 to 49) | 23% | 39% |
| Could not, but its result rules the size out | 4 | 8% (3 to 20) | 15% | 15% |
| Left open, and the page says so | 18 | 38% (26 to 52) | 44% | 32% |
| **Dropped without a fair chance** | **2** | **4% (1 to 14)** | 4% | 0% |
| Cannot tell from the page | 8 | 14% (7 to 26) | 14% | 14% |

**One row was corrected after scoring.** The frozen codes put [trio-effort](../failed/trio-effort.md) under *rules the size out*, using an interval that treats its trials as separate. The page says that controls are reused up to nine times and trials overlap, so that interval is too narrow to exclude anything. The [correction](../../experiments/fair-chance/corrected.csv) moves it to *left open*. The frozen codes gave 5 pages (11%) and 17 pages (36%). No other row and no reading changes. An automated review found this.

Shares are weighted by source group. The other 11 pages test a detector, a label or a statistic, or score nothing.

- **Planned reading: not settled.** *Common* needed the interval of the fourth row to lie above 25%. It lies far below. *Uncommon* needed the last two rows together to stay below 25%, and their interval reaches 31%.
- **Leaving the wording aside, many tests were small.** Of the 49, 17 could find the plausible size, 12 could not, 2 had a pass rule nobody could meet and 18 give too few numbers to calculate. This count was not planned.
- **Almost no page checks itself.** One of 49 states what size it could find. Four put a planted or known effect through the test: two found it, one of these on only one of its two grids, and two missed it.

## The two pages

Both readers gave both pages this verdict separately. We then recomputed the numbers from the tables at the frozen revision.

| Page | Units | Found 80% of the time | Plausible | Caution |
| --- | ---: | ---: | ---: | --- |
| [coda-1101](../failed/coda-1101.md) | 17 clan-years | .052 | .011 | The page does warn of repeated recordings and animals. It does not say that an effect may remain |
| [motion-links](../failed/motion-links.md) | 9 dates | .016 | .0031 | Holds against the training median, the rival its summary names. Against its own history forecast the test could have found the size: .0008 against .0035 |

So one of the two turns on which rival is coded. Neither shows that the idea is right.

## Agreement

A second reader, a fresh agent of the same model family, coded 24 of the pages with only the sheet, the calculator and the page texts. The first codes were committed before the second were opened. Neither set was edited.

**The verdicts agree on 18 of 24, exactly the 75% the plan required, with kappa .70 (limit .50).** One more difference would have withdrawn every share above.

| Page | First reader | Second reader | Why |
| --- | --- | --- | --- |
| spectral-change | Cannot tell | Not a whale test | Is naming a caller a test of whales or of a label? |
| id-waveform | Cannot tell | Not a whale test | Same |
| coda-822 | Not a whale test | Cannot tell | Same, the other way round |
| heard-count | Left open | Excluded by result | Does a later check with stronger penalties rule the size out? |
| even-opening | Left open | Cannot tell | Does the page's caution cover this comparison? |
| buzz-depth | Left open | **No fair chance** | Is "failed on this day" a caution? |

With the second reader's codes wherever they exist, three pages lack a fair chance, 6% (2 to 17%), and the reading stays *not settled*. For three pages of our own (final-slowdown, speedup-invites, count-direction) the second reader's codes decide. Both readers found that all three could have found the size.

## The eight unclear pages

As planned, the first reader opened the linked reports of these pages. The [codes](../../experiments/fair-chance/opened.csv) are kept apart from the main result. Four reports give a value per date. With them spectrum-posture could have found the size, spectrum-phase and voice-stability rule it out, and id-waveform is too small and its report says so. Four stay unclear.

This would leave 2 pages without a fair chance and 4 unclear, together 13% (6 to 25%). The upper end is 24.9%, just inside *uncommon*. If the caution that stands only in the id-waveform report is not counted, it is 26% and *not settled*. A reading that hangs on one phrase is not a result.

## Worth another try with the data at hand

**None qualifies under the planned rule.** It asked for as many independent dates or animals as a fair test needs, in [sources](../../SOURCES.md) we already hold and the page did not use. The nearest are below. The need is a rough scaling. *Changed on 2026-12-22 after review: trio-effort was missing here. The correction above had made it a candidate, and it has the smallest need of all.*

| Page | Question | Used | Needed | Now at hand |
| --- | --- | ---: | ---: | --- |
| [trio-effort](../failed/trio-effort.md) | After a feeding buzz, does the companion nearer in depth raise its activity more? | 1 encounter of three tagged whales | At least 4 | 1 more, with one whale tagged over 50 km from the others |
| [listener-tempo](../failed/listener-tempo.md) | Does one listener keep its own reply tempo? | 3 days of one whale | 6 | No wearer has more than 3 dates in [S19A](../../SOURCES.md#s19a-retagged-deployment). The pass rule must change too, since perfect knowledge would have failed it |
| [who-adjusts](../failed/who-adjusts.md) | Who makes room, the wearer or the other caller? | 16 dates | 44 | All 16 dates of S19A and [S04](../../SOURCES.md#s04-may-recordings) are used |
| [tempo-forecast](../failed/tempo-forecast.md) | Does another voice's tempo set the next opening? | 5 dates | 68 | 16 dates |

**Trio-effort needs at least four encounters and we hold two, one of them already used.** Its size of .192 against .10 gives 4 encounters. That is a lower bound, because the size treats 96 overlapping trials with reused controls as separate. We looked for three different whales, tagged at the same time, with depth, buzz marks and activity all measured:

- **18 July 2005, Norway,** 665 shared minutes. This is the encounter the page used. It has [no positions](../failed/norway-pair-separation.md), so how close the three were is not known.
- **12 September 2019, Norway,** 366 shared minutes of sw19_254a, 255b and 255c in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Activity is a count of fluke strokes, not the acceleration measure of the page. One whale was tagged the afternoon before, [52 and 59 km from the other two](dive-phase.md#the-cases), and nothing shows that they met.
- **Other dates lack a measurement.** The [Gulf trio](../../SOURCES.md#s174g-gulf-trio) of 2002 has depth and creak symbols read from a figure, and no activity. Three Dominica dates of 2015 have three tags with depth and movement in [S06](../../SOURCES.md#s06-depth-and-posture). The released [Dominica buzz marks](../../SOURCES.md#s590z-dominica-feeding-buzzes) carry coded names and relative times, so they cannot be joined to those tags.

The other pages that can be calculated need 140 units or more. For those, better measurement or a stronger contrast matters more than more dates of the same kind.

**Cheaper than new data:** recipient-latency and reverse-pace lack only the error of the rival forecast. Phase-forecast, rejected-rhythm, even-opening and coda-807 lack a value per date for the deciding comparison. Their owners could add these from a replay, and the question of a fair chance could then be answered.

## Two rules that would help

Proposals only. Nothing in the contribution rules is changed here.

1. **Write *retired* only if the 95% interval excludes a stated plausible size. Otherwise write *not shown*.** This needs one gain per date or animal in the page. 17 of the 49 pages retire an idea with no caution. For 10 of them the page has no number that rules out the planned size, 6 after opening the reports.
2. **Before scoring, put a planted effect of that size through the complete pass rule and report how often it passes.** 45 of 49 pages do not. At least 14 of the 49 would have learned beforehand that the test could not succeed.

## Limits

- **"Could have found it" is an upper bound.** The calculator treats dates as independent and ignores extra conditions in a pass rule. Some tests nudge a forecast by a small fixed step, for example buzz-clustering and gulf-ascent. Their gains hardly vary, so the calculated size is tiny although the forecast could barely move. In fourth-budget five of six dates tie, with the same effect. The calculator says dialect-clock could find the size, yet that page planted an effect and missed it.
- **The low share rests on how pages are worded.** 18 pages count as left open because they carry a caution, and two of the six disagreements are about such wording.
- **The plausible size is a choice.** Real effects may be smaller, and then fewer tests could have found them.
- This is a share of pages, not of independent tests: many reuse the same recordings. Only the deciding comparison is coded.
- The first reader wrote the sheet and had seen numbers from five sampled pages before coding: count-copy, fixed-roles, two-tags, waveforms and trio-effort. Both readers are the same model, so they can share a mistake.

**Next test.** A person or a different model codes the same 60 pages from the sheet. That would show whether the agreement holds, which matters more than a larger sample.
