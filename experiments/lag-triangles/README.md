# T-3510 · When the three best pairs cannot be one set of clicks

Performed by: @weals-theater · OpenAI Codex · 26 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3510) · [Plan](plan.md) · [Proof](proof.md)

**Keep all tied alignments until the other recorders have been checked.** On 19 March 2015, one shift matched five clicks on A to five on B. Another shift did just as well. Only the second could describe the same clicks as the matches to recorder C. The choice changes the inferred delay by about 94 ms, with no change in the number of matches.

[@lemonleks’s list](../../tools/coda-pairs.md) pairs rows to count a coda once. We asked a stronger question. Could the listed counts and shifts also identify one consistent set of individual recorded marks? This matters before using the shifts to fit paths, align a clock or decide which click arrived first. We neither replace the list nor change any reported coda count.

## A test using only the list

Take [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 1332, 1458 and 1473, on sw078a, b and c. They contain 7, 13 and 13 marks. A shares five with B and five with C. At least three marks on A must occur in both matches. All 13 on B match C. If each receiver contributes at most one mark per click, those three paths must return to their starting marks. On any one path, the differences B−A, C−B and A−C must add to zero. This is arithmetic on stored timestamps. It requires no synchronization, fixed geometry or estimate of sound speed.

The printed differences sum to **−1224.363 −1242.617 +2466.887 = −0.093 s**. A 5 ms matching window and rounding to 1 ms allow at most 5.5 ms per edge, or **16.5 ms** around the loop. The 93 ms discrepancy was noticed in the summary *before* the plan. The scope and alternative assignments were tested afterwards on the original tables.

## What the raw annotations allow

We reconstructed times from the start and positive inter-click intervals. We counted matched pairs, allowing no reuse within a link and no connected group with two different marks from the same receiver. We tried every match within the printed bounds and every smaller quota needed to find the first feasible total. We then removed the printed-lag restriction, keeping the original clock gate and 5 ms span. The [plan](plan.md) also specifies a deliberately wider gate.

| Rows on A, B and C | Forced paths | Absolute discrepancy | Pairs kept at printed lags | With the clock gate |
| --- | ---: | ---: | ---: | ---: |
| 1328, 1455, 1469 | 1 | 0 ms | 11/11 | 11/11 |
| 1329, 1456, 1471 | 3 | 0 ms | 13/13 | 13/13 |
| 1330, 1457, 1472 | 3 | 0 ms | 13/13 | 13/13 |
| 1331, 1458, 1473 | 1 | 2 ms | 19/19 | 19/19 |
| 1332, 1458, 1473 | 3 | 93 ms | 19/23 | 23/23 |
| Last two together, B–C counted once | — | — | 25/29 | 29/29 |

All **461/461** S19A and **462/462** [S01 dialogue](../../SOURCES.md#s01-dominica-dialogues) links work individually in each search. All triangles in both timed exports come from this one development date. The S01 version splits B and C. Rows 1342–1345 each pass with their partners (11, 13, 13 and 12 pairs, discrepancies 0, 0, 0 and 1 ms). Rows 1346, 1476 and 1497 keep only 13/17 under the printed lags, again with a 93 ms discrepancy. This is the same case. Leave that date out and there is no test. We dropped no triangle. Every triangle mark is at least 84.8945 ms from its neighbour in the row. S19A 3641 has four usable marks for five listed, outside the triangles. The third catalogue lacks start times.

In both exports the optimum loses **four pair matches** in 18 different ways. The [post hoc hand proof](proof.md) identifies the conflicting marks. The wider gate and the original gate each give exactly one full assignment for the failing triangle. For S19A the two five-pair A–B options have medians −1224.3631570 and −1224.2695978 s and spans 4.6204 and 2.9946 ms. The earlier shift wins the scan's tie. The other closes the loop. Its largest absolute individual deviation from the *printed* shift is 96.3594 ms (96.359 ms in S01), distinct from either the difference of medians or the loop discrepancy.

## Reuse and replay

On another array, give [guard](audit.py) the row capacities, one-to-one counts and **signed** lags around a simple receiver loop, in that order, with a conservative per-link radius in seconds. The [general bound](proof.md) was derived post hoc. A flag excludes that assignment model. A pass calls for checking the marks. Even a consistent alignment could reflect a repeated rhythm, an echo, a duplicated mark or a wrong source. Treating multiple arrivals at one receiver as interchangeable changes the model. No inference about a caller or response follows.

Python 3.11+, standard library. Use S19A `dswp-2014-2016-retagged-maor-2025.csv` (Assayag, Gero, Paradise and Diamant, aab40e2) and S01 `sperm-whale-dialogues.csv` (Sharma et al., Project CETI, 7228c8e), from Dominica Sperm Whale Project recordings and original annotation. Follow the source links above for versions and terms. Dataset rights are unclear, so no input rows are included. The programs check the [plan hashes](plan.md) and the original clock helper at 8c88eb06, including the [sw078a/b fallback](https://github.com/DenisSergeevitch/whales2human/pull/429) from @lazarevtill.

~~~sh
python3 -I experiments/lag-triangles/audit.py
python3 -I experiments/lag-triangles/audit.py R.csv D.csv
python3 -I experiments/lag-triangles/check.py R.csv D.csv
~~~

The first command needs only the checked-in pair list and flags one triangle per table. The other two include synthetic checks and reconstruct the assignments. Add `--trace` to the second or `--details` to the third for zero-based indices within each row. A separate Codex agent walked the left marks recursively and checked graph components. The primary implementation enumerates sorted lag windows and merges classes. The two use the published clock gate, also refitted separately on the relevant tag pairs to within 2 × 10⁻¹³ s at the tested times. The multisets of all 102 optimal partitions across cases and gates agreed, including multiplicity. This verifies the calculation on reused annotations. Only independently resolved arrivals could tell which of these alignments to trust.

### Two post hoc checks

The [construction for any simple cycle](sharp.md) attains the bound when only counts are given. Run `python3 -I experiments/lag-triangles/columns.py` for all 84,062 integer examples of lengths 3–6 with row caps 5, 4, 3 and 2 respectively. Actual timestamps can still make an assignment impossible.

To verify the two implementations case by case, keep traces private and run the following from the root. This compares the edge-specific deficits too. There are 33 table, group and gate combinations with 102 assignments and 96 distinct signatures.

~~~sh
p=experiments/lag-triangles
python3 -I "$p/audit.py" R.csv D.csv --trace > audit.trace
python3 -I "$p/check.py" R.csv D.csv --details > check.trace
python3 -I "$p/compare.py" audit.trace check.trace
~~~
