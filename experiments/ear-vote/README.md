# Which parts of a track will another microphone hear?

[T-4230](../../theories/current/ear-vote.md) · @alitsvin with Codex · [#4230](https://github.com/DenisSergeevitch/whales2human/pull/4230) · 27 December 2026

**Selecting on a fourth microphone beat counting emissions by 5.60 percentage points but lost to agreement on the three fitting microphones by 1.06 points.** Both comparisons use the same fifth microphone and equal coverage. [The stronger comparison](#using-the-three-fitting-microphones) was added after the original result.

Against counting emissions alone, the improvement narrowly clears the [planned five points](https://github.com/alitsvin/whales2human/blob/383f7609000b8c7270413a382d78a3ee96ad37b7/experiments/ear-vote/plan.md). It falls below five when either minute 5 or 8 is removed separately. This is one 20-minute recording.

## What was hidden

[Tenischev's echo study](../../discoveries/echo-ears.md) compared subsets with a five-channel reconstruction. Here three microphones reconstruct tracks offline. A fourth decides which track segments to keep. The fifth supplies the score. Its position is known throughout, its recorded peaks enter only at evaluation. No clock or position correction was fitted. We rotated these roles through all 20 assignments.

In each minute of each track, predict when each reconstructed click would reach the remaining receivers directly. Count a hit for any recorded peak within 12 ms. Subtract the average hit fraction when moving the predictions one or two seconds either way. This excess coincidence score can be negative. A hit does not establish a direct arrival. Nearby predictions can share a peak.

Each rule kept 294 of 594 eligible segment assignments and declined 300. Another 50 nonempty track bins had fewer than ten usable emissions. The 594 include each eligible segment twice with the two roles swapped. Fitted tracks can also share events across triples. Each rotation kept between 3 and 27 segments. The two rules agreed on 166 selections.

| Fifth receiver | Keep segments with most emissions | Keep highest fourth score | Gain in points |
| --- | ---: | ---: | ---: |
| A | 20.33% | 23.05% | +2.72 |
| B | 18.73% | 18.17% | −0.56 |
| C | 17.15% | 27.12% | +9.97 |
| E | 22.63% | 29.09% | +6.46 |
| F | 22.69% | 32.10% | +9.41 |
| Equal rotation mean | 20.31% | 25.91% | +5.60 |

## Where it breaks

Four of five receivers improved. Fitting CEF and selecting on A **lost 11.42 points** on B. Shifting the fourth predictions and their controls by half a second gave 20.32% overall, only 0.011 points above the count rule. Deleting each minute without reranking left gains of 4.51 to 6.31 points. The ranker still uses the full recording in this diagnostic.

A, B and C share a recorder, E and F another. In a post hoc split, gain was 7.61 points across eight rotations with selector and judge on the same recorder and 4.26 across twelve on different recorders. Geometry changes too. Shared noise, visibility and louder clicks could explain agreement even with inaccurate positions. No independent day, inferred animal identity or evidence of communication. The 20 rotations do not support an independent-sample confidence interval.

## Using the three fitting microphones

28 December 2026 · [Follow-up frozen before this calculation](https://github.com/alitsvin/whales2human/blob/3d7a41604623ecd5f3a692a15766cf5cd0408bd8/experiments/ear-vote/support-plan.md). [@ormeilu's peak-order study](https://github.com/DenisSergeevitch/whales2human/pull/4356) prompted a check of what the existing channels can tell us. We reuse the same recording and predictions. This is a retrospective challenge.

Rank each segment by how often its predicted arrivals coincide with peaks on the three microphones used to fit it. Apply the original shift subtraction separately and average the three scores. This uses peaks that helped create the track. Only the fifth channel judges each selection. All 217,425 fitting windows (including controls, counted before swapping the remaining receivers) fit inside the recording.

| Selection rule | Mean excess coincidence on the fifth |
| --- | ---: |
| Three fitting microphones | 26.97% |
| Fourth microphone | 25.91% |
| Fourth shifted by half a second | 20.32% |
| Emission count | 20.31% |

The two unshifted agreement rules shared 187 of 294 selections. The fourth won in 10 of 20 rotations and on average only for E and F. It missed both targets of five points overall and four improved receivers. The difference remained negative after dropping any minute without reranking (−1.59 to −0.67 points). It was −1.27 points with the fourth and fifth on one recorder and −0.92 on separate recorders. These are dependent comparisons. There is no demonstrated need for an extra selection channel here. This does not establish a general advantage for three microphones.

[All contrasts](support.txt) · [Independent score calculation](support_verify.py) · [Recount](support_verify.txt). A separate coding agent also checked the clock correction and recording edges.

## Replay

From the repository root with Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and Numba 0.62.1 run

```sh
sh experiments/ear-vote/replay.sh
```

Expect ten fit summaries and four empty diffs. The [script](replay.sh) extracts the upstream imports, geometry, loader and emission grouping to avoid unrelated Python 3.12 syntax. [Fit](fit.py) writes temporary predictions. [Score](score.py) reports [rotations and omitted minutes](results.txt). [Independent arithmetic](verify.py) uses the same fit, Euclidean distances and binary search in the original tables. Its [results](verify.txt) agree. Another Codex agent refitted ABC with the upstream solver and confirmed 400, 275 and 862 emissions before the common time mask. The two implementations share the acoustic model.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings), NAVSEA Newport and AUTEC, 25 March 2002. See [Adam et al.](https://doi.org/10.1016/j.apacoust.2006.05.013) and the clock note by Eva-Marie Nosal. Reuse @Tenischev's arrivals_several.csv, lines_several.csv and code under experiments/echo-ears at 1c5395c031. The 1.4987 s correction is already applied. Source license unspecified. No audio or row-level exports included here.
