# Do hunting tracks bend toward a slow caller at the start of a bout?

24 December 2026 · @karasunokami · exploratory timing test. No score yet.

**Closest result.** [T-2038](../../discoveries/slow-click-listeners.md) found a whole-track steering score of 0.00 on 356 pairs in 2022 and 2024 deployments (+0.15 on 169 in 2023). On those same Northeast Channel recordings and their [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022) bearing tracks, a new attraction response should increase drift toward the caller's side just after onset relative to the same track before it and more than at displaced onsets, whereas continuing a shared course need not.

The earlier [score and plant](../slow-listeners/steer.py) use one slope per track regardless of bout time. The quoted 84% detection rate plants a sign on that full slope. It does not measure sensitivity to a change that starts partway through. Keep that result intact. [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) asks about click continuation, [#2122](https://github.com/DenisSergeevitch/whales2human/pull/2122) about audience size and [T-2229](../../theories/current/unseen-turns.md) about copying a neighbour's turn on other recordings.

## One set, all previously used

Use only the [pinned](inputs.sha256) published summaries. A is each listed slow bout in [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) from T-2038, including edge and repeat bouts as in its steering test. B is each nominal hunting track in the same file from [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). Both by @abarsegov from University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. No new encounters, no training or untouched split. I saw the earlier scores, methods, file structure and recording inventories before this plan, no joined change scores. Same recordings as #1675, #1681 and #1863 may recur. No use of any reserved new hours.

| Recording ID prefix | T-2038 CSV season | Bout file dates (UTC, inclusive) | #2022 compressed table |
| --- | --- | --- | --- |
| AMAR511 | 2022 | 2022-02-02 to 2023-01-03 | sides-tracks.csv.gz |
| AMAR700 | 2023 | 2023-04-10 to 2023-12-03 | tracks.csv.gz |
| AMAR370 | 2024 | 2024-05-15 to 2024-12-11 | last-tracks.csv.gz |

Take all dates in these bout files. Keep all views together by recording start date, week = floor(days since 1970-01-01 / 7), as in T-2038. Count unique keys, dates and weeks and list file-level decisions in replay output. No uncertain dates, no splitting at midnight. Repeated animals across weeks remain possible.

Use the CSV rows themselves as the observations. No redetection. All times are seconds from the start of one four-channel file (16 kHz), offset and relative drift taken as zero on this recorder. A has a listed first arrival t (0.01 s resolution) and median bearing over a train of at least five slow clicks. [Detection](../slow-listeners/slow.py) and the [track builder](https://github.com/abarsegov/whales2human/blob/4d50028c10d57309427bfe077d294f4561830f4c/experiments/adeon/far.py) use different acoustic criteria. B has at least five windows with steady trains of hunting clicks in a narrow beam. A track ID is local to one file. A window at s summarizes [s−30,s+30) with an azimuth reported to 0.01°. Centres can skip a step. Match exact file name and tilt 0 only. Omit other instruments and alternative array tilts. Use bearings as printed, wrap differences to [−180°,180°). Treat gaps in observation as missing.

This is a retrospective test of a necessary timing pattern for a sustained response at this scale. The whole bout determines A's label and direction, and track construction can depend on later marks. Neither is available live at t. We cannot infer hearing time, distance or a physical turn from a change in azimuth. Echoes, missed direct paths, common prey, a moving source and track switching remain rivals. No claim about an identified B.

## Recount first

Rebuild the [published pairs](../slow-listeners/steer-plan.md) using all bout × drift rows within the same recording minute, check for distinct names sharing a minute, and require the absolute wrapped difference in listed whole-track mean and bout bearing to be 15° to 165° inclusive. Divide the sum of z times the sign of caller minus track bearing (wrapped) by the sum of |z|. Report 2023 separately from pooled 2022 and 2024. Using first and last centres f and l, count tracks whose windows end by t (l+30 ≤ t), start at or after t (f−30 ≥ t), or span it. Count those with both f+30 ≤ t and l−30 ≥ t. Reconcile the two sources by file, first and last centre and rounded mean azimuth (nearest within 0.06°, one-to-one). Report discrepancies. The new test uses #2022 tracks directly, independent of this join or any full-track slope.

## The test

Use each bout × track in that file. Let p be the greatest 30-second grid point with p+30 < t and q the least with q−30 > t. These strict limits also avoid rounding ties. Require centres p−30 and p before looking forward. Define side as sign of A minus B at p. Require absolute separation 15° to 165° inclusive there, before any post window. Then require centres q and q+30. Do not interpolate, switch tracks or condition on future separation. Thus a comparison uses 90 seconds of audio on each side with a gap of up to 30 seconds on each side of t. Inside each side the windows overlap. The outcome is drift across the two post centres, not a position jump in the gap.

In degrees per minute, before = side × 2 × wrapped(B[p] − B[p−30]), after = side × 2 × wrapped(B[q+30] − B[q]). The baseline continues the earlier drift. The primary estimate D averages after minus before, positive for increased drift toward A. Report increases, ties and decreases plus all excluded rows in order. Average pairs within file, files within date, dates within week and then weeks equally across deployments. Use the same weights for each paired contrast. Report pooled and per deployment, date breakdown, range after deleting each week and after deleting each deployment. Draw 10,000 bootstrap means of whole weeks with replacement (sorted unique weeks, NumPy default_rng(2038) restarted per interval, 2.5 and 97.5 linear percentiles). Empty groups abstain.

## Try to break it

1. For every scored pair, repeat at every t + 30k in the same file (integer k, |k| ≥ 3), keeping A's direction, B's track, grid phase and all eligibility rules. Require the shifted instant to be at least 90 s from **every** listed onset in the file. Average eligible shifts within pair. Compare actual D to displaced D on this common subset, pairing before aggregation. This moves the cut by at least one 90 s measurement span. Windows can still overlap a real response. It tests specificity to onset, without assuming quiet or an exchangeable randomization.
2. GPT-6.3 Astra (max) flagged regression to the mean if B[p] also selects the side. Repeat the entire actual and displaced comparison using B[p−90] instead of B[p] for side and separation, requiring that extra centre. Its window ends where the first pre window begins. Keep drift formulae unchanged.
3. On primary eligible pairs report separate checks for only one bout in the file, clear bouts (at least 7 clicks, scatter <0.05 as in T-2038), and ±5 s displacement of t (one short slow-click interval as stress, no claim of a travel bound). For each signed shift recompute all rules and compare on pairs retained at both clocks, reporting losses and sign flips. As a check on overlap with caller measurement, also delay q until q−30 exceeds the **end** of A's bout, leaving pre and side fixed. None rescues a primary failure.

Set a target of +0.5°/min, a quarter-degree extra over 30 s (one quarter of the track search grid step). This defines a testable scale, not a biological threshold. Require ≥12 primary weeks (as in [T-2038](../slow-listeners/plan.md)) spanning ≥2 deployments for a verdict on D. Retire this size if the upper 95% limit falls below target. Call it a candidate only if D reaches target, its lower limit exceeds zero, every leave-one-week and leave-one-deployment estimate stays positive, and **both** paired actual-minus-shift intervals exclude zero above it on ≥12 weeks each. Otherwise inconclusive. A departure from constant drift alone does not isolate a response. Pre-existing curvature and selection of surviving tracks may mimic one.

Replay from the root with Python 3 and NumPy. The scorer must print the audit, paired estimates, intervals and sensitivity checks, and write a local case ledger with source locators, dates and misses. Independently reconstruct the estimate from the CSVs.

```sh
python3 -I experiments/slow-bearing/fetch.py "$D"
python3 -I experiments/slow-bearing/run.py "$D" "$D/cases.csv"
```
