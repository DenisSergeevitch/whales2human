# T-1644 · Are whale rhythms built on simple ratios, like music?

**No sign of it.** In music long notes last two or three times as long as short ones, or one and a half times. The gaps inside sperm whale calls do not keep to such ratios. Where two neighboring gaps of a Pacific call type differ, 15% of them stand near 3:2, 2:1 or 3:1. A grid moved to arbitrary places catches 24%. Off Dominica and in the Mediterranean it is 24% against 23%. A long gap is long, and not a certain number of beats.

2026-12-22 · exploratory · @boris-timofeenko · [#1644](https://github.com/DenisSergeevitch/whales2human/pull/1644) · [Plan](../../experiments/ratios/plan.md) frozen in [8bcc46c](https://github.com/boris-timofeenko/whales2human/commit/8bcc46c0704739fc87690eced4901cb917549772) before any ratio was compared with a simple one · [Output](../../experiments/ratios/results/)

## Why ask

Small whole-number ratios are common in human music. They were also reported for the songs of thrush nightingales ([Roeske and others 2020](https://doi.org/10.1016/j.cub.2020.06.072)) and indris ([De Gregorio and others 2021](https://doi.org/10.1016/j.cub.2021.09.032)). Calls of sperm whales are nothing but rhythm. If whales kept a beat, a listener could predict where the next click falls once it has the beat.

## Result

We took the median gaps of each call type in each clan and compared neighbors that differ by a factor of 1.2 to 3.5.

| | Pacific, planned test | Mediterranean and Dominica |
| --- | ---: | ---: |
| Types in clans with unequal neighbors | 121 | 41 |
| Within 5% of 3:2, 2:1 or 3:1 | **15%** | **24%** |
| The same with all ratios multiplied by another factor | 24% | 23% |
| Share of the 401 factors that do as well or better | 82% | 51% |

The limit was 5%. A second program with single calls, one vote for each clan and type and a smooth tolerance agrees: 21 of 41 factors do as well, in both sets.

Half of the unequal ratios lie below about 1.4 and one in ten above about 2.1. Small differences are the most common and large ones thin out, with no heap at a simple ratio. Of all neighboring gaps 25% are equal to within 5%.

## What this excludes

Before looking we moved some ratios onto the grid. If 60% of the Pacific steps kept to simple ratios, the test would find it in 87% of tries, at 40% in 67% and at 20% in 40%. So a rhythm built mainly on beats is unlikely. A few types that happen to keep one are not excluded. The second set is weak, 55% at best.

## What to preserve

- Regular and slow-ending calls are not "one, two, three, rest". Do not use a beat to fill in a missing click.
- Moving the whole grid keeps groups of like types together. It is a fair comparison when types are not independent.

**Next decisive test.** Ratios inside one whale's calls of one type, over changes of speed. A beat would hold the ratio still when the call gets faster.

## Limits

- Types of the catalogues are sorted by the same gaps, so rare in-between forms are lost.
- Clicks are marked to a few milliseconds, which blurs the ratios of the fastest types.
- Gaps between calls were not tested here.
- All three catalogues have served other questions.
