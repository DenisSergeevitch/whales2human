# After pilot whales have passed, do sperm whales fall silent or leave?

Plan of 24 December 2026, @NikitaZhidkov with Claude Code. Committed before the score.

## Question

This project asks whether one whale's sound changes what another does next. Between two sperm whales it is hard to say who made a sound. Between two *kinds* of whales it is easy. Short-finned pilot whales are said to harass sperm whales. If sperm whales react to them, one recorder on the sea floor should show it.

**Test.** From 15 to 135 minutes after the last pilot whale click of a visit, do sperm whales click in fewer (or more) 5-minute pieces than on nearby days, at the same hour, that began the same way and had no pilot whales?

## Closest results

- [Weller and others 1996](https://doi.org/10.1111/j.1748-7692.1996.tb00071.x) watched pilot whales harass sperm whales for hours, roughly 30 km from our recorder. The sperm whales clicked steadily all the time. **Once the pilot whales had left, they "slowly became silent"**, and 46 minutes later all were gone. The same note counts 18 sightings of both kinds together in 165 days of following sperm whales in the Pacific. In 5 of the 18 (28%) the pilot whales harassed them, for 10 to 60 minutes.
- [Curé and others 2013](https://doi.org/10.1038/srep01579): sperm whales stopped hunting when killer whale sounds were played.
- Here, [T-2672](https://github.com/DenisSergeevitch/whales2human/pull/2672) asked this for killer whales off Alaska and could not decide, because the days of the visits were uncertain. [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) asked it for ships with one of our two tables and saw no loss of a fifth. Here both kinds of whales were found in the same recording, with the same clock. The method is that of these two.
- [Frasier and others 2024](https://doi.org/10.1038/s43247-024-01920-8) give trends over years for all these kinds at these recorders. A search found no published test of hours around a visit.

## Data

| What | Source | Terms |
| --- | --- | --- |
| Clicks of pilot whales, Risso's dolphins and small dolphins (genus *Stenella*) per 5 minutes, 2010 to 2017 | Hildebrand, Frasier and Wiggins 2021, [GRIIDC R6.x805.000:0016](https://doi.org/10.7266/n7-r2jy-s126), new here | CC0 |
| Sperm whale clicks per 5 minutes, same recorders | Hildebrand 2019, [S397G](../../SOURCES.md#s397g-gulf-click-classes) | CC0 |

Checksums: [inputs.sha256](inputs.sha256). Three deep recorders: Mississippi Canyon (MC), Green Canyon (GC), Dry Tortugas (DT). Pilot whales are listed for MC alone.

**How the kinds were told apart.** By programs and analysts, from the pitch of the clicks and the time between them. "Pilot whale" may include other dolphins with low clicks, such as melon-headed and false killer whales. The sperm whale table was made separately. There, clicks of other toothed whales were taken out, and minutes with ship noise were cut out. So sperm whales can be missed *while* the visitors click. We score only after they have gone.

**Clocks.** Where both tables end at the same deployment, their ends differ by 0 to 5 minutes. No detection was compared for this.

## What was already seen

Structure, coverage, the share of time with sperm whale clicks, and the counts below. From T-2706: the share of clicks after ships at MC in 2015 and 2016. **Nothing about sperm whales during or after a visit.** The rule was fixed on made-up visits. In a first version every comparison day counted the same, which put the empty trials off by 4%. Now every comparison time counts the same, and they are centred on 0.

## Counts before the score

[results/count.txt](results/count.txt)

| Visitor, place | Visits | One piece only | Over 6 h | 2 h before not recorded | No sperm whale before | **Sperm whale before** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Pilot whales, MC** | 333 | 31 | 4 | 54 | 108 | **136**, in 98 weeks |
| Risso's dolphins, MC, GC, DT | 1,813 | 137 | 191 | 209 | 847 | 429 |
| Small dolphins, MC, GC, DT | 5,141 | 535 | 608 | 644 | 2,032 | 1,322 |

The claim is about pilot whales that come while sperm whales are heard: 56% of the 244 visits with a recorded before. Half of the visits last 30 to 100 minutes.

## Rules

- **Bin.** 5 minutes, start times rounded to the nearest 5 minutes. For sperm whales a bin counts if at least 299 of its 300 seconds were kept. Only times inside the visitors' stated recording effort are used.
- **Visit.** Bins with clicks of one kind, with no gap of more than 36 bins (3 h) between neighbours. At least 2 bins with clicks, and fewer than 72 bins from first to last.
- **Before.** For each of the two hours before the first visitor click: no bin with sperm whale clicks, up to half, or more than half. Visits with none in both hours are left out of the score.
- **After.** Share of bins with sperm whale clicks among the 24 bins from the 4th to the 27th after the last visitor bin. Before and after, at least three quarters of the bins must be recorded.
- **Comparison.** Times in the same deployment of the recorder, 2 to 30 days away, within an hour of the same time of day in steps of 10 minutes, no such visitor from 3 h before to 3 h after, the same class in both hours before. The hours after start as late as after the real visit. Every such time counts the same. If they fall on fewer than 5 days, the class of the last hour alone is used, still with a sperm whale in the two hours. If still fewer, the visit is left out and counted.
- **Score.** Missing share = 1 − (sum of the shares after visits) / (sum expected). 0 means no change, 1 silence, below 0 more clicking.
- **Mirror.** The same with time turned round: visits with sperm whales in the two hours after, looking back from 15 to 135 minutes before the first visitor click. If pilot whales only come where sperm whales are few or many, or one is taken for the other, the mirror shows it too.
- **Range.** Whole weeks drawn again 4,000 times.

| Answer | Condition |
| --- | --- |
| Fewer | the 95% range is above 0, the share is at least .10, it is larger than the mirror (5% point of the difference above 0), and it stays at .05 or more without any one of the ten deployments |
| More | the same on the other side of 0 |
| No change by a quarter | the 95% range lies between −.25 and +.25 |
| Undecided | otherwise |

They are checked in this order.

**A second reading, only if the answer is "fewer" or "more".** The same rule is run on small dolphins, for which we found no report of harassing sperm whales. A reaction to pilot whales as such predicts little there. Food, water or a finder that suffers from any clicks predicts the same there. Risso's dolphins lie between: they were [seen charging sperm whales once](https://doi.org/10.1898/NWN13-11.1), off California in 2011. They are reported beside the others.

Reported without a verdict: number of clicks instead of bins, steps of one hour up to 6 h, visits without sperm whales before (do fewer arrive?), each deployment, and each place for the dolphins.

## What could this study detect? Can it be fooled?

[results/trials.txt](results/trials.txt). 300 made-up sets a row, seed 31. The real visits are moved by whole days, up to 60, to times without pilot whales in the same deployment. The sperm whale clicks stay as recorded, with their own rhythm, gaps and busy weeks. With nothing planted, 5% of the sets give a false "fewer" or "more".

| Planted | fewer | more | no | undecided |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 0.03 | 0.02 | 0.95 | 0.00 |
| Visitors hide all clicks while they click | 0.01 | 0.02 | 0.97 | 0.00 |
| Visitors come where sperm whales are few | 0.00 | 0.00 | 0.67 | 0.33 |
| Visitors come where sperm whales are many | 0.00 | 0.01 | 0.98 | 0.01 |
| Sperm whale clicks taken for pilot whales | 0.00 | 0.00 | 0.96 | 0.04 |
| 30% of visits: clicks hidden before and after alike | 0.01 | 0.03 | 0.93 | 0.03 |
| 15% of visits silence all | 0.47 | 0.00 | 0.37 | 0.16 |
| 25% of visits silence all | **0.88** | 0.00 | 0.02 | 0.10 |
| 35% of visits silence all | 0.99 | 0.00 | 0.00 | 0.01 |
| 50% of visits silence all, back after 1 h | 0.97 | 0.00 | 0.03 | 0.00 |
| 25% of visits bring sperm whales that click on | 0.00 | 0.92 | 0.07 | 0.01 |

**Size looked for: a quarter.** In the Pacific 28% of meetings were harassment. If each of those empties the next two hours, about a quarter of the clicking goes missing. The rule finds that in 88% of made-up sets. A recorder also hears sperm whales too far off to notice, so the real loss may be smaller. **A loss of 15% is found in only 47% of the sets, and in 37% the answer would be "no".** So "no" speaks only against a loss of a quarter.

## What it cannot show

- That a certain whale heard or met the pilot whales. Distances are unknown and nobody listened to the sound for this.
- Whether sperm whales fell silent or swam away.
- A reaction only while the pilot whales click. Then clicks may be hidden.
- The cause of a change within hours that touches both kinds, such as food moving past, if it comes with the pilot whales and has no mirror.
- Anything about sperm whales reacting to each other. A yes would give a yardstick for how a reaction looks on one recorder. A no would not say that they ignore each other.

## Commands

Python with NumPy, one processor.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
V=R6.x805.000.0016.zip; S=R4.x267.180.0012.zip
python3 -I arrivals.py $V $S count
python3 -I arrivals.py $V $S trials 300 31
python3 -I arrivals.py $V $S score
```
