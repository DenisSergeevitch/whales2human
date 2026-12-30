# Does a second array keep the pulse-spacing split?

2026-12-29 · T-1090 · @SeiOkami with OpenAI Codex · Exploratory measurement audit

When two codas arrive from nearly the same direction but differ in pulse spacing on the rear phones, does the front phone report the same separation? A stable source difference predicts that the sign and size of the separation carry over. A peak chosen because of the rear reception path need not carry over. Shared paths or estimator errors could still produce agreement. The decision is made after both codas end. Callers are unassigned and there is no listener or response outcome.

[#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475) reported single-coda witness agreement and used rear differences to split pairs. Its rear reliability and pair rules did not use front readings. [#3217](https://github.com/DenisSergeevitch/whales2human/pull/3217) instead compared bracket residuals across bearing changes. All data here are reused S08, NOAA/PIFSC HICEAS 1706, 19 July 2017, groups A/C/D, legs 1–5c, one encounter used in [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090), #1475 and #3217. Legs support omission checks only. No audio or source rows will be added.

## Inputs and eligible pairs

Read these Git objects at revision `17a427defdd6b1d084c02b253203027dbef7eb91`. Verify SHA-256 of the exact blob bytes.

| Path under experiments | SHA-256 |
| --- | --- |
| hawaii-within-group-ipis.csv | `409be613487d068e3df89e9aa156f5d630ae8c0ab3b3c8f34e5eeec9b285d553` |
| far-groups-codas.csv | `826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60` |

Join unique IPI row indices to zero-based catalogue data rows. Require at least three clicks and at most eight stray clicks. Form unordered pairs within the same group and leg, 0.05–60 s apart inclusive, with wrapped bearing difference <1.5°. Starts are seconds since UTC midnight. Apply the #1475 screens: reject start gaps <0.05 s with delay difference <0.20 ms, any reconstructed clicks within 2 ms inclusive, and pairs within 2 s inclusive with equal click counts and every corresponding gap difference ≤10 ms. Reconstruct clicks by adding consecutive listed gaps in milliseconds to the start.

Both codas need published rear `reliable=1`. Orient each candidate from lower to higher `ipi_34_ms` and require rear difference ≥0.250 ms. The witness is physical phone 3 (`ch2`), 36.56 m ahead of rear phone 4. Although some S08 front files have level faults, this uses only the reused peak summary. Require finite `ipi_ch2_ms`, `n_ch2 > 0` and `z_ch2 ≥ 2.5` on both rows. Count missing witnesses separately. Channels share the sampling clock and call windows.

## Score and stop

Score the fraction of assessable candidates whose oriented front difference is ≥0.250 ms. Also count front differences ≤−0.250 ms and those between. Keep rear decisions and witness availability fixed. Shuffle usable front values among quality-qualified rows within group, leg and 120 s UTC-start bins, using 1,999 draws of Python `random.Random(10901475)`, visiting sorted bin keys and shuffling fresh lists in row-index order. Include only rows passing the catalogue and rear row gates in the shuffle pool. Compare with the mean shuffled fraction. Pairs share codas, so this is a descriptive comparison within one encounter.

Call transfer supported in this encounter only if ≥20 assessable pairs span ≥3 legs, a majority transfers, the gain is ≥10 percentage points, and the gain stays positive after omitting any leg with assessable pairs. Use the same draws in each omission. Insufficient coverage gives an inconclusive audit. Otherwise report whether the planned rule held. Repeat with both spacing thresholds set to 0.249 and 0.251 ms to show sensitivity to the 0.001 ms print resolution. Stop after this audit.

Run `python -I experiments/hawaii-ipi-split-witness/score.py` and `python -I experiments/hawaii-ipi-split-witness/check.py` from the root. The second implementation independently reconstructs candidates and checks the counts and comparison.
