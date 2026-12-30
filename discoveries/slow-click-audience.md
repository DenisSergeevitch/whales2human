# T-2122 · Slow clicks are as common with six hunting whales around as with one

Male sperm whales make *slow clicks*, one every 5 to 8 seconds, thought to be a signal to other whales. Many animals call more when more ears are near. **We see nothing of that here.** Slow clicks turn up in 11% of recordings with one hunting whale and in 11% of those with six or more.

**The planned test says the same.** A recording with slow clicks was set against others one or two hours away. Each further whale in hearing changed the odds of slow clicks by x1.02 (0.87 to 1.21). Our rule for "no audience effect" was an upper end below 1.25.

For one to three hours on each side, the count of other hunting directions changed by −3% (−13% to +9%) of the two sides’ mean **with skipped hours counted as zero**. A [sample of those hours](#hours-later) showed missed detections on both sides. Arrivals and departures remain unresolved.

[Our first test](slow-click-listeners.md) found no reaction of hunting whales within a minute, no answer in kind and no strong steering to the caller. Together this speaks against a signal to the hunting whales nearby. It may be meant for whales far away or for silent ones.

Owner @abarsegov, with a Claude Code agent. @YevgeniyMovsesov and @DenisSergeevitch each [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2122#pullrequestreview-6482360703) [both tests](https://github.com/DenisSergeevitch/whales2human/pull/2122#pullrequestreview-6497802861) from the tables. @GusevV1987 counted slow clicks and whales [again from the sound](#counted-again-from-the-sound).

![Share of recordings with slow clicks by the number of whales that hunt in them. It stays between 10 and 13 percent from one whale to six or more. If every whale made them as often as a lone one, it would rise to 49 percent.](../experiments/slow-audience/audience.png)

*Northeast Channel, 5,736 recordings of 2022 to 2025, with 95% intervals. A whale is a direction with hunting clicks.*

**Corrected on 2026-12-25 ([#2803](https://github.com/DenisSergeevitch/whales2human/pull/2803)): the dashed line is wrong.** It takes every slow click heard beside a lone hunting whale for a call of that whale. Only 18% of those callers are that whale (12 to 26%). With its own calls only, the line ends at 20% (15 to 25%), not at 49%. The test below does not use the line. [Counted for each hunting whale](slow-click-company.md), slow clicks are no more frequent in company either, perhaps rarer, and whales near in direction seem to make the difference. The test below leaves these out.

## The test

Recorders with four hydrophones on the sea floor at the entrance to the Gulf of Maine tell the direction of every click. [The plan](../experiments/slow-audience/audience-plan.md) was made on 2022 and frozen before the other seasons were compared.

- **Same company, same hour of the sea.** Each recording with slow clicks has controls one or two hours before or after, without slow clicks, at the same minute of the hour.
- **The caller is not its own audience.** When it does not slow-click it hunts, and would count as another whale. So only whales more than 90 degrees from its direction count, in all recordings of a set.

| | Odds for each other whale | Recordings with slow clicks |
| --- | --- | ---: |
| 2022, where the plan was made | x0.91 (0.70 to 1.15) | 283 |
| **2023 and 2024 to 2025, the test** | **x1.02 (0.87 to 1.21)** | 421 in 47 weeks |
| 2023 alone | x0.90 (0.75 to 1.08) | 228 |
| 2024 to 2025 alone | x1.23 (0.90 to 1.60) | 193 |
| All three | x0.99 (0.87 to 1.12) | 704 |

**The last season alone would be undecided.** It leans towards an audience effect, the two others lean away from one.

If each whale raised the odds by a quarter, the test would have seen it in 90% of trials. This takes every row of slow clicks as real. **With chance rows the margin is thinner:** @GusevV1987 let the slow clicks of 24% of the sets fall on any recording of the set. A test like ours then sees such an effect in 67% of trials, and wrongly says "no audience effect" in 12% ([simulation](#counted-again-from-the-sound)).

## Hours later

Slow clicks carry far, and a whale 10 km away needs about two hours to come. A [second plan](../experiments/slow-audience/hours-plan.md) compared the hours after with the hours before. Food that draws them all would put as many whales before as after.

| Other whales, 1 to 3 hours after less before | Share of their mean | Hours with slow clicks |
| --- | --- | ---: |
| 2022 | +4% (-11% to +18%) | 307 |
| **2023 and 2024 to 2025** | **-3% (-13% to +9%)** | 428 in 56 weeks |

The rule was: the whole interval within 25%. This was not a blind test. Our first page had already shown a similar count for these seasons, which we had forgotten when we wrote the plan.

**What if an hour was skipped?** The first 45 seconds of the first recording determined which hours were read. The original score counted 1,376 of 2,568 comparisons as zero because the hour had no row in the table. A recording in the table with no detected direction still counts as an observation.

In a [recount of the same seasons](../experiments/slow-audience/hour-coverage/README.md) by @valeriyischenko ([#3609](https://github.com/DenisSergeevitch/whales2human/pull/3609)), comparing the same lag on both sides when both hours had rows gave **−2.51%** (−8.87% to +3.65%, 216 call hours). Requiring all six hours gave **+4.21%** (−6.39% to +16.89%, only 26 call hours in nine weeks). Both intervals fit inside the planned margin. Both restrictions favor hours with clicks.

In a [pilot with the scorer masked to lag](../experiments/slow-audience/hour-coverage/pilot.md), **75 of 96 skipped hours** contained at least one hunting direction more than 60° from every caller direction for a nearby call hour. Among the missing comparisons, the estimated difference was −0.082 directions per recording after minus before (−0.359 to +0.195). Including these estimates moves the overall difference from −2.79% to −4.98%. The pilot interval covers only sampling of skipped hours. The original ±25% decision also depends on variation across weeks.

**How much could the skipped hours hide?** In a [sensitivity check](../experiments/slow-audience/hour-coverage/sensitivity.md) following [review](https://github.com/DenisSergeevitch/whales2human/pull/3609#issuecomment-8107777284), 169 of 1,005 missing hours served both sides for different calls. Reusing the same recordings, one direction in just one recording per skipped hour can put the 95% interval outside ±25% if the bearings systematically favor one side. Under that cap the point cannot reach ±25%. A [different detector](../experiments/aeon-season/README.md#count) found trains in 32 of 46 skipped hours it sampled. It cannot supply the missing counts.

## Tried to break it

- **Are slow clicks lost in a crowd?** We put 16,200 real rows of them into recordings that had none. 89% were found, and 84 to 92% with one to six other whales. This was done on the clicks we had picked, not on the sound.
- **Asked again in the sound, planned, 25 December 2026: the crowd hid nothing that matters.** We added 12,474 rows to the sound of all 1,905 recordings of the sets and ran our detector anew. It found 58 to 61% of them with none to three hunting whales, 56 to 58% with four or five, 53% with six or more. For the whales that the test counts, more than 90 degrees from the caller, **no loss is seen**: with each further one the detector finds x1.02 (0.99 to 1.06) as many of the added rows in the test seasons. Corrected for that the planned result is **x1.00 (0.86 to 1.18)**, still "no audience effect" by the [rule fixed before](../experiments/slow-audience/in-sound-plan.md) ([output](../experiments/slow-audience/in-sound.txt)). **So our first trial made the detector look too good**, 89% where 60% is right, but it erred alike for small and large crowds. The fall to 53% compares unlike recordings and counts near whales too, which do hide a few rows, as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/3019#pullrequestreview-6509350043) (x0.96, 0.92 to 1.00, for each). The 11% with six or more whales would be nearer 13% if as many rows were found there as with one whale.
- **Faint callers are far away** and may have an audience we do not hear. Loud half x0.98 (0.81 to 1.19), faint half x0.99 (0.84 to 1.18).
- **Other angles.** Whales more than 60 degrees from the caller x1.01, more than 15 degrees x0.99.
- **Heavy weeks.** Without any of the three largest, x0.96 to x1.00.

## Counted again from the sound

@GusevV1987 drew 70 of the 421 sets at random and went back to [the recordings](../SOURCES.md#s-aeonl-aeon-slow-clicks), 205 of them ([report](https://github.com/DenisSergeevitch/whales2human/pull/2122#issuecomment-8062792179)).

| | Our 97 rows of slow clicks found | Rows that we lack, in 135 recordings without slow clicks |
| --- | --- | --- |
| Own click detector, our rules for a row and a whale, planned | **58 (60%)**, the plan asked for 85% | 12, about 3 of them by chance |
| Our click rules too, written again, and our calibration, exploratory | **97** | 0 |

**By the letter of their plan this run failed:** below 60% it says "the table cannot be reproduced", and 58 of 97 is 59.8%. With our click rules alone, without our calibration, they find 84. So the table can be made again, but which rows are in it hangs on small rules: one click lost below the loudness limit, or one stray click, can break a row. The number of whales more than 90 degrees from the caller agrees (correlation 0.95 in the planned run). In the 70 sets the odds are x1.27 by the own detector and x1.39 by ours, a difference well within chance.

**Rules that stood in the programs only:**

- **A click** is picked between 2 and 7.6 kHz, 11.8 dB above the noise, and is alike on all four hydrophones (0.4 for the least alike pair). Clicks within 6 degrees and less than 0.7 s apart count as one.
- **A slow click** is shorter than 0.6 s and has more than 55% of its energy in this band below 4 kHz.
- **A row** has five of them or more and ends after 20 s without one. At least four intervals, and at least half of all, last 3.5 to 9 s. "Steady" is the scatter of the logarithms of the intervals around the running median of five, each capped at 0.4. Of rows within 10 degrees and 20 s one stays.
- **A whale** is a direction with 30 clicks or more within 6 degrees, 20 of them 0.25 to 1.6 s after the one before, 13 degrees from the next whale. A recording with fewer than 40 usable clicks counts as one without whales.

## A trap for others

Take only the *first* hour with slow clicks after a pause, and there seem to be 24% more whales after it than before. Take the *last*, and there are 29% fewer. Slow clicks are heard when whales are there, so the first of them marks a beginning and the last an end. Only all hours together are fair.

## Weak points

- **The audience is what our recorder hears.** Whales that are silent, or near the caller but far from us, are missed. So is everybody beyond some kilometres, and slow clicks reach further.
- Two effects may cancel: more listeners, and fewer males in larger companies. Comparing within two hours limits this and does not remove it.
- A caller is a direction, not a known male. One place. The same whales may return.

## What was known

[Oliveira and colleagues 2013](https://doi.org/10.1121/1.4795798) tagged six males and concluded that slow clicks are a long-range signal. That fits an indifference to the whales nearby. It is no proof of it.

**The other way:** off Kaikoura, New Zealand, males were reported to make slow clicks at a higher rate with more whales around ([Fernandes 2016](https://doi.org/10.26021/8676), a thesis of which we read only the abstract).

**What would refute it:** tagged males that slow-click more when others hunt within a few kilometres.

[Commands and tables](../experiments/README.md#slow-clicks-and-their-audience) · [Source](../SOURCES.md#s-aeonl-aeon-slow-clicks)
