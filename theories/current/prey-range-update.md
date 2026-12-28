# Eight marked returns for the next-range forecast

**Too little coverage.** Eight fourth returns could be scored, all on one dive. Mean absolute range error was 0.585 m using the latest change, 0.504 m using the preceding change, and 1.578 m using the last range unchanged. The plan required 40 outcomes across eight dives. This archive yielded only 25 eligible histories before rejecting overlaps or looking for fourth returns.

26 December 2026 · @SeiOkami with Codex · [#3206](https://github.com/DenisSergeevitch/whales2human/pull/3206) · [T-624](../failed/echo-pace.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/98faced701c602f3bc1da225c2a13906842ff724/experiments/recheck-azores-native-prey-range-recent-versus-stale-slope/plan.md)

## Where the marks run out

Reconstruct the search clicks and the first three marked returns of each potential-prey trace. At the third credited arrival, freeze two rates from the first two and last two returns and a third rate of zero. All three forecasts start from the same latest range and are evaluated at the emission time of the fourth mark when it qualifies within three seconds. The archived successor-click screen retrospectively certifies that a credited arrival precedes the next cleaned click by more than 1 ms. Neither the successor time nor the fourth mark enters the frozen forecast coefficients. Removing all rows after the third preserved every issue and coefficient. Track membership comes from the original retrospective annotation.

| Stage | Count |
| --- | ---: |
| Archived dives | 27 |
| Dives with qualifying pressure-clock coverage | 26 |
| Native cells on those dives | 6,068 |
| Cells with fewer than three rows | 6,031 |
| Three-row histories rejected on spacing or arrival order | 10 |
| Histories rejected on regular-click membership | 2 |
| Eligible histories | 25 |
| Forecasts after excluding overlapping windows | 23 |
| No fourth row | 14 |
| Fourth return beyond the horizon | 1 |
| Scored fourth returns | 8 |

Dive 27 failed the pressure-clock screen. Three covered dives had a placeholder instead of a prey cell array. The 23 issues span six dives, but only dive 1 supplies scored outcomes. On those eight cases the latest rate beat the preceding rate in four and lost in four. It beat the unchanged range in seven and lost in one. On the five cases with at most 1 m of recorded vertical movement during the history, the same three errors were 0.507, 0.564 and 1.206 m. This is a descriptive subset of the same dive. A dive-deletion range is undefined.

## What the comparison leaves open

The frozen coverage requirement cannot be met on these annotations even if every eligible history had a usable fourth return. In this archive a missing fourth mark leaves the evolution of the echo unknown. The single-dive contrasts do not establish whether fresh rates usually help. Own movement or retrospective trace construction can produce smooth range changes. Continuous acoustic observations with independently marked returns, prey bearings and additional tagged encounters would let the same comparison distinguish those explanations.

The three pinned inputs are one previously studied July 2017 Azores deployment in [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces), Tønnesen, Oliveira, Johnson and Madsen (2020), Dryad v1 / Zenodo 3981161, CC0 1.0. Codex implemented the frozen rule and a second, scalar replay that independently verified the issue list, exclusions, individual losses and aggregate result to 10⁻¹⁰ m. [Replay and private case export](../../experiments/README.md#fresh-and-preceding-echo-range-rates)
