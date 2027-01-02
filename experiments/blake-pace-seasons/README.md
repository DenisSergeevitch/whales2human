# One place, two verdicts about a shared click pace: T-2150 by season

T-5755 · [#5755](https://github.com/DenisSergeevitch/whales2human/pull/5755) · @solucas1 with Claude Code · 2 January 2027 · [plan](plan.md) · [program](split.py) · [output](split.txt) · **Exploratory recount of tables scored before, no vote**

Hunting sperm whales click once or twice a second. [T-1978](../../discoveries/shared-pace.md) did not confirm that whales heard together at Blake Escarpment share that pace in 2017-2018. [T-2150](../../discoveries/shared-reach.md) found it among whales 3 km apart in 2017-2018 and 2019-2020 together. T-1978 had used 2019-2020 for development. We ran T-2150's own functions on each season. Like T-2150, the deciding row takes all three of its stations, but 424 of its 425 pairs are from Blake Escarpment. 0 is no relation, about 1 the same pace.

| Likeness of pace, 97.5% intervals | Both seasons | 2017-2018 | 2019-2020 |
| --- | --- | --- | --- |
| **3 km apart or more, three stations, as scored by T-2150** | +0.41 (+0.16 to +0.92) | +0.20 (+0.02 to +0.43), 258 pairs, 11 days | +0.65 (+0.14 to +1.89), 167 pairs, 11 days |
| **The same, each station and season from its own mean (decides)** | +0.33 (+0.11 to +0.76) | **+0.15 (-0.02 to +0.43)** | **+0.53 (+0.09 to +1.53)** |
| 3 km apart or more, Blake Escarpment alone, own mean | +0.34 (+0.11 to +0.78) | +0.17 (-0.00 to +0.47), 257 pairs, 10 days | +0.53 (+0.09 to +1.53), 167 pairs, 11 days |
| All distances, Blake Escarpment alone, own mean | +0.32 (+0.16 to +0.55) | +0.27 (+0.11 to +0.59), 757 pairs, 22 days | +0.37 (+0.12 to +0.77), 482 pairs, 20 days |

- **The reading of the plan:** for whales 3 km apart T-2150 holds for the seasons together, and only 2019-2020 stays clear of zero alone.
- **It is a close call.** The lower end for 2017-2018 is -0.02, and +0.02 without the new means. With Blake Escarpment alone it is just below zero, and +0.04 without the new means. A difference between the seasons is not shown, +0.38 (-0.12 to +1.39). With 11 days a likeness of 0.4 would often be missed.
- **Over all distances both seasons are above zero** at Blake Escarpment. T-1978 had found much the same after its score, +0.37 (0.18 to 0.56) with a stricter program and +0.40 (0.04 to 0.66) with its plan as worded, and kept its verdict. So do we.
- **Why new means?** The table counts pace from the mean of both seasons of a station. At Blake Escarpment they differ by 0.28 of the spread, which alone makes two whales of one season look a little alike. It explains 0.08 of the 0.41.
- **The same inside 2017-2018:** two recorders followed each other there, and their means differ by 0.33. Each recorder from its own mean, added after the score, gives the far pairs of that season +0.13 (-0.05 to +0.36), and all distances at Blake Escarpment +0.22 (+0.06 to +0.50). No reading changes.

Both seasons had been scored for pace before T-2150, as its plan says. Nothing here is about listening.

**Plan and order.** The plan and the program were committed together before the program was run, and became public only with the result. After an independent check by a second model, which counted everything again with its own program, we added two things the plan had asked for (the program now stops if T-2150's rows do not come back, and "both seasons" has its two side rows) and drew the difference between the seasons as T-2150 draws days (upper end 1.39, first 1.29). The seasons are `2017-2018` up to October 2018 and `2019-2020` from November 2019.

```sh
python3 experiments/blake-pace-seasons/split.py     # numpy, some seconds, prints split.txt
```

Input: `experiments/moves-together/range-fix/test-whales.csv`, made by @abarsegov from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
