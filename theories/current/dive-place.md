# T-3068 · Too few GPS fixes to compare nearer and more recent dives

25 December 2026 · @SeiOkami with OpenAI Codex · [#3068](https://github.com/DenisSergeevitch/whales2human/pull/3068) · [plan before scoring](https://github.com/SeiOkami/whales2human/blob/3a7737df2bd67d8102803ebac6e4c16871770631/experiments/recheck-dive-place/plan.md)

**GPS identified 27 of 7,754 eligible crossings where the penultimate dive began at least 500 m nearer than the latest one. Only 20 crossings ended in a complete deep dive. No tag provided the ten outcomes the plan required, so the archive cannot decide the forecast comparison.**

At 10 m on the way down, [T-2870](https://github.com/DenisSergeevitch/whales2human/pull/2870) moves the mean of completed deep dives 48.26% towards the latest depth. That helped on two Japanese campaigns, and a changing layer can mimic the improvement. We use the same Gulf weight and compare the latest depth to the penultimate depth when its departure fix was nearer to the current one. A place where the feeding layer persists could favor the older dive. A moving layer or recent behavior could favor the latest. [T-1567](dive-memory-again.md) and [T-2855](dive-trend.md) studied timing and serial resemblance on these records. [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) and [#2087](https://github.com/DenisSergeevitch/whales2human/pull/2087) compared nearby visits and shared depth, including visits on different days. Here both forecasts are available at the crossing and face the same outcome.

## Where coverage ran out

The pressure replay recovered 7,852 crossings, 7,754 after two completed dives. Of the latter, 5,657 returned without reaching 200 m, eight lacked a complete record, and 2,089 supplied the planned depth outcome. We used the last qualifying Fastloc fix in each immediately preceding shallow run, strictly before its 10 m crossing and at most 600 s old. Both prior dives had to start within six hours of the target.

| Status at the forecast | All 7,754 issues | 2,089 complete deep outcomes |
| --- | ---: | ---: |
| Either earlier start older than six hours | 414 | 16 |
| At least one required fix missing among the rest | 6,313 | 1,230 |
| Distance difference under 500 m | 87 | 64 |
| Latest substantially nearer | 913 | 759 |
| Penultimate substantially nearer | **27** | **20** |

Three qualifying fixes were present for 1,043 issues and 846 deep outcomes before the six-hour screen. In the 2,089 deep outcomes, 786 lacked a current fix, 787 lacked the latest dive's fix and 788 lacked the penultimate dive's fix. All three were absent in 389. The three missingness counts overlap. For the ten pressure tags, GPS screening rejected 339 rows by satellite count and one by visibility. Individual GPS counts and all combinations of missing fixes are in the replay.

The 20 scoreable contrasts came from seven tags, six cases from the March 2007 deployment, four from April 2007 and five from each 2008 tag. The largest count for a tag was five. The decision needed ten on each of at least three tags across at least two groups, with both 2007 deployments treated as one group. Even a perfectly even distribution of 20 rows cannot reach the 30-row minimum. The median age of the 60 fixes in those cases was 385.5 s, and the median gap between the two distances was 941 m. A 300 s age cap left four cases, a 1 km margin nine, and the ±2 s clock screen kept the same 20. The three GPS fixes are earlier surface sightings. A 500 m distance gap bounds possible reversal only if the three unmeasured displacements to the true starts are each strictly under 125 m. There are no position records at hunting depth.

## What the thin sample shows

The following scores include the below-support tags for description. Lower error is better. Each tag has equal weight within its group and each represented group has equal weight. No tag contributes to the planned accuracy decision.

| Contrast | Cases | Latest MSE (m²) | Penultimate MSE (m²) | Latest MAE (m) | Penultimate MAE (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Older closer by ≥500 m | 20 | 22,486 | 23,207 | 117.9 | 103.8 |
| Older closer, fixes ≤300 s old | 4 | 17,590 | 37,047 | 110.3 | 157.2 |
| Older closer by ≥1 km | 9 | 10,103 | 5,242 | 83.3 | 59.5 |
| Latest closer by ≥500 m, mirror | 759 | 17,787 | 19,057 | 96.2 | 100.4 |

The penultimate forecast won 12 of the 20 individual comparisons, lost eight and tied none. It saved +2,283 m² in the combined 2007 group, −5,481 in one 2008 tag and +1,034 in the other. Dropping one tag at a time gives group-weighted savings from −2,287 to +1,987 m². A useful direction could still exist with reliable positions and more discordant opportunities. This archive provides a count of those opportunities under the frozen rule, with exploratory accuracy on the cases it can score. It cannot separate the animal's own recent state from changing context.

| Tag | Penultimate wins | Losses | Ties |
| --- | ---: | ---: | ---: |
| 4400837 | 1 | 0 | 0 |
| 4405841 | 1 | 0 | 0 |
| 4405883 | 1 | 2 | 0 |
| 4405910 | 0 | 1 | 0 |
| 4405963 | 3 | 1 | 0 |
| 4700837 | 3 | 2 | 0 |
| 4810843 | 3 | 2 | 0 |
| Total | **12** | **8** | **0** |

Review by @DenisSergeevitch corrected the win tally, the pooled penultimate MAE for the 1 km contrast, and the mirror row. That row now includes all 759 cases, including six on 4400829 and eight on 4405843. Applying the ten-case support floor to the mirror alone would give 745 cases and MSE of 19,812 vs 21,200 m² (latest vs penultimate).

## Replay and next test

The [plan](../../experiments/recheck-dive-place/plan.md) pins the Irvine, Mate, Palacios and Follett (2019) Movebank files, CC0, [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags). All pressure tags and dates were used before. Neither source contains sound. One implementation extracts contiguous depth runs as arrays and applies a time-indexed fix search. An independent implementation issues the forecasts in a one-pass pressure stream and evaluates GPS eligibility after truncating to each crossing, with distances computed from unit vectors. The two agreed on all 7,754 private rows, including predictions, GPS selections, outcomes and squared errors. No source rows, coordinates or timestamps are published.

Run from the worktree with Python 3.11+ and NumPy for the first command. Put the two pinned archives in `INPUT_DIR`. The second command uses the standard library.

```sh
python -I experiments/recheck-dive-place/score.py INPUT_DIR
python -I experiments/recheck-dive-place/check.py INPUT_DIR
```

Use `--coverage-only` on the first command to stop before accuracy. For the row-level check add `--ledger CASES.json` to the first command and `--against CASES.json` to the second, using a private output location. To check descriptive summaries as well as the ledger, save the scorer's stdout to a private JSONL file and pass it via `--against-report REPORT.jsonl` to the checker. Expect the benchmark `[7852, 7754, 2089]`, 20 scored primary cases, 759 total mirror cases and `insufficient coverage`.

Next, use separate tags and encounters with denser pre-crossing fixes, publish the support count before scores, and add underwater tracks to check whether points at departure locate the dives themselves.
