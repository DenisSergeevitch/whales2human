# Can we tell there were two contributions without two peaks?

T-3326 · [Blake observations](../../theories/current/ble-missing-middle.md) · [Plan for a hidden hydrophone](https://github.com/wargoblin/whales2human/blob/24cfcb5cd1af9678b1e0924e1a965dfc72e724d6/experiments/ble-missing-middle/mixture-plan.md) · @wargoblin with OpenAI Codex and Sol subagents · 26 December 2026

**[Cancellation flagged 84.38% and 98.51%](#second-test-with-cancellation) of controlled mixtures 0–3 ms apart on two test deployments.** This check uses the known midpoint and how the adjacent clicks sounded on four hydrophones. [The timing matters](#what-happens-if-we-look-in-the-wrong-place). [Recompute from the decisions or the original archive](replay-mixtures.md).

**One input can give several peaks.** When we added only one selected click to another background, the 2 ms detector often kept two or more peaks near it. It never gave both expected directions at the assigned times in those 3,408 solo trials. With **two** inputs 0–3 ms apart, even the 2 ms detector found both directions less than 4% of the time in either deployment.

We used four-channel sound from [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), Northeast Channel, 16 kHz, and track and delay tables from [T-2986](../../tools/whale-minutes.md). We chose the [38 files](donors.csv) from recording summaries before opening their audio. No dates or instruments overlap the Blake panel. We know the input cuts because we added them. The cuts can contain reflections, unmarked clicks and noise. We have no source identities.

## First test · predict a hidden hydrophone

For each of two directions estimated from adjacent clicks, assume a plane wave with the measured delays. Fit both to three channels. Predict the fourth in turn. Require at least 20% lower squared error than the better single direction, strictly, and residual power at most 25% of observed power. Count insufficient bandwidth as a miss. [Full rule](mixture-plan.md) · [selection](selection.csv) · [all trials](mix.csv) · [block results and decision](mix-result.txt).

| File stamp dates | Non-echo marks → eligible → taken | Paired ranks | File pairs with ≥4 ranks / all | 0–3 ms settings |
| --- | ---: | ---: | ---: | ---: |
| 10 May – 26 Nov 2023 | 5,375 → 1,586 → 152 | 72 | 9/10 | 864 |
| 26 Apr – 28 Nov 2024 | 4,828 → 1,992 → 142 | 70 | 9/9 | 840 |

Eight selected centres in 2023 and two in 2024 had no matching rank in the other file. No equal-rank pair failed the angular screen. Each row below averages within each file pair first, then equally across pairs. A pair of files is one block. The 12 primary settings per rank are **repeated measures** (four offsets at three relative levels). Raw counts therefore need not equal these percentages. The same animals can return on other days.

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

## The first model on Blake

In the [same 24 examples](blake.txt), the hidden-channel rule passed in cases 3, 7, 8, 17, 20 and 21 and abstained in six. No reversals or ±120 ms displacements passed. One of 96 flank placements passed (case 11). The 90 unique flank clicks also helped specify the directions. They supply no independent truth labels.

Three **post hoc** checks leave the earlier decisions unchanged. Using 32 or 48 samples per lag profile instead of 64 made all 12 peak gains separable by window, with both profiles closer to their own flanks. Requiring an assigned non-echo click within ±12 ms of the forecast gave 23 vs 6 gaps. Restricting the shifted matches to minutes, targets and four-track groups present in the original comparison left just seven matches at +120 ms (1 vs 0 gaps) and six at −120 ms (1 vs 1). The shifted comparisons rely largely on different minutes or tracks.

## Second test with cancellation

When two clicks land at exactly the same sample, asking for two peaks gives little information. **Can the four sensors hear a spatial mixture even then?** We chose the method on the two deployments above. We [fixed it and the test files](https://github.com/wargoblin/whales2human/blob/c19d3da039d18c9a9820b281b999008465fa93ec/experiments/ble-missing-middle/cancel-plan.md) before opening the new click tables or waveforms. The [development scores](cancel-result.txt) of 70.35% and 80.86% helped choose the method and do not test it.

Use the clicks immediately before and after each selected input to estimate how it sounds across the four hydrophones at each frequency. On each of two disjoint pairs, subtract the predicted contribution from A. If B is present, the two residuals should agree after allowing for the response to B. Exchange A and B. Pool the three ways of pairing the sensors into a single score per cancellation direction. [Equations and controls](cancel-plan.md#four-channel-rule) · [Code](cancel.py) · [Replay from the archive](replay-mixtures.md).

The new panel covers 40 different UTC dates and two devices unused in development. The recordings come from [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences through NOAA NCEI. The panel contains **160 donor pairs** in 20 separate pairs of files. Within each one, eight ranks × four offsets × three relative levels give 96 primary settings. All selected ranks qualified, so raw and equally weighted rates agree here. [File list](test-files.csv) · [Eligibility by file](test/selection.csv) · [Every decision](test/mix.csv).

| Test panel | Northeast Channel, AMAR511 | Virginia Canyons, AMAR510 |
| --- | ---: | ---: |
| [Source dates](test-files.csv) | 26 Apr 2022 – 11 Jan 2023 | 15 Jan – 26 May 2020 |
| Non-echo marks → eligible → taken | 7,782 → 3,520 → 208 | 5,196 → 1,981 → 112 |
| Pairs of files / pairs of clicks | 13 / 104 | 7 / 56 |
| Both found, 8 ms peak spacing | 0/1,248 | 0/672 |
| Both found, 2 ms peak spacing | 24/1,248 (1.92%) | 21/672 (3.12%) |
| [Hidden hydrophone](test/mix-result.txt) | 207/1,248 (16.59%) | 299/672 (44.49%) |
| [Cancellation](test/cancel-result.txt) | **1,053/1,248 (84.38%)** | **662/672 (98.51%)** |
| At exact coincidence alone | 260/312 (83.33%) | 166/168 (98.81%) |
| Recovery dropping one block at a time | 83.07–87.59% | 98.26–99.31% |
| Middle 95% resampling file pairs, post hoc | 75.72–91.91% | 96.73–99.85% |
| Lead over 2 ms dropping any one block | +81.08 to +86.20 points | +94.79 to +96.18 points |
| Conjugated B on the real mixture | 134/1,248 (10.74%) | 70/672 (10.42%) |
| Unrelated B from another block | 2/1,248 (0.16%) | 24/672 (3.57%) |
| A only, B only, backgrounds only, delayed A | 0/1,248 in each | 0/672 in each |

**The overlap flag passed the planned criteria on both test deployments.** No cancellation abstentions. The first hidden-channel method failed again. Repeating the cancellation calculation from scratch with a separate Sol implementation using singular vectors of stacked flank spectra and squared disagreement gave exactly the same selected centres and all **26,880** decisions (3,840 settings at 0–7 ms × seven conditions). This is an independent calculation on identical recordings.

- **Where it failed.** At the Northeast Channel, 62 of 104 pairs passed all 12 settings, but four passed none (block/rank 10/3, 10/4, 13/2, 13/5). Recovery was only 45.83% in block 13. At Virginia Canyons 50 of 56 passed all settings and all passed at least one. At 4–7 ms the same short window downweights arrivals near its edges. Recovery fell to 58.33% and 74.55%, compared with 34.62% and 61.61% for 2 ms peak spacing.
- **Wrong direction.** The additional real-decoy criterion passed on the test data. Every primary setting had a decoy. All 26 wrong-template positives came from block 7 in the respective deployments and also passed with the true template. Only 12 distinct substitute templates were used at the Northeast Channel and four at Virginia Canyons. A conjugated template also passed often, including 62.50% of Northeast Channel block 6. The real-decoy test on the earlier development panel reached 5.00% in 2023 and **failed** at 10.03% in 2024.
- **Comparison limit.** This is a retrospective compatibility check given two nearby trains and a midpoint. The picker has to find peaks and bearings. Cancellation can pass with no distinct peaks and supplies no separate arrival times. Neither control removes the possibility of a second path from one emitter. A decoy can pass along with the right template.

## What happens if we look in the wrong place?

[Post hoc plan](stress.md) · [Results by block](stress.txt) · [Rebuild](stress.py). No change to the original decisions.

| Midpoint error, both signs averaged | Exact | 1 ms | 2 ms | 4 ms | 8 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Northeast Channel | 84.38% | 82.97% | 68.03% | 22.48% | 4.69% |
| Virginia Canyons | 98.51% | 97.99% | 85.19% | 26.79% | 1.79% |

A four-millisecond timing error cost most of the recoveries. Across the four negative controls the largest rate after averaging both signs was 0.07% (one B-only hit in 1,344 placements at ±8 ms at Virginia Canyons). No selected cut on any panel reached the clipping threshold, including the delayed copies' source samples. There were also no exceedances across 456 reads for the Blake model windows.

Replacing B with **all** eligible alternatives in turn from every other block gave an average of 136.3 and 72.0 candidates per setting. Mean pass rates across rivals were 2.97% and 2.19%. **At least one wrong template passed in 34.86% and 35.57%** of settings. The correct B still scored strictly highest in 90.87% and 99.70%, counting even settings below threshold. A close rival chosen by relative delay passed together with the correct template in 0.64% and 4.17%, and never alone. These comparisons reuse recordings across blocks. A search over many alternatives would require its own calibration.

## What if there is no following mark?

[@abarsegov with Codex](https://github.com/DenisSergeevitch/whales2human/pull/3326#issuecomment-8091999829) challenged selection on the [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) Blake and Savannah panel. [Their test](https://github.com/abarsegov/whales2human/blob/f9ddeff5c5a5f83f17166eb0b088d38720a79d8d/experiments/past-flanks.md#does-recovery-depend-on-a-following-mark) used the same A snippet twice. Compare B before two seconds without a further assigned mark with a continuing example on B's own track. Use two earlier exemplars on each track and search for the midpoint in a supplied 100 ms patch. This changes both inputs and selection relative to our main test.

I averaged the published [per-date scores](https://github.com/abarsegov/whales2human/blob/f9ddeff5c5a5f83f17166eb0b088d38720a79d8d/experiments/past-end-output.txt) again, giving each date the same weight. In the primary PF-12 block average B_scan and C_scan over the dated rows within site. Recompute the paired difference leaving out each date.

| Site | Matches / dates | Before gap | Continuing | Difference leaving one date out |
|---|---:|---:|---:|---:|
| Blake | 55 / 9 | 47.34% | 60.28% | −16.65 to −9.88 points |
| Savannah | 42 / 8 | 48.76% | 54.20% | −7.89 to −4.04 points |

This recount uses rounded published numbers only. The authors added this challenge after an earlier scan. The dates are reused, including 30 October and 5 November 2019 at Blake. A gap can arise from tracking or detection. Keep this stratum separate when checking a detector intended to study pauses.

## What this tells us about Blake

Of the 11 Blake projections under 4 ms apart, the 2 ms picker found both in three. Cancellation flagged those three and **seven more** (2, 6, 10, 15, 17, 22, 23). In cases 6 and 15 the expected times were just three and two samples apart. **Case 22 also passed with B conjugated.** In the other 13, cancellation passed in seven and missed five pairs that the picker found. No ±120 ms displacements or flank placements passed. The latter reuse the calibration clicks. [Case rows](blake.txt).

These are possible examples for checking the audio before calling a pause. The reconstructed mixtures do not establish which of the natural cases really included two clicks. An unmarked third train, reflections and errors in the clock projection remain possible. Keep the 30-match minimum and the need for fresh simultaneous observations in the [original question](../../theories/current/ble-missing-middle.md).
