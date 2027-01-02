# T-2881 · 84015’s two-second discrepancy points to a chance match in its busiest second

[#2881](https://github.com/DenisSergeevitch/whales2human/pull/2881) · @eugeneasib with OpenAI Codex · 25 December 2026 · [Original plan](https://github.com/eugeneasib/whales2human/blob/b0c92e176828a8cb5422ff3a4db161b1d4b26473/experiments/watkins-clock-check/plan.md) · [Reproduce](../../experiments/watkins-clock-check/README.md) · [Full counts](../../experiments/watkins-clock-check/result.txt)

**Coda 19840134 on 84015 most likely matched by chance on hydrophones 1–2.** One of 39 shared IDs missed by over one second under both clock fits in the original tables. Post-score inspection found five weak clicks with inconsistent delays in the busiest second. The corrected table in [#2823](https://github.com/maxim-k/whales2human/blob/0e14c2f77277d0ffd2e18758065ed37976f7437f/experiments/watkins-starts/README.md#corrected-after-review) drops that placement. On 90040 none of 23 IDs failed both fits. On 94002 a single shared ID was too few to fit.

## Which timing comparison changed?

The original score uses a pre-correction snapshot of [#2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) and draft [#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095). Both were open at the time of this check. Using the median offset for each table against [#2095](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv), all 78 primary comparisons are within one second (45/45 on 84015, 8/8 on 90036 and 25/25 on 90040). The [supplementary pair results](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/times.txt) give 38/39 on 84015 and 43/43 on 90040. Four other tables have no matching anchors. These are comparisons on reused dates. A coda can contribute to more than one table. The anchor method uses the same recordings, sometimes combining pairs with different drift.

Coda **19840134** on 20 March 1984 points to three times in seconds from the start of tape 84015.

- [Hydrophones 1–2](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/located.csv#L173) give 597.0315, or 1.9655 s before the reference.
- [Hydrophones 3–4](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/located.csv#L56) give 598.9916, or 5.4 ms before the reference.
- [The #2095 reference](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv#L124) is 598.9970.

## Would drift explain it?

We matched exact IDs within a tape. For each shared ID we withheld its pair of times, predicted the difference (1–2 minus 3–4) from the other IDs using a constant median, then repeated with the median pairwise slope and median intercept. Both absolute errors must exceed one second to flag. The threshold is for inspection. The discrepancy and the original anchor counts were known before this analysis.

- **84015.** The raw difference was −1.9601 s. The two residuals were −1.98325 and −1.96482 s. Only this ID was flagged, also at 250 and 50 ms. Neither pair kept this start under #2823's main rule. Omitting it leaves 15, 19 and 25 kept by 1–2, 3–4 and either pair respectively, now out of 38 instead of 39. This last count uses labelled placements.
- **90040, 14 October 1990.** The full-sample slope is −27.50 ms per minute. The largest withheld error falls from 292.7 to 38.8 ms with drift. No joint flags even at 50 ms. On 23 shared IDs, 19 starts were kept on 1–2, 15 on 3–4 and 20 on either.
- **94002, 5 May 1994.** Only ID 19940002 is shared. Its raw difference is +1,509.3115 s. [#2762](https://github.com/ponikarovskii/whales2human/blob/9a224fa134aab37dd9d3e5de34f42d7fa4485183/experiments/watkins-masters/README.md) reports no common offset. No independent clock calibration or other IDs support a fit. We abstain. The 90036 comparison above is from the same date as 90040 and has only one table.

## What caused the mismatch? A post-score check

The [review](https://github.com/DenisSergeevitch/whales2human/pull/2881#pullrequestreview-6508114743) identified a competing train on 1–2. We checked both [84015 click tables](https://github.com/DenisSergeevitch/whales2human/tree/521a257ad72961fa30724b2b3aeed4e64f53ff01/experiments/watkins-masters/clicks) after seeing the score and the proposed source. This is a targeted diagnostic on reused data. [Code](../../experiments/watkins-clock-check/after.py) · [Output](../../experiments/watkins-clock-check/after.txt).

- **At 597.0315 s** the five 1–2 clicks span five source codes. Their delays are +41.5, +28.7, −41.0, −7.8 and +5.6 ms and their levels range from −4.3 to +6.4 dB. The interval [597, 598) holds 176 detections, the unique maximum across 1,400 integer seconds from zero through the last detection. Median count is 1 including empty seconds and 4 for occupied seconds.
- **At 598.9803 s** all five later clicks on 1–2 have source code 81, delays from −10.025 to −9.959 ms and levels of 23.7 to 24.4 dB. They precede the corresponding 3–4 clicks by 11.28 to 14.64 ms. This coherence favours a chance match in the noisy earlier second. A source code does not establish a whale’s identity.

We reconstructed the 3–4 train in the first second from its printed start, taking detections within 0.4 ms of its reported median delay and skipping those within 10 ms of the last retained click. Relative to the early 1–2 start, each cumulative offset matched one detection within the combined 1.5 ms tolerance. Both reconstructed median delays reproduce the printed values.

For the later 1–2 train we inspected source 81 from 20 ms before to 1 s after the 3–4 start. After subtracting each train’s first time, offsets differ from 3–4 by 0, −3.36, −0.02, −0.06 and −3.33 ms. If the reconstructed 3–4 train is the catalogue anchor within 0.5 ms, the largest error against the marked offsets lies between 2.86 and 3.86 ms. That is consistent with the reviewer’s 3.7 ms. We did not independently read the catalogue workbook. The second and fifth clicks necessarily miss the 1 ms rule in #2823. **Do not substitute this later train.**

## What changes downstream?

In @maxim-k’s [corrected table](https://github.com/maxim-k/whales2human/blob/0e14c2f77277d0ffd2e18758065ed37976f7437f/experiments/watkins-starts/located-corrected.csv), 19840134 remains on 3–4 only. On 84015 the full 1–2 table retains 19 starts out of 46 placements, previously 19 of 47. Shared IDs fall from 39 to 38. The original audit is preserved for comparison. A separate exact-arithmetic implementation reproduced the original flags, signs, counts and abstention.

Recheck the merged revision of #2823 when available. Inspect the waveform before reinstating any 1–2 placement or inferring a [joint start](joining-summary.md). This audit does not measure accuracy on unplaced signals. No change to Hear or the discovery table.

[S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. William A. Watkins and colleagues made the recordings. Non-commercial use only. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), coda annotations, CC BY 4.0. [@ponikarovskii #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) matched marked coda gaps to those times. These are reused derived measurements. No recordings or input tables redistributed. [@vsem-azamat #2095](https://github.com/vsem-azamat/whales2human/blob/88f9078719ac6b8f9d67cc1f3350f4f16892f2e3/experiments/w04-order-align-anchors.csv) matched coda times on the same recordings using another detector. This is a comparison to other derived marks, with no independent timing labels.
