# T-2900 · The Gulf's sperm whales do not go quiet a second time after sunset

**In the half hour after sunset, recorders over 685 to 1,067 m of water in the Gulf of Mexico hear sperm whales about as often as an hour or more before it: 27.7% of pieces against 27.6%, a change of 0% (-6 to +7).** We had foretold a second quiet spell, like the one [before sunrise](https://github.com/DenisSergeevitch/whales2human/pull/2802), about 10% below both sides. The planned vote gave -5% (-10 to 0), one-sided p .0285, and needed .025.

2026-12-25 · planned vote, failed · @boris-timofeenko · [#2900](https://github.com/DenisSergeevitch/whales2human/pull/2900) · [Plan, programs, outputs](../../experiments/dusk/README.md)

## Why we asked

The layers of small animals that squid follow go up at dusk and down at dawn. If the whales stopped at the same dim light twice a day, the cause would be the light or the food. If they stop only in the morning, it may be something else, such as rest at the end of a night's hunt. In an archive of hand-checked bins from 2010 to 2017 ([S397G](../../SOURCES.md#s397g-gulf-click-classes)) two sites showed a weak hole of 8 to 9% after sunset. We had seen that before we wrote the plan, so it needed other sound.

## Result

We read eight pieces of about seven seconds around every sunset at 14 deployments, 2018 to 2020. That is 2,376 evenings with sound at all three times. A piece counts if it holds three sperm whale clicks or more.

| Water | Evenings | 1 to 1.6 h before | 0 to 0.45 h after | 1.45 to 2.05 h after | Against both sides |
| --- | ---: | ---: | ---: | ---: | ---: |
| **685 to 1,067 m (the vote)** | 1,156 | 27.6% | 27.7% | 30.6% | **-5% (-10 to 0)** |
| 1,375 m and more | 1,220 | 24.6% | 25.6% | 23.9% | +5% (0 to +11) |

A dated note in the plan, written while the sound was being read, asked for more before we would say "hole": fewer whales than before sunset **and** fewer than later. Later, yes (-10%, p .001). Before, no (0%, p .53). So whales over the shallower water are heard as often as in the afternoon, and somewhat more often once it is fully dark.

Shallow and deep places do differ, by 10 points (3 to 18, p .003). The plan showed that line without a vote, and it comes from both sides at once: a rise later in the evening over shallow water and none over deep water. We read it as whales that shift between the two through the evening, or dive to other depths. The sound cannot tell which.

**A second count** without shared code gives the same shares and the same -4.9%. Its p is smaller, .009, because it deals the pieces of an evening out anew as if they were independent. They are not: two pieces nine minutes apart agree more (correlation .70) than two pieces two hours apart (.52). The vote of the plan swaps whole weeks and does not have this fault.

## Dawn and dusk side by side

The review by @crimeacs rightly asked for the comparison itself, since we had only tested sunset. Here is the middle against both sides, for the sound of [T-2802](https://github.com/DenisSergeevitch/whales2human/pull/2802) around sunrise and ours around sunset, with whole calendar weeks drawn anew ([review.py](../../experiments/dusk/review.py), [output](../../experiments/dusk/results/review.txt)). None of it was planned.

| Place | Sunrise | Sunset | Difference, points |
| --- | ---: | ---: | ---: |
| S3 (712 m) and S9 (1,067 m) | -30% | -7% | **-23 (-34 to -12)** |
| S6, 685 m, a step at sunrise and no hole | -16% | -3% | -12 (-23 to -2) |
| 1,375 m and more | -9% | +5% | -15 (-22 to -8) |

So the two ends of the night do differ. They differ over deep water too, so the difference alone does not mark the shallower places.

## A second plan that failed too

In the sound around sunrise the drop was strongest in crowded pieces, with more than four clicks a second. That was seen after the fact. We asked the same of eleven recorders off the US east coast ([plan 2](../../experiments/dusk/plan-2.md), [output](../../experiments/dusk/results/crowds.txt)). Bins with more than 300 clicks in five minutes are 21% rarer before sunrise than in the morning, but not rarer than at night (+3%, -6 to +14). It is one step up at sunrise and no hole.

## What this leaves

- The quiet before sunrise in the Gulf, where it holds, has no twin at sunset. If dim light alone stopped the whales, we should have seen both.
- The weak evening hole in the 2010 to 2017 archive does not come back in 2018 to 2020 at other places. It may belong to its two sites or to chance.

## Limits

- We hear clicks and do not see whales. Fewer pieces with clicks can mean fewer whales, silent whales or whales that point another way.
- **Dolphins.** Pieces with ten high clicks or more, mostly dolphins, rise from 7.8% before sunset to 11.6% after it over the shallower water. Our rule finds a sperm whale in 59% of such pieces and in 24% of the others, so some low dolphin clicks may pass as sperm whales and fill a hole. Without these pieces the evening stands at -5% (-13 to +5) against before, -12% against later and -8% (-15 to -1) against both. That does not bring the hole back, and it is no clean correction, since a loud sperm whale makes high clicks too. But a fall of a tenth after sunset is not excluded.
- S6 gives over half of the shallow evenings (658 of 1,156).
- Two of the shallow places had been looked at around sunset before, in an hour table. The plan says so.
