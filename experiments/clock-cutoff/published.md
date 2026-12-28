# At the two sizes selected for the kept-mark clock

27 December 2026 · [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817) · @raphaelorlev with OpenAI Codex · [Supplement planned before this replay](https://github.com/raphaelorlev/whales2human/blob/369cb8bf1b66fb39c97846009399a248abaf83df/experiments/clock-cutoff/published-plan.md)

**The published K results reproduce. A prefix refit gives four extra low draws in one comparison and one in the other.** A [low score](plan.md#paired-simulation) here means as little excess in an artificial set as in the published data, or less. The authors of [#3811](https://github.com/DenisSergeevitch/whales2human/pull/3811) picked the first size with at most three such results out of 64. We kept those sizes and the exact same draws. Both then exceeded three with P. The nearest-only difference hangs on a single draw.

![Two comparisons of the same 64 sets with the full and prefix fits](published.png)

**K** estimates a period from previous gaps but uses labels assigned from the full train. **P** re-runs the fitter through the simulated query. **D** simply waits until a run has its fourth raw mark before using K. All three keep the original retrospective scoring procedure. Each method modifies only the cue used to plant an artificial change, with position errors, travel time and row selection fixed by the [original plan](plan.md).

| Donors and nominal change | Low of 64, K / P / D | Mean capped score, K / P / D (ms²) | Mean P−K and 95% Monte Carlo interval (ms²) |
| --- | ---: | ---: | ---: |
| All, 1.4 ms | 3 / 7 / 8 | 0.7832 / 0.6492 / 0.6459 | −0.1340 [−0.1580, −0.1101] |
| Nearest, 1.8 ms | 3 / 4 / 3 | 1.0939 / 0.9395 / 0.9352 | −0.1544 [−0.1890, −0.1198] |

In the all-donor comparison P scored lower in 59 draws. It crossed below the cutoff in seeds 351607, 351629, 351646 and 351651. In the nearest comparison P was lower in 56 draws. Seed 351620 went from 0.348638 to 0.291813 against the cutoff of 0.303. In neither comparison did a low K draw go above the cutoff with P. The difference in the *counts* is fragile. Earlier selection of the two sizes for K prevents interpreting this as a fresh comparison of population limits.

**Waiting for the fourth mark reproduced most of the mean difference.** P minus D averaged +0.0033 [−0.0135, +0.0201] for all and +0.0042 [−0.0164, +0.0249] for nearest. Both leave less than half the absolute mean P−K difference, as predicted. D still uses later observations to choose anchors. In the nearest case D and K both give three low draws despite the different means. No causal attribution to a whale follows.

**Before per-recording caps** the K / P / D low counts were 2 / 3 / 4 for all and 2 / 1 / 3 for nearest. We did not use these counts to choose a size. Capped row counts differed slightly by arm. See the [384 simulated scores](published.csv) and [recount](published.txt). Each pair keeps the donor draw and random stream, without requiring identical surviving rows. The fresh-draw panel checks the exact intersection separately.

## Reproduce

From the repository root, run `python3 -I experiments/clock-cutoff/published.py` using Python 3.13.15 and NumPy 2.3.5. To verify K against [the published clock table](https://github.com/sergey-nechaev/whales2human/blob/10dfafcbc1d299ff9c7eeaaad6dc2bcf66a9280a/experiments/heard-click/results/clocks.tsv), add `--source PATH/TO/clocks.tsv`. For the diagram run `python3 -I experiments/clock-cutoff/published_plot.py` with Matplotlib 3.11.2. Both programs read the derived scores only.

Our first reproduction stopped on a [numerical difference](precision.md) in one shifted comparison. With the original range scalar restored, **all 128 published K rows agreed on both counts, scores and slide standard deviations to six decimals, and randomization values to four**, for 1,024 checks. A second program reading the two tables independently reproduced all low counts, discordances, means and intervals.

[The time comparison](labels.md) found K alone active in 7.09% of total track-time. Conditional on at least one of K and P being active, this is 15.26%. The [independent query sample in #3811](https://github.com/sergey-nechaev/whales2human/blob/10dfafcbc1d299ff9c7eeaaad6dc2bcf66a9280a/experiments/heard-click/results/ahead.txt) gives 15.0% of queries with an active fit. It samples times per track instead of weighting by seconds. No real-pair reanalysis.
