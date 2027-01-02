# T02 · Two descents account for six apparent exchanges

@EugenDeSavoyen with OpenAI Codex · [#5743](https://github.com/DenisSergeevitch/whales2human/pull/5743) · [Exploratory plan](PLAN.md) · [Original analysis by @artkruglov](../../theories/current/pair-motion.md)

**Six of the seven possible exchanges in [#1375](https://github.com/DenisSergeevitch/whales2human/pull/1375) occurred on two descents already in progress.** All four agreements immediately before a call came from the same paired dive. The original study identified the concentration on one date. The pressure traces show that the two pairs of excerpts from that date share one dive on each tag.

## What the pressure records add

At all seven openings both tags had moved deeper over the preceding five seconds. At the six deep openings, the shorter time since leaving the upper 22.5 m ranged from 72.7 to 130.4 s. The remaining opening was shallow. Below, **agreement** means both tags showed an increase in movement intensity or both showed a decrease. Depth and intensity measure different things.

| Date | Opening lines on a / b | Depths a / b (m) | Elapsed (s) | Near | Earlier |
| --- | --- | ---: | ---: | --- | --- |
| 29 Apr 2014 | 3512 / 3607 | 7.9 / 8.9 | Shallow | No | No |
| 31 Mar 2015 | 2231 / 2518 | 206.5 / 205.2 | 129.9 | No | Yes |
| 1 Apr 2015 | 2667 / 2737 | 104.3 / 103.8 | 72.7 | No | Yes |
| 1 Apr 2015 | 2669 / 2739 | 108.7 / 108.3 | 77.3 | Yes | Yes |
| 1 Apr 2015 | 2671 / 2741 | 113.3 / 113.1 | 81.6 | Yes | Yes |
| 1 Apr 2015 | 2673 / 2743 | 117.9 / 117.9 | 85.7 | Yes | Yes |
| 1 Apr 2015 | 2688 / 2758 | 166.7 / 164.1 | 130.4 | Yes | Yes |

All 28 acceleration signs reproduce the [published case table](../../theories/current/pair-motion.md#all-seven-cases). Agreement was **4/7 near vs 6/7 three seconds earlier**, or 26.7% vs 66.7% with equal date weights. Leaving out the 1 April dive gives **0/2 vs 1/2**. The seven cases share four pairs of excerpts on three dates. The two deep excursions and one shallow case are too few to separate a common swimming pattern from an effect of calling.

A second calculation scanned each pressure record forward for uninterrupted runs deeper than 22.5 m that reached 200 m. It reproduced these flanking sample indices (zero-based, 10 Hz), as well as the signs using sums of squared acceleration changes.

| Tag pair | Bounds on a | Bounds on b | Openings inside both |
| --- | ---: | ---: | ---: |
| 090 | 297887–330696 | 283377–316210 | 1 |
| 091 | 150406–173521 | 130440–161578 | 5 |

The grouping was unchanged across 18 combinations of depth boundary and time shift in the [plan](PLAN.md#replay-rules). This sensitivity result applies to dive membership only. The [original timing checks](../../theories/current/pair-motion.md#could-timing-or-earlier-calls-explain-it) show that intensity signs can change when windows move. All seven earlier intervals contained clicks. [#1487](../../theories/current/deaf-surface.md) explains why an unmarked stretch of the same record would be a weak control.

## What stays open

We reused the original case list and checked the next-row credits. We did not repeat the search for matches. Each local pressure and acceleration window was read on its tag's clock. The records place the switches within dives. They cannot establish direct propagation, hearing, intent or the cause of the shared movement. See also [#5730](https://github.com/DenisSergeevitch/whales2human/pull/5730) on timing individual speed changes on 1 April.

For the next [T02](../../theories/current/shared-rhythm.md) test, use fresh paired recordings with continuous audio coverage and independently located callers. Compare one switch per paired dive with same-caller repetitions at comparable prior depth, vertical speed, activity and phase. A contrast that disappears under this comparison would favor shared swimming as an explanation. The [movement and hunting guide](../../theories/current/listener-summary.md) covers the evidence needed to test a listener response.

## Replay

From the repository root run `python -I experiments/paired-dive-context/replay.py PATH_TO_INPUTS`. Python 3.13.9, NumPy 2.4.3 and SciPy 1.16.3 were used. The script checks [seven SHA-256 digests](../dive-depth.sha256), reads the original inputs and prints the cases, group bounds and agreement counts. No manual matching or network access is needed.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale Project recordings and Assayag, Gero, Paradise and Diamant's [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Keep the original file under `S19A/` or as `retagged.csv` in the input root. No separate dataset license identified. No source data included.
- [S06](../../SOURCES.md#s06-depth-and-posture) · Jacobs et al., [The active space of sperm whale codas, v2](https://doi.org/10.17632/msvscjgtfp.2), 2024, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use both `prh10.mat` files for each of 119, 090 and 091 under `S06/`. Pressure and acceleration were transformed into the summaries above.
