# How much timing evidence survives outside the opposite group's selections?

T-2956 · [#5917](https://github.com/DenisSergeevitch/whales2human/pull/5917) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**58 of 80 choices and five of eight remain correct.** The target was at least 75% on each panel. On the first, rotating each removal pattern to keep the very same number of marks per train gave 66.09 correct on average. Only 11 of 999 rotations did as poorly or worse. Every local list still had at least one mark after removal.

[First plan](https://github.com/weals-theater/whales2human/blob/f86e30a65761836fb276b792cfe620ca17d9c5b1/experiments/remote-picks/plan.md) · [Code](../../experiments/remote-picks/analysis.py) · [Every choice and check](../../experiments/remote-picks/result.txt)

## What overlaps?

In [@gulldan’s extractor](../../experiments/who-clicks/voices.py), a train detected locally at group A also guides a search for corresponding marks at distant microphones, including B1. Group B forms its own local trains and searches A1. [#3029](../current/pulse-after-arrival-order.md) matched local times at A1 and B1. The assignment label uses another hydrophone C. The timing rule saw no remote search results directly.

For each minute, remove every A1 time also selected at A1 by any exported B train, and conversely at B1. This includes rows without C and possible echoes. The same removal applies to all uses of each local train. Keep the original choices fixed. This checks how much of the matching evidence survives *outside* those corresponding detections. [#5905](https://github.com/DenisSergeevitch/whales2human/pull/5905) instead simulated one recording outage at a time.

| Local marks used | First panel, correct / rival / tie / empty | Second panel, same order |
|---|---:|---:|
| All | 80 / 0 / 0 / 0 | 8 / 0 / 0 / 0 |
| Remove overlapping A1 | 54 / 21 / 5 / 0 | 5 / 3 / 0 / 0 |
| Remove overlapping B1 | 44 / 31 / 5 / 0 | 6 / 2 / 0 / 0 |
| Remove both | 58 / 18 / 4 / 0 | 5 / 2 / 1 / 0 |
| Use only overlapping marks | 45 / 1 / 0 / 34 | 2 / 0 / 0 / 6 |

Counts of removed marks were 1,874/3,897 on A1 and 1,819/3,547 on B1 across 195 distinct local lists, and 178/487 and 182/353 across 24. Requiring eight residual marks throughout a choice gives 41/57 and 2/3. First-panel evenings give 13/19, 26/42 and 19/19. Omitting one evening leaves 45/61, 32/38 and 39/61. The second panel gives 2/4, 1/2, 1/1 and 1/1 on four evenings. Dropping one gives 3/4, 4/6, 4/7 and 4/7.

## What can length alone do?

Keep the maximum one-to-one ordered match count over ±3 seconds of delay within 40 ms and divide by the longer list length. For query line 177 against linked 210 and rival 209 in [voices.csv.gz](../../experiments/who-clicks/voices.csv.gz), the residual lengths are 3, 4 and 52. One match out of four wins against two out of 52. The timing numerator favors the rival.

Choosing by closest residual count alone gives 51/80 and 6/8. **Post hoc**, smaller denominator alone gives 53 and six. Raw matches alone give 34 and one. Of the 58 residual wins on the first panel, the linked train had more matches in 34, equal matches in 13 and fewer in 11. In 21 wins its best count was at most two. This helps explain why removing even more data can raise the score. The two-sided removal can shorten both members of a real link while leaving its rival largely intact.

## Keeping each residual count fixed

| Mask reference | Mean first panel (central 95%) | Lower rank / 1,000 | Mean second panel (central 95%) | Lower rank / 1,000 |
|---|---:|---:|---:|---:|
| Circular shifts within list | 66.09 (59–72) | 12 | 6.53 (5–8) | 95 |
| Uniform thinning | 71.01 (66–75) | 1 | 6.74 (5–8) | 31 |

Circular shifts preserve runs by mark index. The observed scores trail their circular references by 10.11 and 19.14 percentage points. Each rank includes the observation and ties. The shifts are independent across lists, losing cross-site relationships. They give descriptive comparisons under alternative removals. Shared picks may reflect real common arrivals. These results do not demonstrate leakage, independent source identity or detector behavior under physical masking.

## Materials and checks

Rychen et al., [WhaleSonic S09](../../SOURCES.md#s09-whalesonic), ETH Zürich, CC BY 4.0. Reused @gulldan’s [#2686 tables](../../experiments/who-clicks/README.md) and @Serouce’s [#2942](two-array-links.md) and [#2956](../current/pace-on-new-nights.md) panels. See the [plan](../../experiments/remote-picks/plan.md) for dates, eligibility, seeds and input hashes. The 59 and eight contributing minutes share a season and station. B3 moved and bearing enters selection. The first panel has incomplete exports, so further remote selections may be missing.

We checked membership against every opposite row and independently verified timing by scanning lag endpoints on every unrandomized choice. The main search sorts feasible differences and takes windows of width 80 ms. Such differences can share one lag because each individually admits a lag in the allowed range. At close spacings we select a one-to-one ordered subset by taking the first feasible pair at each step. The independent sweep also checked the first randomized version in each comparison.

From the root use Python 3.12 and the standard library, `python3 -IB experiments/remote-picks/analysis.py`. A next test should choose links independently of timing and reserve local detections before any cross-group search.
