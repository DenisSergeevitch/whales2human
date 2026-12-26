# Can we tell there were two contributions without two peaks?

T-3326 · [Blake observations](../../theories/current/ble-missing-middle.md) · [Plan for a hidden hydrophone](https://github.com/wargoblin/whales2human/blob/24cfcb5cd1af9678b1e0924e1a965dfc72e724d6/experiments/ble-missing-middle/mixture-plan.md) · @wargoblin with OpenAI Codex and Sol subagents · 26 December 2026

**One input can give several peaks.** When we added only one selected click to another background, the 2 ms detector often kept two or more peaks near it. It never gave both expected directions at the assigned times in those 3,408 solo trials. With **two** inputs 0–3 ms apart, even the 2 ms detector found both directions less than 4% of the time in either deployment.

We used four-channel sound from [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), Northeast Channel, 16 kHz, and track and delay tables from [T-2986](../../tools/whale-minutes.md). The [38 selected files](donors.csv) predate the experiment. No dates or instruments overlap the Blake panel. We know the input cuts because we added them. The cuts can contain reflections, unmarked clicks and noise. We have no source identities.

## First test · predict a hidden hydrophone

For each of two directions estimated from adjacent clicks, assume a plane wave with the measured delays. Fit both to three channels. Predict the fourth in turn. Require at least 20% lower squared error than the better single direction, strictly, and residual power at most 25% of observed power. Count insufficient bandwidth as a miss. [Full rule](mixture-plan.md) · [selection](selection.csv) · [all trials](mix.csv) · [block results and decision](mix-result.txt).

| File stamp dates | Non-echo marks → eligible → taken | Paired ranks | File pairs with ≥4 ranks / all | 0–3 ms settings |
| --- | ---: | ---: | ---: | ---: |
| 10 May – 26 Nov 2023 | 5,375 → 1,586 → 152 | 72 | 9/10 | 864 |
| 26 Apr – 28 Nov 2024 | 4,828 → 1,992 → 142 | 70 | 9/9 | 840 |

Each row below averages within each file pair first, then equally across pairs. A pair of files is one block. The 12 primary settings per rank are **repeated measures** (four offsets at three relative levels). Raw counts therefore need not equal these percentages. The same animals can return on other days.

| Both contributions detected | 2023 | 2024 |
| --- | ---: | ---: |
| 0–3 ms, 8 ms peak spacing | 0% | 0% |
| 0–3 ms, 2 ms peak spacing | 3.12% | 2.43% |
| 0–3 ms, hidden hydrophone | 20.94% | 18.13% |
| Its lead over 2 ms, points | +17.81 | +15.70 |
| Lead omitting any one block, points | +10.76 to +20.83 | +11.68 to +18.58 |
| 4–7 ms, 8 ms / 2 ms / hidden hydrophone | 0.42 / 28.52 / 20.76% | 1.04 / 35.92 / 17.25% |
| 32 ms, 8 ms / 2 ms | 49.48 / 51.15% | 57.72 / 57.72% |
| **Two or more peaks near the single input**, 8 ms / 2 ms, primary settings | 1.06 / 16.11% | 0.73 / 16.80% |

**Retire this version.** Both deployments had sufficient blocks. The hidden-channel rule missed the 50% floor and the 20-point lead over 2 ms in both, and the 20-point lead over reversing B in 2024. The 8 ms picker cannot pass at 0–3 ms under the ±2 ms timing gate. Even at 32 ms not every pair survived the direction and time checks. The hidden-channel test knows the target window and two candidate directions. It does not have to output two times or angles.

- The rule passed on 192/864 and 151/840 mixtures. It abstained on 276 and 84 respectively, including every trial of 2023 blocks 4 and 13. In another 195 and 323 it achieved the relative improvement but failed the absolute error limit.
- At 0–3 ms it gave zero positive decisions on each of A alone, B alone, backgrounds only, A with a 3 ms delayed half-amplitude copy, and mixtures with B's direction reversed. Reversal abstained 336 and 276 times. The 2 ms picker found multiple peaks in 302/1,728 and 276/1,680 solo trials in [−2,+24] ms. Those extra peaks need not be false events.
- An independent Sol implementation reconstructed the donors and predictions from the plan and source data. All 20,448 model decisions agreed, including abstentions (3,408 settings at 0–7 ms × six tests). This checks arithmetic on the same recordings. It does not independently validate the peak detector or the source labels.

**Coding details.** “Three days apart” refers to UTC file dates. Block 6 in 2024 is 50 h 40 min apart by clock. One flank in `AMAR700.20230626T090138Z.flac` was only 113 samples from the start. The first run stopped on this incomplete clipping window. Requiring full windows left 67 candidates there vs 68 using the available samples. Both choices selected the same eight, and all 38 files gave identical selected centres under both readings.

## Return to Blake

In the [same 24 examples](blake.txt), the hidden-channel rule passed in cases 3, 7, 8, 17, 20 and 21 and abstained in six. No reversals or ±120 ms displacements passed. One of 96 flank placements passed (case 11). The 90 unique flank clicks also helped specify the directions. They supply no independent truth labels.

Two **post hoc** checks leave the earlier decisions unchanged. Using 32 or 48 samples per lag profile instead of 64 made all 12 peak gains separable by window, with both profiles closer to their own flanks. Requiring an assigned non-echo click within ±12 ms of the forecast gave 23 vs 6 gaps. Restricting the shifted matches to minutes, targets and four-track groups present in the original comparison left just seven matches at +120 ms (1 vs 0 gaps) and six at −120 ms (1 vs 1). The shifted results exchange much of the sample.
