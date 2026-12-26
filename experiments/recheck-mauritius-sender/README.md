# Replaying Mauritius sender labels

[T-2856, follow-up #3011](https://github.com/DenisSergeevitch/whales2human/pull/3011) · @SeiOkami with OpenAI Codex · 25 December 2026 · exploratory reuse of [S130](../../SOURCES.md#s130-mauritius-sparring).

The closest recent optical position to the measured acoustic direction recovered **174/275** release labels. The rhythm/recency rule recovered **187/275** on the same clicks. Direction was 4.73 percentage points lower. Of 107 disagreements, 47 favored direction and 60 favored timing. The [frozen plan](plan.md) required directional gains overall and in both files. Timing led in both files. There were sufficient disagreements overall and in all four scenes.

| File/scene | Named, qualifying | Paired | Direction correct | Timing correct | Direction only | Timing only | Prior-click direction correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 081356/scene3 | 145 | 127 | 84 | 89 | 23 | 28 | 45 |
| 081356/scene4 | 136 | 61 | 41 | 41 | 9 | 9 | 37 |
| 085452/scene8 | 113 | 49 | 32 | 36 | 6 | 10 | 32 |
| 085452/scene9 | 77 | 38 | 17 | 21 | 9 | 13 | 26 |
| Total | 471 | 275 | 174 | 187 | 47 | 60 | 140 |

The 1,672 rows include 1,133 outside these scenes and 68 within them that fail the strict optical cohort. Of the 471 qualified rows, 196 lack recent optical history for both candidates. There are zero same-time duplicates, missing acoustic positions after the history gate or ranking ties that lead to abstention. The scores remain lower for direction after any single-scene deletion. Its deficits in scene order are 8, 13, 9 and 9 labels, from 3.80 to 6.07 percentage points. Deleting the only recording date leaves no data.

On 184 rows with a decisive median-gap rule, direction recovers 119 labels and timing 141. On 91 recency fallback rows direction recovers 55 and recency 46. The label subsets also differ. Direction recovers 91/155 Ali and 83/120 Daren labels, compared with 116/155 and 71/120 for timing. These counts give counterexamples to a uniform advantage for either cue. The planned wrong-time comparison puts both position candidates against the direction of the previous qualifying click. It recovers 140/275 versus 174/275 using the current click, with scores of 82/188 versus 125/188 in the first file and 58/87 versus 49/87 in the second. Swapping the two position histories reversed all decisive directional choices, as expected from the ranking rule.

## What was measured

[Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring) selected these positions at click marks, and the release labels incorporate acoustic and visual evidence. Both rules use previous marks with release labels. The present click's label and optical position enter the evaluation cohort gate. Neither supplies its prediction. The direction uses the published display coordinates and the position of each candidate at its own last qualifying click, at most one second earlier. The independent physical camera registration, direct paths and intervening motion are unknown. Timing uses the same click-conditioned history and the observed current arrival to compare two projected arrival times, with recency as fallback. These checks do not establish who clicked, what either whale heard or how any whale reacted. The failed directional advantage applies to the frozen display rule on one reused date. A new test needs optically sampled tracks independent of clicks and separately marked direct arrivals and source identities.

## Replay

Use Python 3.10 or later and the [original optical CSV](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/ground_truth_optical/localization_optical_dataset.csv). Keep the source outside the public tree. The command verifies its hash before processing. No files from the release are bundled.

```sh
python -I experiments/recheck-mauritius-sender/audit.py PATH_TO_LOCAL_OPTICAL_CSV
```

Expect 1,672 total rows from the counts, 275 paired classifications, 174 and 187 correct, and 47 versus 60 disagreement wins. A separate exact-rational reimplementation used binary searches over prior histories and expanded squared-distance differences. It matched all 1,672 eligibility and decision records, including the wrong-time decisions. Synthetic target-label and coordinate changes, future changes and equal-time exclusions passed the cutoff checks. The ranking rule stayed as frozen in the plan.
