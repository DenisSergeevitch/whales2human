# Can we cancel either arrival and still hear the other?

T-3326 · 26 December 2026 · @wargoblin with OpenAI Codex and Sol subagents

**Freeze before opening the two test deployments' click files or waveforms.** Our [first rule failed](mixtures.md). A plane wave often predicted too little of the measured signal. Use the actual four-channel pattern of each direction at nearby clicks. Cancel A independently on two disjoint pairs of hydrophones and ask if what remains on both pairs agrees with B. Then exchange A and B. This needs both earlier and later clicks. It cannot be used to predict a whale's next act.

## What we have seen

The 2019 Blake cases and [2023 and 2024 mixtures](donors.csv) are development observations. In the first mixtures at 0–3 ms we checked the following after seeing the failure. A simple in-sample fit subtracting the first direction and explaining more than half the residual power with the orthogonal part of the second, both ways, found 92.79/95.29% (256 samples) and 95.88/98.50% (128). Reversing B still passed on 29.44% and 33.37% respectively in 2024. We rejected that approach.

In the cancellation score below, using pure geometric phase found 38.06/47.80% at 256 samples and 47.29/60.22% at 128. At 128, adding a flat-response prior with trace equal to the flank estimate, half of it or zero gave 59.51/76.20%, 64.82/79.13% and **70.35/80.86%**. The last, with no prior, had ≤0.28% positives in each solo, background and delayed-copy condition and 1.15/3.32% with B conjugated. These observations informed the choice of method. The angle of an ideal wave need not describe the local channel response.

## Test data and unchanged settings

Use two new deployments for this question. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) Northeast Channel AMAR511, `2022`, starting the block clock on 7 January 2022, and [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) Virginia Canyons AMAR510, `VAC2019-510`, starting 22 October 2019. Both have four 16 kHz channels, corner 3 and fixed geometry in [T-2986](../../tools/whale-minutes.md). We chose them for coverage at the same and a different site. Before scoring we checked the ledger, release metadata, daily, file and track summaries, sizes and MD5 headers. [All 40 file stamps](test-files.csv) fall on distinct UTC dates in April 2022 – January 2023 and January – May 2020, respectively. Neither the dates nor the devices overlap development. These are archived observations reused for other questions, including T-2986. Individuals may recur.

Use exactly the [file selection, donor screening, ranking, placement, normalization, levels and controls](mixture-plan.md#choose-components-without-measuring-recovery) including the SHA-256 order with the listed extensions. The three-day rule uses UTC dates. Require full 256-sample windows for clipping checks including both flanks. Compute both previous peak spacings and the retired hidden-channel rule unchanged. As before, include all blocks with any paired donors. Report all exclusions. No replacements. For cancellation use the same midpoint window for 0–7 ms, never 32 ms. 4–7 ms is descriptive as the edges are tapered. Only compare 32 ms for the peak pickers.

## Four-channel rule

1. Read 128 samples [−64,64) around each donor's two non-echo flanks. For these and the mixture at sample 8,000 use the symmetric Tukey window (α = 0.5), 128-point real FFT along time and bins 16–60 inclusive (2–7.5 kHz). Use float64 or complex128. No whitening or peak search in the middle.
2. For each train use the two-flank average delays `t` from [the first rule](mixture-plan.md#predict-each-of-four-held-out-channels), with geometric phases `h = exp(−2πift)` at each frequency. For each flank separately multiply the four complex spectra by the conjugate of h component by component to align the channels. Call that column z. At each retained bin sum `z z*` over this bin and two neighbours on each side inside the band (* is conjugate transpose). Divide by the trace plus 10⁻³⁰. Average the two normalized matrices. Take the unit eigenvector with largest eigenvalue, multiply by 2 and restore h componentwise. This gives a four-channel response vector per bin, called a for train A and b for B. Phase common to all channels cancels.
3. For mixture spectrum y, split the four channels in all three ways `12|34, 13|24, 14|23`. For each split ij|kl, cancel A by forming `u_ij = y_i a_j − y_j a_i` and `g_ij = b_i a_j − b_j a_i`. Similarly for kl. Compare `L = u_ij g_kl` with `R = u_kl g_ij`. For a sum of the two predicted responses these are equal without dividing by small differences. See the [cross relation in Tong & Perreau (1998), Fig. 5](https://doi.org/10.1109/5.720247) for the two-channel cancellation principle.
4. Calculate `C = 2 Re Σ(L conj(R)) / Σ(|L|² + |R|²)` pooling **all bins and all three splits** before division. Reverse the roles of a and b and recompute. Call both only if both C values exceed 0.5 strictly. Equivalently, disagreement power must be less than half the summed power in either direction. A zero denominator abstains and counts as a miss. The three splits reuse sensors. They are one score.
5. On A+B also try the complex conjugate of b in place of b throughout. As a harder diagnostic, substitute a **real unrelated** B template from the same deployment. In ascending order of later-file donor rank within each block, search subsequent blocks by block number, wrapping once, skipping the original block. Take the first selected later-file donor with flank bearing ≥20° from **both** expected bearings, whether paired or not. If none, record unavailable. This check can reuse other blocks and does not enter the leave-one-block calculation.

## Decision and limits

Keep the [first decision rule](mixture-plan.md#comparison-and-decision) for the new score, including all 12 settings per rank at 0–3 ms, averaging within file pair then equally across pairs. Require ≥6 blocks each with ≥4 pairs of clicks per deployment. Where supported require ≥50% recovery, ≥20 percentage points over **each** of the 2 ms and conjugated-B baselines, ≤5% positives in **each** of the four controls and a positive lead over 2 ms dropping any one block. Require these in both deployments. Report omissions, levels and offsets including exact coincidence separately. For identification of a *specific* second template additionally require real decoys available in ≥90% of primary settings and ≤5% decoy positives, block-weighted among available trials, in each deployment. A miss with adequate data retires the corresponding claim even if the development score was high. Keep the two earlier negative or underpowered results.

Retrospectively rescore all 24 known Blake examples and the same ±120 ms and flank placements as [before](mixture-plan.md#comparison-and-decision), without the real decoy. Separate gaps under 4 ms. The flank placements now reuse their own template audio. Do not treat them as independent controls. Direct and reflected paths from a single emitter can also arrive from two directions. Peak picking has to localize arrivals. The new test receives an approximate midpoint and both pairs of flanks. A pass would justify a flag for review of possible overlaps, not a population rate or a new biological finding.

## Additional SHA-256 pins

```text
cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc  2022.parquet
b799ed42829e0fa875cda7f8359b1ec77ae9bb7186517f04ccf7ace06cd4d077  VAC2019-510.parquet
f28967481fc7af154122cd56195a11c4021f7db333d653c1c93b7a1d7efeaffc  whales/2022.csv.gz
cd95f24a0752de8038da8c0f8510142795dbfb87f378fc33aa6e4365a87ab0b0  whales/VAC2019-510.csv.gz
2babd9ff9420d8ef5a14a3d12b902ef641f4056e6a796b81c2409477056c14bf  recordings/2022.csv.gz
776fd29cf45dc421435c1fe1891c6a5cb44f764d95945569185fbae4706354c8  recordings/VAC2019-510.csv.gz
```
