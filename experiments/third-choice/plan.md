# What does choosing the best third-click cue cost?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit

Closest is [#88](../../theories/failed/third-click.md) on the same seven S01 development dates and all 509 published triples. If six correlated versions of A's timing amount to one test, choosing the smallest single-cue tail on those dates should flag at most 5% of whole-date label assignments. I predict more, even though no label carries information by construction.

[#346](../../theories/failed/forecast-limits.md) optimized pairings and [#499](../../theories/failed/third-shape.md) fitted curves for one cue. [#1847](../claims-multiplicity/README.md) counted different claims. Here the target, rows, baseline, loss and decoy stay fixed. Nobody is alleged to have selected this way. I saw their results, the [later correction](../../theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test), the [chance guide](../../theories/current/chance-summary.md), S01 header and digest. No new scores or reserved encounters. This resolves a finite calibration question only. No absence of a response, progress check or biological power claim.

## Reconstruct [the original plan](../third-click-plan.md)

Use Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project [S01](../../SOURCES.md#s01-dominica-dialogues), sperm-whale-dialogues.csv at 7228c8eed2cc27ddd23b74c51aeccec9d762389e, SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2. Article CC BY 4.0, separate file terms unclear. Link only.

| UTC-independent recording date | REC prefix retained |
|---|---|
| 2014-04-16 | sw106a |
| 2014-04-24 | sw114b |
| 2014-04-29 | sw119a |
| 2015-03-02 | sw061b |
| 2015-03-19 | sw078a |
| 2015-03-26 | sw085a |
| 2015-03-31 | sw090a |

Assign dates by that table only. Ignore all other tags and later dates. Bind the same events across S19A, S06 and all views to their dates without adding cases. No partial dates, stitching, movement or animal identity. Follow [known faults](../../tools/known-faults.csv). Roles can restart within a REC on March 2, credits conflict on 119 and 090, and 133a's bad clock is outside the sample. Keep the published label algorithm for comparison, test without March 2 and separately remove triples touching rows 52 or 129 (known missing clicks) from training and scoring. No inference of silence, attachments, direct paths or independent sources.

Read TsTo and ICI from decimals rounded separately to nearest microsecond, ties even. Use nClicks minus one intervals. Within exact REC order starts by time then CSV line (header 1). For each B require immediately preceding A of different Whale label and latest earlier P of B's label before A. Reject tied starts anywhere in that REC for any of the three. B starts within 20 s of P and 5 s of A. First two gaps of P and A and first of B each 15–600 ms inclusive. P3 precedes A1 and A3 precedes B1 by at least 100 ms each. Reject A and B starting within 1 s with first gaps within 2 ms inclusive. At B2 forecast time to B3. Only score marked B3 with gap 15–600 ms inclusive. Count missing and outside separately. B has already started. This orders annotations on one clock (no offsets), with unknown precision, echoes, masking, path delays and retrospective labels. Abstain on hearing or response order.

For every scored query find 15 nearest scored triples from other dates, ties by B line, abstain if fewer. Sum absolute differences divided by 20, 50, 50, 50 ms for first B gap, first two P gaps and first A gap respectively, 2 and 5 s for B1−A1 and B1−P1 and 3 for count of REC starts in [B1−5 s,B1). Baseline is their median second B gap. Compare the published 509 count and baseline and first update MAE rounded to .01 ms against #88 before interpreting results.

## Six guesses of the same gap

For first two A gaps x,y use, in order, y (original), (x+y)/2, y−x, |y−x|, min(x,y), max(x,y). These ask whether pace, direction of change, irregularity or one extreme matters. Add one quarter of current feature minus one quarter of its peer median to baseline, without clipping. A higher value predicts later B3. Keep all six together. The history includes x, so this measures different uses of the same two marks. No fit on the query date.

Use #88's negative control. On scored cases in each REC and ordered (A,B) label pair, displace the entire six-adjustment vector from the preceding B in start order, wrapping first to last. Keep each target and baseline fixed. Drop singletons from both sides of this comparison only. Decoys can look ahead and retain shared rhythm. They are controls, never deployable predictions. Average absolute gap errors in ms within date then equally across dates with controls. Report true and shifted losses against history, per-date counts and contrasts, wins/ties/losses, worst misses and optional case locators. A useful cue would also need #88's 2 ms saving over history. Beating a bad decoy alone is insufficient.

## Exact selection experiment

Freeze these paired predictions. Define a deliberately artificial null by giving each date an independent fair coin to say which entire vector of losses is called real. Flip every REC, role pair, case and feature on a date together. This keeps cross-feature dependence and all shared calls in the score table. It assumes nothing about whether swapping is realistic under biological independence. Do not retrain under relabeling because labels exist only after cross-fitting.

Enumerate all 2^D assignments including original and ties. For each feature use the equal-date mean of decoy minus designated real MAE, higher better. Its one-sided tail is the fraction of all assignments at least as high. In **every** assignment pick the smallest tail, breaking ties by listed order. Count how often it is ≤.05 versus the fixed first feature. For the corrected tail count assignments whose own minimum is at most that minimum, divide by all assignments. Also select the largest ms contrast (first on ties), report its single tail and the tail of reselected maxima and count both flags. Use exact arithmetic. Include a stricter count also requiring the selected designated forecast to save ≥2 ms against history. No pooling with other outcomes.

Primary prediction fails if naive minimum flags ≤5% or corrected minimum flags >5%. Below five scored dates or 20 rotatable cases report insufficient resolution. Report exact fractions, effective dates with nonzero contrasts, every date omission with selection repeated (fixed predictions), then refit without the most numerous original date (earliest on ties) and refit without the two suspect rows as above. Treat dependence on one date as a limitation. Check that masking the target B3 and later marks with training fixed leaves predictions unchanged. Independently recount the selection by a second algorithm and compare the first forecast to the original scorer.

Python 3.11+, from root with D holding S01:
```sh
python3 -I experiments/third-choice/audit.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/third_click.py "$D/S01/sperm-whale-dialogues.csv" --cases
```
For a future biological test freeze one feature or the whole selection procedure before collecting independent dates with synchronized arrays, identified callers and continuously marked prefixes.
