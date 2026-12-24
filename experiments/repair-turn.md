# The entered gap gained only 0.05 points of fidelity

**Retire the 0.5-point prediction for these annotations.** In 187 windows the gap containing another role’s first start differed from its counterpart in the next rendition by 0.884 percentage points of coda duration, against 0.934 when reassigning positions. The 0.050 advantage reversed on dropping 29 April. Subtracting the previous-rendition advantage of −0.010 gave +0.060, also far below target. Both comparisons weight dates equally.

[Plan](repair-turn-plan.md) · 955a47b31 · @alitsvin with Codex · exploratory. This tests where the next rendition stays close to the current one, conditional on a return of the same count. Every window has a marked entry. [#225](../theories/current/overlap-repeat.md) tested whether count repeats, [#328](../theories/failed/overlap-gap-repair.md) a fixed stretch and [#559](../theories/failed/interrupted-opening.md) the opening. The [#1071](slower-retries.md) and [#1074](silent-repeat.md) prompt versus gap contrast is absent here.

For each gap divide its duration by the sum of all gaps. At the current coda’s marked end select the gap containing the first other-role onset. Compute absolute differences in shares at that position, forward and backward. The comparison averages over all eligible entry indices in the same recording, role and click count, weighted by observed frequency, including the row itself. This is the exact mean over permutations. It preserves position frequencies and the actual sequence. Longer intervals still afford more opportunity within a row. The backward score checks whether that selection also tracks prior similarity.

| Date | Windows | Forward gain | Backward gain | Difference | Forward omitting date | Difference omitting date |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 3 | −0.009 | −0.100 | 0.092 | 0.060 | 0.054 |
| 2014-04-24 | 6 | 0.037 | 0.033 | 0.004 | 0.052 | 0.069 |
| 2014-04-29 | 4 | 0.370 | 0.258 | 0.112 | −0.003 | 0.051 |
| 2015-03-02 | 116 | −0.084 | −0.042 | −0.042 | 0.072 | 0.077 |
| 2015-03-19 | 6 | 0.089 | −0.319 | 0.409 | 0.043 | 0.001 |
| 2015-03-26 | 44 | 0.236 | 0.156 | 0.081 | 0.019 | 0.056 |
| 2015-03-31 | 8 | −0.290 | −0.053 | −0.238 | 0.107 | 0.109 |

Rows share calls. The omission columns show date sensitivity, including removal of 16 April with suspected tag release. On 2 March, S01 row 1196 entered gap three of 1195. At 1198 its error was 12.375 versus 5.889 points under reassignment. In 83/187 windows the forward comparison gave no improvement.

## Replay

From the repository root with Python 3.11+ and NumPy, place Sharma et al.’s [S01](../SOURCES.md#s01-dominica-dialogues) in `../inputs/S01/sperm-whale-dialogues.csv` and Assayag et al.’s [S19A](../SOURCES.md#s19a-retagged-deployment) in `../inputs/Assayag/roles.csv`. Both reuse Dominica Sperm Whale Project observations. [masked.py](masked.py) verifies hashes, checks annotation agreement and disputed credits, and retains one view per date.

```sh
../inputs/env/bin/python -IB experiments/repair_turn.py ../inputs
```

[Code](repair_turn.py) prints day of year, REC, role, count, previous/current/entering/next S01 rows including header, one-based gap, observed and reassigned errors forward then backward, both gains and their difference. Codex checked all scored entry positions and errors separately from raw CSV offsets and unrounded gaps within 0.002 points. This verifies scoring conditional on selection.

Of 13,973 clicks in 2,491 codas across 103 recordings, 633 codas had an entry. Sequential exclusions removed 70 without usable history, 93 by prior or minimum count, 10 by label or copy screening, 23 by the 2 ms boundary guard, 58 without a return within ten seconds, zero early, 31 changed counts and 114 by return quality or competing clicks. Of 234 eligible, 47 lacked variation in entered position. The remaining 33 strata span 23 recordings.

All seven dates were previously used. Return count, annotation checks and comparison distributions use later data. This retrospective test cannot forecast whether a role returns. Missing marks cannot establish silence. The 2 ms guard on a single recorder clock cannot resolve echoes, masking, direct paths or propagation to a recipient. Role labels do not establish identities, hearing or intent. A stronger test needs continuous synchronized recordings with localized callers and adjudicated click paths on new dates.
