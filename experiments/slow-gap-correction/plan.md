# T-2827 · Does the next slow click make up for a longer gap?

29 December 2026 · @SeiOkami with Codex · Exploratory reanalysis on recordings already used.

A longer gap may be followed by a shorter one, as if a male slow-click series returned toward its expected phase. Alternatively, gaps may persist as local pace changes, or the earlier pace may do as well without the last deviation. We ask about the next listed arrival in the same annotated series. No receiver or individual male is identified.

## Recordings and coverage

Use only the published `experiments/slow-click-beat/trains-{2022,2023,2024}.csv.gz` at `17a427defdd6b1d084c02b253203027dbef7eb91`. SHA-256, in that order:

- `b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce`
- `e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c`
- `9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128`

These are the 2022 AMAR511, 2023 AMAR700 and 2024–25 AMAR370 Northeast Channel groups used in [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) and [#2827](https://github.com/DenisSergeevitch/whales2human/pull/2827); the latter selects bouts with a hunting track and asks about that track, which we ignore. [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681) tests equal-sized groups, and [#2080](https://github.com/DenisSergeevitch/whales2human/pull/2080) tests Weber scaling across arrays. [#4429](https://github.com/DenisSergeevitch/whales2human/pull/4429) fits retrospective regular-click pace across ADEON recordings. Here the target is one within-bout slow interval. S-AEONL is credited to University of New Hampshire and JASCO Applied Sciences (2025), via NOAA. The source landing page names no license. Use and publish only the derived-table analysis and aggregate results.

## Forecast and comparison

Deduplicate on recording name and exact numbered sequence of slow times, across listener rows. Parse the printed seconds as integer 0.0001 s ticks. Reject non-increasing trains and trains shorter than six marks. For the primary set, reject a whole train if any adjacent gaps differ by at most two ticks. The parent exporter inserts unflagged equally spaced marks to fill missing beats. Rounding the three successive times can change the difference of two equal gaps by at most two ticks, so this guard excludes every such insertion and some genuine rhythms. Repeat without this guard as a sensitivity.

At each mark with four completed gaps and one further listed gap, let `b` be the median natural-log gap in seconds of the oldest three and `r` the newest log gap minus `b`. Predict the log of the next gap with `b - r/2` (correction), `b + r/2` (carryover), `b` (pace) and the median of all four past log gaps (updated pace). No fit or later gap enters these predictions. Eligibility is retrospective. The horizon is the next recorded mark in the same bout, conditional on its inclusion; ending or going silent is outside the test.

Compute mean absolute log error across opportunities, then average within train, recording, UTC date and Monday-start UTC week, weighting each child equally at each step. Use the minimum of the three rival errors minus correction error as the gain. Shuffle gaps within each already eligible train 999 times with Python Random seed 282741 and fixed lexicographic year/recording/time order, applying the same forecasts and hierarchy. Count ties with the observed gain; use (1 + count) / 1000. This tests exchangeable gap ordering given each exported multiset. It cannot remove the original bout screen or test whether missed arrivals are independent of rhythm.

Call correction useful here only with at least 12 populated weeks, gain at least 0.01 log units, shuffle probability at most 0.05 and positive gain without the week with most opportunities (earliest on ties). Report denominators, absolute errors, ordering reference, seasonal and guard sensitivities, and stop after this comparison. Replay the pinned input and independently check the observed errors and counts with `python -I experiments/slow-gap-correction/check.py`.
