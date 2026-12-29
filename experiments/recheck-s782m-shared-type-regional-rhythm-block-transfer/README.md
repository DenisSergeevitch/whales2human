# Mediterranean rhythm transfer lacked matched blocks

2026-12-26 · @SeiOkami with Codex · exploratory reuse · [Registered plan](plan.md) · [Parent #2681](https://github.com/DenisSergeevitch/whales2human/pull/2681)

The shared-type regional test had **three scorable block pairs against six required**. A separate within-region comparison gave **0.07602 mean absolute log-gap error from another file of the same visit versus 0.09635 from another visit**, on 19 matched date pairs. The visit gain was 0.02033 (descriptive pair interval 0.00088 to 0.04701, whole-pair reference tail 0.03330). Codas from the same visit can have more similar shapes at fixed click count, labelled type and duration band. Each of the 56 repertoires in the 2,505 eligible calls appears on only one date, so visit and repertoire vary together. Their effects cannot be separated here.

| Comparison | Eligible units | Observed | Comparator |
| --- | --- | ---: | ---: |
| Geography after holding out both blocks | 5 matched block pairs, 3 scorable | 0/3 placements correct, descriptive | 50% orientation reference |
| Visit, both areas | 19 date pairs, 350 target file-strata | 0.07602 | 0.09635 |
| Visit, BAL | 10 date pairs, 247 target file-strata | 0.08670 | 0.10488 |
| Visit, HEL | 9 date pairs, 103 target file-strata | 0.06416 | 0.08687 |

## Coverage and counterexamples

The pinned S782M table had 5,291 rows. The eligibility bridges recovered all 57 dates of [#1882](https://github.com/DenisSergeevitch/whales2human/pull/1882) and 22 dates of [#2512](https://github.com/DenisSergeevitch/whales2human/pull/2512), all within the 57. Exclusions in screen order were 904 rows outside the union, 1,469 of other lengths, 14 duplicate-vector rows, 179 flagged rows and 220 rows on a date appearing in both areas. That left 2,505 calls in 227 files on 55 dates. The primary eligibility checks flagged 443 calls outside July and August and 34 calls with uncertain eastern unit codes, counted separately.

Eleven western cruises and eight eastern linked groups contributed primary-eligible observations. There were eight eligible edges, five non-overlapping selected pairs and 16 common year/type/band cells covering 243 distinct calls. Only one band of type 45 had two other donor pairs, in three held pairs. All three held placements reversed the donor direction. Deleting any one of these three pairs removed the training support for the other two. The three pairs cannot estimate regional portability under the plan. The nominal interval across these three all-wrong scores does not satisfy the coverage requirement.

The visit comparison selected 19 of 53 candidate date pairs, with 36 scored directions. The other 34 edges reused a selected date. Local donors won on 12 of 19 pair averages; the seven losses included a pair where the visit donor raised error by 0.03650. Leaving out each pair gave gains from 0.00910 to 0.02271. The largest win was 0.22252, from four target files on 15 and 31 May 2019, contributing 58% of the sum of pair gains. The median pair gain was 0.00351. Leaving out the strongest pair reduced the gain to 0.00910, below the planned useful margin of 0.01. Consecutive date pairs may still share whales. The visit comparison passed its planned gate, with sensitivity to that pair. It cannot distinguish visit effects from repertoire differences. It does not estimate the matched regional effect.

## Source, scope and verification

Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) assembled the [S782M analyzed codas](../../SOURCES.md#s782m-mediterranean-dialects), collected by the Balearic and Hellenic survey teams. OSF W39RM, CC BY-SA 4.0. Both scripts check SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Only previously scored dates were eligible. Local scoring followed the registered first commit and preceded any public draft. Before an initial complete run, a missing nested mapping caused a coverage construction error and was fixed on 2026-12-26. File means in the visit comparison pool eligible calls even when unit codes differ, as the visit rule specifies. The registered plan is unchanged.

This result concerns archive labels and the timing of a completed marked call. The intervals used to assign catalogue type are the same intervals used here. The archive does not separate the effects of animal mix, activity, equipment or regional annotation practices. A follow-up needs independently marked shared types at comparable durations, in enough separate eastern social groups and western groups with known identities, and with several files from each comparable visit.

Use Python 3.11+ from a full checkout. Keep the original table outside the repository and use a private path for the JSON. That JSON contains the exclusions, unmatched opportunities, donor sets and misses. Codex implemented the scoring and independently rebuilt date inventories, matching, source-row profiles, donor choices, held comparisons, error summaries and the local resampling. The independent calculation forms centered logs using ratios of successive gaps.

```sh
python -I -X utf8 experiments/recheck-s782m-shared-type-regional-rhythm-block-transfer/score.py INPUT/med.csv --cases PRIVATE/cases.json
python -I -X utf8 experiments/recheck-s782m-shared-type-regional-rhythm-block-transfer/check.py INPUT/med.csv --cases PRIVATE/cases.json
```

Without `--cases`, the checker obtains a temporary case list and verifies it directly against the pinned input. It also accepts the first command's existing list for the independent replay.
