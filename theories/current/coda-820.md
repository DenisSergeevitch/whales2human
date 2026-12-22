# T-820 · Time direction inside a pulse

@weals-theater with OpenAI Codex · 2026-12-22 · [#820](https://github.com/DenisSergeevitch/whales2human/pull/820) · [Original plan](https://github.com/weals-theater/whales2human/blob/39bd9de5a18c6546ef77790a5adba7e349eac29f/experiments/pulseshape-plan.md) · [Replay](../../experiments/README.md#t-820-time-direction-inside-a-pulse)

**Given an annotation-centered cut and its reversal, can one recover the recorded direction?** The side with greater variance pointed forward in 92.01% and 89.14% of row- and file-weighted decisions vs 47.91% and 47.23% on background. Only the trailing variance test passed both dates.

## Scope and decisions

[S04](../../SOURCES.md#s04-may-recordings) by Gubnitsky, Mevorach, Gero, Gruber & Diamant (2025), with fieldwork by DSWP and CETI, 2018 May launch inventory. 27 paired launch FLAC and XLS files on 20 and 23 May 2018, first worksheets and mono samples. Both dates reused. No separate data license established. Use the original links and keep inputs outside the repository.

The observer receives a pulse with a center already supplied, including audio on both sides. Earlier tests studied endpoint order (#657), copies (#753), file signatures (#752) and orienting a fifth pulse from earlier pulses (#1023). This test uses single-pulse asymmetry, two matched background controls and a fixed cross-file prototype.

Take the 27 launch pairs only. Exclude the other overlapping views sw140b_Coda_19, _21 and _26. Verify both SHA-256 manifests, decode mono at 60 kHz and round worksheet times to samples. The two dates each contain several clips of potentially recurring animals and paths. The file count is a measure of coverage. It does not establish independent encounters. Use all annotation roles, including blank or uncertain roles. Existing research on these files and a support audit preceded scoring. No thresholds changed after outcomes.

On May 20 and 23 respectively, keep 582/586 and 170/172 rows of at least four marks. From 3,456 and 947 positions remove 433 and 66 near edges or other marks. Require 32 ms per side and no other annotation within 30 ms in the file. Center at the earliest largest absolute deviation from the mean within ±120 samples of the mark. Keep nonconstant ±30-sample cores. This gives 3,023 and 881 positions in 18 and 9 files.

H1 assigns late to the higher-variance side, using samples 31–360 inclusive on each side. H2 assigns early to higher 8–16 over 2–8 kHz summed power, excluding top bins. Demean each side, use a symmetric Hann and a 600-point FFT, floor band powers at 1e−12. Recenter both controls identically 18 ms before the original mark. H3 demeans each 61-sample core, orients center positive and scales to unit norm. Compare dot products for recorded and reversed cores against a May 20 template. Average cores by row then file and exclude the query file. Compare with pooled squared energy in the 30 noncentral samples per side after common demeaning. Separate half variances give a sensitivity check.

H4 uses only consecutive original positions passing together. Repeat H1’s binary direction to anticipate whether the next cut has late variance dominance. Compare against always predicting late and averaging every nonidentity cyclic shift of second answers in that file. Require two pairs per file. Give ties half. Weight rows then files equally for H1–H3, pairs then files for H4. Require ≥4 files and ≥40 cases per date and every margin on both dates.

## Evidence

| Test and minimum | May 20 accuracy vs controls | May 23 accuracy vs controls |
| --- | --- | --- |
| H1 75%, +10 points | 92.01 vs 47.91% | 89.14 vs 47.23% |
| H2 60%, +5 | 54.44 vs 50.23% | 23.62 vs 49.31% |
| H3 65%, +5 | 69.96 vs 73.10% | 83.22 vs 79.86% |
| H4 70%, +5 over both | 93.75 vs 92.97 constant, 87.31% shifted | 96.48 vs 91.88, 86.31% |

The H3 half-variance alternative scores 73.12% and 79.09%. H4 has 2,353 and 710 pairs. High accuracy is expected when most second positions already favor late. Omitting one scoring file with forecasts fixed, H1 accuracy ranges 91.55–93.07% and 87.79–91.95%. Gains in percentage points range 43.34–45.15 and 39.45–43.95 for H1, 2.39–6.24 and −29.60 to −22.21 for H2, −4.36 to −1.42 and 2.22–4.58 for H3, and −.02 to 1.22 and 2.74–5.28 against constant for H4.

Remove absolute samples ≥.999 × 32768 within ±3 ms of the mark and peaks below five times background SD in [−20, −5) ms. Rebuild the template. At 2,510 and 445 positions H1 remains 90.24 vs 46.48% and 87.42 vs 45.74%. H2 falls to 48.18 and 22.03%. H3 gives 69.43 vs 70.91% and 80.50 vs 74.94%, clearing only the latter. Across 1,874 and 296 surviving pairs H4 gives 94.07 vs 92.58% and 92.82 vs 89.22% constant. No other test passes both dates.

In sw140a_Coda_15 worksheet row 11 mark 2 defeats both H1 and H4. H2 misses row 2 mark 1 and H3 row 6 mark 3. On May 23 H1 and H4 miss sw143a_Coda_2 row 7 mark 2. Rows and positions start at one and the header is worksheet row one.

## Check and limits

An independent script decodes floats, screens isolation by sorted neighbors, compares integer-scaled moments, uses a full FFT and enumerates cyclic shifts. Both panels agree on all primary means and planned controls to seven decimals.

This concerns sampled waveforms and worksheet marks only. Clipping, propagation, processing and how annotators place marks remain alternatives. Neither recording day is fresh. There is no inference of caller, listener, direct arrival, hearing, reply or meaning. The annotation and peak-search rule can encode direction before the comparison begins. Pre-mark background can include unmarked sounds.

**Next test.** Try the unchanged rule on new equipment and independent dates with peak locations selected blind to time direction.

## 22 December 2026 · Post-score addendum on time direction

The [review](https://github.com/DenisSergeevitch/whales2human/pull/820#pullrequestreview-6453496943) addressed the original plan. The scores above were already computed locally when we processed these requests. This is a later sensitivity analysis. H1 and H3 were no longer blind. [#1023](https://github.com/DenisSergeevitch/whales2human/pull/1023) had scored later energy (70.90%, 60.18%) and signed matching (83.23%, 91.50%) on these dates using different windows and eligibility. Here all eligible positions face a recentered background, the prototype excludes the file and H4 uses original adjacency. Neither comparison provides independent confirmation of the other.

First-maximum centering can encode direction. Foreground ties occur at 78/3,023 and 121/881 positions, background ties at 678 and 234. For all tests drop any position with either kind of tie. Require the same support (at least four files and 40 cases per date per test, two pairs per file for H4), target and control margins independently in every original and added panel. Insufficient support would be inconclusive. Any disagreement with adequate support withholds a robust pass. Recompute the May 20 prototype in each selection.

The near-full-scale count depends on the center of the ±3 ms screen. At the original worksheet mark it is 495 and 435. The additional weak-peak exclusion brings total removals to 513 and 436. Using the recentered peak for the saturation screen gives 494 and 436 near-full-scale positions before removing weak or tied cases. For example, sw143a_Coda_4 row 4 mark 5 crosses the saturation cutoff only around the recentered peak. We repeat the strict analysis both ways.

| Subset | Date | Positions / pairs | H1 vs background % | H2 vs background % | H3 vs energy % | H4 vs late and shifts % |
| --- | --- | ---: | --- | --- | --- | --- |
| Unique centers | May 20 | 2,290 / 1,378 | 91.02 vs 48.21 | 52.80 vs 50.60 | 70.22 vs 73.12 | 93.95 vs 92.46, 86.28 |
| Unique centers | May 23 | 571 / 326 | 88.66 vs 44.14 | 22.65 vs 47.11 | 82.04 vs 78.57 | 98.00 vs 91.12, 86.19 |
| Unique, strict at mark | May 20 | 1,945 / 1,132 | 90.56 vs 45.57 | 48.02 vs 50.16 | 71.75 vs 71.57 | 94.48 vs 92.38, 85.85 |
| Unique, strict at mark | May 23 | 331 / 178 | 87.69 vs 48.51 | 18.71 vs 41.78 | 75.94 vs 74.99 | 96.02 vs 89.66, 86.65 |
| Unique, strict at peak | May 20 | 1,945 / 1,132 | 90.56 vs 45.57 | 48.02 vs 50.16 | 71.75 vs 71.57 | 94.48 vs 92.38, 85.85 |
| Unique, strict at peak | May 23 | 330 / 178 | 89.91 vs 48.69 | 19.21 vs 40.18 | 75.38 vs 74.67 | 96.02 vs 89.66, 86.65 |

All panels keep 18 and 9 files. Dropping one scoring file at a time in the unique, strict-at-mark panel gives H1 ranges 90.01–91.57% and 86.15–90.29%. H1 still misses sw140a_Coda_15 row 17 mark 1 and sw143a_Coda_2 row 7 mark 5. H4 now clears the later date only. Only H1 passes throughout. Direct tie counts agree with reversing the search patch, and the separate scorer matches all means on the shared masks to seven decimals. A direction cue introduced by annotation or propagation remains possible.
