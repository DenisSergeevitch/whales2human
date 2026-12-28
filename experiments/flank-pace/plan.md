# Which side is speeding up?

26 December 2026 · @djsaijr with OpenAI Codex · exploratory LISTENER forecast on reused acoustic tracks.

[T-2444](../../theories/failed/faster-side.md) used the same Northeast Channel seasons but had to find B again 12–90 minutes later. If a rapid, side-specific change is being lost across that gap, assigning the change in click pace to its actual side should beat both prior drift and reassigning the very same changes **within the recording**, while B is still being tracked.

[Movement guide](../../theories/current/listener-summary.md) · [T-3112](../../theories/failed/silent-neighbour.md) selected gaps in clicking in these collections. Here no gap is required. [T-2577](../../theories/failed/bearing-reversal.md) and [#3245](https://github.com/DenisSergeevitch/whales2human/pull/3245) use movement as the cue. A shared course, hunting conditions, or a detection change could affect everyone. Test whether **whose** gaps shorten adds anything to that history. A and optionally C are the other tracks, B is the focal track. Positive means increasing array bearing, not north, distance or a heading.

## Scope fixed before measuring the direction

Use the [74 hashes](https://github.com/djsaijr/whales2human/blob/33361a788e92634a2506cc7a8aba75297a38802c/experiments/flank-pace/inputs.csv), paths under experiments at `daba796b52be127cec3c4bf828cc6f364b9f493f`. [T-2986](../../tools/whale-minutes.md) by @lemonleks using @abarsegov's methods, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO via NOAA NCEI. Read only the published derivatives. No raw sound or individual click times. All 24 recorders in the manifest, excluding Blake and Savannah entirely to avoid [#1545](https://github.com/DenisSergeevitch/whales2human/pull/1545) and [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198). Drop every (recorder, recording) in [T-3112's exclusions](../silent-neighbour/left-out.csv).

Use all file-start dates for these recorders except 2022, 2023 and 2024 (the three Northeast Channel deployments). There use only [#1863's development dates](https://github.com/yesetsissenov/whales2human/blob/4f9901a7d06b8ab3c4fff234c4c811eb5809803c/experiments/aeon-coupling-dates.csv), inclusive UTC ranges copied here. Never test click phase. Exclude a file if its last second falls outside the allowed dates.

```text
20220106 20220202
20220505 20220525
20220825 20220914
20221020 20221109
20230209 20230329
20230629 20230719
20231019 20231108
20240111 20240131
20240307 20240327
20240530 20240619
20240725 20240814
20241114 20241204
20250206 20250226
20250403 20250417
```

All prior published outcomes, headers, methods, deployment metadata and rough support counts by file length, track span and quality were available. I initially considered requiring both sides at once. Few such files had enough track history, so both sides are a diagnostic. No change has been linked to B's future bearing here. No fit, no tuning, no fresh dates or replication claim. Show AEON (the three year names, AE22023-705 and WIL2020-371) and ADEON separately. All views of a file and date stay together. Repeated animals and different sites may share a date.

## One forecast per B per minute

Work conditionally on the published track labels. Use [the table guide's screen](../../tools/whale-minutes.md#use-it) of file fit ≥70, day kind other than `other` (keep unknown), and track steady ≥60 with 0.5 ≤ uneven <10. Drop missing numeric quality. Apply to all three roles. These are **retrospective** quality filters. The four hydrophones (8 or 16 kHz) share the file clock, offset zero. T-2986 tracks source direction independently of our forecast, removes likely echoes and drops tracks sharing ≥25% of click times by its copy rule. Its membership, interpolated bearings and day labels can use later data. We test information in an annotated sequence, not an online detector. No guarantee of direct paths, correct species, unchanged identity, stable array orientation or reception by B. No propagation, filtering or individual clock bounds are available here. Never infer that B heard a sound or turned in response.

- Let m run from 1 while 60(m+4) ≤ published file seconds. Minute 0 starts at file start. Issue at T = 60(m+1) seconds, the end of m, with a scheduled minute left blank before the two outcome minutes. Use rows keyed by recorder, file and local integer whale. A history needs rows at m−1 and m, each with ≥12 clicks, a finite positive median steady interval and a bearing. The click minimum follows the [tracking window](../whale-minutes/listen.py). Use integer tenths of degrees and milliseconds, wrap differences to [−180°,180°).
- For each eligible B take one other eligible track per side if available. Require absolute bearing separation from B in [15°,165°] and the same side in both minutes, following the [T-2444 side guard](../faster-side-plan.md). Choose smallest absolute separation at m, then lowest track number. The two sides are thus also ≥30° apart at m. Abstain with no side. Do not select again based on follow-up.
- For track j let D be the wrapped bearing change from m−1 to m divided by 2°, clipped to [−1,1]. This caps the vote before the tracker's 3° link scale. Let c be log(interval at m−1 / interval at m) divided by log(1.10), clipped the same way. Positive means faster. Use the fixed weights and 10% pace scale of T-2444 with minute drift in place of its full-track slope statistic.
- Predict probability of **increasing** B bearing. Own = 0.5 + 0.20 D_B. Baseline p = own + 0.10 mean(D_j cos(d_j)), with d_j the signed separation j minus B at m in degrees, averaging over selected neighbours. Cue q = p + 0.10 mean(sign(d_j) c_j). This gives opposite changes on opposite sides a full vote. Equal changes on opposite sides cancel. No weights learned.
- Break the source link while preserving the same changes, movements and file. Rotate c one step left in order B, negative neighbour if present, positive neighbour if present. Apply the same formula as q with these replacement values. For a single neighbour this uses B's own change. Also score p minus the cue increment (reverse the proposed direction), own, and 0.5.
- Score the sign of B's wrapped bearing change from m+2 to m+3 (centres T+90 and T+150 s). Each needs a row with ≥12 clicks and a bearing, regardless of pace. Count missing, too few clicks, then zero or exactly 180° as unscored in that order. Never interpret loss of a track as silence. Show loss of follow-up by cue sign. Absolute timing of a true turn relative to a click remains unknown.
- Audit by recomputing decisions on the prefix with rows at T and later removed, holding supplied annotations fixed. Independent recount from the pinned inputs. Report all issues with locators, predictions, outcomes or abstention, ties and errors (threshold 0.5, exact 0.5 abstains for direction only).

## What could this study detect?

This is a fixed forecast comparison. A useful gain is 0.010 in squared probability error (4% of the 0.25 coin loss, as in T-2444). A single 0.60 prediction against 0.50 gains 0.09 if right and loses 0.11 if wrong. It therefore takes 60% hits for that full vote to be worthwhile against a coin. Even a perfect direction score cannot by itself identify listening. No unused encounters, verified arrival times or detection model are available to measure biological sensitivity. A failure will retire only this prediction. No claim of an absent response or progress check.

Average squared probability error within each UTC file-start date, then dates equally within a block, then blocks equally. Form blocks **once**, on sorted unique issue dates (including unscored), joining consecutive listed dates when ≤2 calendar days apart, even across recorders, so a midnight crossing stays together. Drop empty groups from each estimate. Report baseline minus cue, a percentile interval resampling sorted paired block gains with Python Random(2444).choices, same number of blocks with replacement, 9,999 draws, sorted indices 249 and 9749, and delete each block and site in turn (site = first three letters except combine 2022–2024 as NEC). Show equal-case scores too.

Require 60 scored forecasts across ≥10 scored blocks and ≥10 each with positive and negative cue increment. Otherwise inconclusive. With support retire the bet if gain <0.010 or cue loss is not strictly below rotated, own and coin losses. A lead additionally needs a positive lower bound, positive gain after every deletion and on each network, and a gain over baseline where movement was not already aligned (D_B times increment ≤0, increment nonzero). Otherwise inconclusive.

Show the same losses separately for two sides, known sperm days only, all selected tracks with nonmissing pulse spacings pairwise >0.50 ms apart (retrospective diagnostic), and moving the outcome one minute later on the same issues within file coverage. These cannot rescue a failure. For timing, also count whether the increment already agrees with B's previous nonzero drift versus its later drift on the same measured, nonzero-increment subset. Report a counterexample. Replay from root with Python 3.11+ via `python3 -I experiments/flank-pace/score.py` and `python3 -I experiments/flank-pace/check.py`.
