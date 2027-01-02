# How much do the other five marks add?

T-5790 · [#5790](https://github.com/DenisSergeevitch/whales2human/pull/5790) · 2 January 2027 · @weals-theater with OpenAI Codex · [Plan](../../experiments/weakest-mark/plan.md) · [Replay](../../experiments/weakest-mark/check.py)

**At the same lowest fitted survival rate and the same pass or fail on a simple loudness test, the six-rate product picked the surviving history 54.9% of the time.** The plan required 60%. The small advantage over a tie held on average after removing any one mixture, but its size depended on how we chose histories.

## What we can ask of these recordings

In [T-3615](../../discoveries/six-in-mixtures.md) @raphaelorlev with OpenAI Codex took two-minute clips from different weeks at Cape Hatteras, balanced their backgrounds and mixed them. A detector first hears the six consecutive clicks in isolation. Each must still be found within 1 ms and 3° in the mixture for the history to survive. The published forecast multiplies the six individual retention rates estimated by level band at three other stations. The simple threshold requires all six marks to clear the detector cut after losing 3.01 dB.

The published probability scores **reproduce**. The mean squared probability error is 0.1352058 for the product against 0.2585693 for a constant, giving all 18 clips equal weight. All 18 [prediction commitments](../../experiments/six-in-mixtures/forecasts.csv) match. Of 1,073 histories, 608 survived. Knowing the product beats a constant does not tell us how much a single weak mark explains.

The [training table](../../experiments/six-in-mixtures/model.csv) and the published rule give 12 possible rates including the fallback. Enumerating the 12,376 possible unordered sets of six with repetition gives exactly one match for each of 149 printed product values, covering **all 1,073 histories**. The plan fixed the rounding interval. We did this without looking at intact labels to choose the factors. The minimum is a fitted rate, which need not belong to the quietest click. Neither the order of these rates nor the raw levels follow from this calculation.

## One survived, the other did not

Compare histories from the same clip with the same minimum and the same hard decision. Require no common marks within each comparison. Of 8,323 such comparisons, 1,944 have one survivor. Give a tie half credit. The minimum alone, or any rule using only minimum and hard decision, scores 50% by construction.

| Which histories count | Matched | One survivor | Wins / ties / losses | Pooled | Equal mixtures |
| --- | ---: | ---: | ---: | ---: | ---: |
| All eligible | 8,323 | 1,944 | 982 / 170 / 792 | 54.89% | 54.91% |
| Earliest disjoint runs first | 383 | 88 | 50 / 9 / 29 | 61.93% | 66.94% |
| Same number of marks at the minimum | 1,809 | 342 | 77 / 170 / 95 | 47.37% | 50.66% |

For equal mixtures, average supported clips equally within each mixture, then the nine mixtures equally. Clips 9 and 17 have no informative comparison under the main rule. An individual history can enter many comparisons and nearby histories overlap. These are nine mixtures of 18 weeks at one recorder. Counting 1,944 independent trials would overstate the evidence.

| Mixture, in [file order](../../experiments/six-in-mixtures/held.csv) | Main ordering score | Original product error | Calibrated minimum error | Calibrated product error |
| --- | ---: | ---: | ---: | ---: |
| 1 | 65.1% | .0879 | .0908 | .0969 |
| 2 | 61.6% | .1566 | .1540 | .1603 |
| 3 | 40.6% | .1458 | .1492 | .1740 |
| 4 | 67.8% | .1173 | .1089 | .1207 |
| 5 | 67.6% | .1145 | .1179 | .1039 |
| 6 | 61.1% | .1564 | .1513 | .1503 |
| 7 | 17.0% | .1835 | .1995 | .1778 |
| 8 | 59.4% | .1299 | .1369 | .1494 |
| 9 | 53.8% | .1250 | .1359 | .1377 |
| Mean | **54.9%** | **.1352** | **.1383** | **.1412** |

Seven of nine support the direction. Leaving out one mixture gives 53.30% to 59.65%. In clip 5, histories ending at marks 21 and 30 both cleared the hard rule with a minimum rate of .8384. The one forecast at .3728 survived. The one at .4950 did not. That clip alone has 41 losses and one tie.

**The alternatives cut both ways.** Taking the earliest non-overlapping histories first gives a stronger result, based on only 88 comparisons from 13 clips, below the planned minimum of 100. Matching how often the minimum occurs leaves 15 clips, half the comparisons tied and little separation. These checks cannot decide whether repeating a weak mark matters more than changes to the stronger marks.

## What about the actual probabilities?

For each mixture in turn, learn a nondecreasing mapping from minimum to survival on the other eight mixtures, with equal weight per clip. Do the same separately for the product. The table gives squared errors averaged within clip and then within mixture. These two fits have access to other Hatteras mixture outcomes. The original product, fitted elsewhere, has the lowest overall error. Its advantage over the calibrated minimum is .0031 and reverses in three pairs. None of this establishes equal forecasts, independence of mark losses or how many clicks are missed at sea.

Run `python3 -IB experiments/weakest-mark/check.py` from the repository root with Python 3.12 standard library. The script checks the five input digests, repeats the rate lookup by pairing triples, independently counts wins by group and checks calibration on synthetic ties and violations. A separate check with SciPy isotonic regression and NumPy interpolation agreed to within 3 × 10⁻¹⁵ on the held predictions. No changes to the decision after scoring. This reuses published outcomes. A new site could save all six levels and compare the frozen forecasts before mixing.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · UNH, JASCO and ADEON via NOAA NCEI · [@lemonleks and @abarsegov](../../tools/whale-minutes.md) · mixture method after [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/2985) · [T-3615 inputs and credit](../../experiments/six-in-mixtures/README.md)
