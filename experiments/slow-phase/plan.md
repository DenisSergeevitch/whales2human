# Does one slow click predict a persistent late beat?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of T-2827

On exactly the spent Northeast Channel encounters of [T-2827](../../theories/current/slow-click-beat.md), [#3075](../recheck-slow-click-mask/plan.md) and [#3218](../recheck-slow-click-recorder-loss/plan.md), a sustained delay predicts better phase forecasts for three subsequent hunting marks after a real slow tick than after deleting a second of marks from the same hunting direction elsewhere, whereas brief recorder loss alone leaves later beats on the old clock.

The [slow-click guide](../../theories/current/slow-click-summary.md), [T-2038](../../discoveries/slow-click-listeners.md), the three studies above and their published scores informed this plan. #3075 checked nearby pace references and #3218 counted detections. Neither projected B's earlier beat across a matched artificial hole. [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) concerns continuation at bout onset and [#3689](https://github.com/DenisSergeevitch/whales2human/pull/3689) loss of the slow row itself. I found no unspent paired arrivals for this test in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). No new score seen.

## What is observable

Use [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences (2025), *AEON Raw Passive Acoustic Data*, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12), found by @yesetsissenov. NOAA asks for credit, no named licence. Use only @maxim-k's [exports](../slow-click-beat/) from @abarsegov's T-2038 annotations. Publish aggregate diagnostics. Check compressed SHA-256 before parsing at base 78ebb7ad31.

| File | Array | SHA-256 |
| --- | --- | --- |
| trains-2022.csv.gz | AMAR511 | b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce |
| trains-2023.csv.gz | AMAR700 | e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c |
| trains-2024.csv.gz | AMAR370 through 2025 | 9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128 |

All 804 case rows (509 files) are development evidence, including T-2827's 2023 development sample. No fit, split, reserved dates or independent replication. Group all directions of one file by its start date (first eight characters after first dot), weeks from Monday. Reject malformed dates, duplicate (export, recording, case), unsorted or tied times and precision finer than 0.1 ms. Use exact arithmetic for boundaries.

A is a slow row and B the hunting direction in the same case, nominally at least 15° apart. [Extraction](../slow-click-beat/beat.py) uses bearings within 6°, retains the first mark within 6 dB of the strongest in a group under 0.2 s for B, and requires at least 15 B marks in the slow span. Echoes, merged animals, clipping and dropped detections remain possible. Four 16 kHz channels share a recorder clock. No offset adjustment. Timing precision does not bound path, drift or processing error. Only with both direct paths can a response routed via B arrive no earlier than A at the recorder. Arrival at B could still follow every scored mark. No range, movement or heard cue, no confirmed recipient. Whole-row selection, slow-tick provenance and isolation use later evidence. This is a retrospective forecast of mark phase conditional on those labels.

## Freeze the comparison

1. Use every interior slow tick t. As in #3218, require |2t − previous − next| > 0.2 ms so rounding of an equal subdivision cannot explain it. Require [t−3,t+3) seconds within the first-to-last slow span and no other exported slow tick in that window in the recording. Deduplicate identical (caller bearing, slow vector) across cases before checking competition. Include compatible fills as competitors. The target is a single isolated pulse within a train.
2. As in #3218 take the last three B marks in [t−2,t−0.25). Require both gaps strictly between 0.25 and 1.6 s and larger ≤1.25 times smaller. At t project their mean gap P forward from the last mark L. Thus no reference enters the first second following a listed pulse. Keep the last quarter before t for a check on a change already under way.
3. Match an earlier sham u in the same case. For each B mark b try u=b+(t−L). Require u+3 ≤ t−3, the same span and isolation rules with **no** slow tick in [u−3,u+3), and the same history rules with last mark b. Require each ordered prior gap within 15% of its corresponding real gap. Minimize sum of absolute gap differences, then take latest u. Allow reuse and count distinct controls. Choose before consulting follow-up, never rematch a missing outcome. This holds recorder, listed company in the case, bout and direction fixed, not actual nearby activity or prey. The earlier sham can carry effects of an earlier slow click.
4. Separately count B marks in each quarter from −0.25 through +1.25 s (left closed, right open) on all matched pairs. Report real minus sham by quarter. This traces apparent detection recovery, not an instrument time constant. Erase [0,1) in **both** arms. Count erased marks and windows. Also show the median time from center to first mark in [0,3) before and after erasure, among pairs with a mark after erasure in both arms. Never interpret a missing mark as silence.
5. Primary outcome uses the first three B marks in [1,3) in order, only if both arms supply three. For each mark x report signed phase in ms, x−L wrapped to [−P/2,P/2), using each arm's own L and P. Compare absolute wrapped error for the old clock with that for a clock delayed 20 ms (T-2827 plant, fixed at t). Gain is old minus delayed error, averaged over the three marks. Primary score is real gain minus sham gain. A lost whole beat leaves phase invariant. A delay by a whole period is also invisible. Report each rank's phase and gain, coverage by arm, paired wins/ties/losses, and examples of misses via file/case/tick index (one-based). Show the last minus first prior gap and the same gain on the first mark in [−0.25,0) when paired, as pre-cue diagnostics.
6. Average pair scores within week then equally over supported weeks. Descriptive 95% ranges are mean ±1.96 sample SD of week means divided by square root of week count (≥3). Give export breakdown and omit the busiest scored week (earliest on ties). Require ≥10 weeks, real gain positive, paired gain ≥2 ms (a tenth of the largest possible individual gain), lower limit positive, all three rank contrasts positive and positive after omission for a timing lead. Flag any equal or larger paired gain before t as a rival. A nonpositive real or paired gain misses the prediction on this sample. Otherwise unresolved. Below ten weeks always unresolved. No biological exclusion.
7. For sensitivity, copy each matched sham, shift all marks at or after u by +20 ms before erasure, rerun selection of three marks on both original and shifted sham and compare gains. Also report paired extremes assigning −40 or +40 ms contrast to every incomplete real/sham pair. Check that deleting or inserting marks in the erased second including exactly t leaves prediction and late score invariant, and verify primary support and scores via separate code from the exports.

## What could this study detect?

This audit asks whether a 20 ms shift helps on the recorded phase trajectory after the known loss. Deleting any number of marks confined to the erased second changes none of those phases by construction. A perfect 20 ms plant on an exact 500 ms clock improves error by 20 ms per mark, but drift, wraparound and missing follow-up can erase that advantage. Even all 70 published weeks give zero verified reception times. No decision here can exclude an absent or present response at B or advance Listener. Use the paired plant to assess sensitivity conditional on these histories, without interpreting it as population power.

Replay from root with Python 3.11+ standard library. Print exclusions in rule order, coverage, recovery, trajectories, paired forecasts, sensitivity and recount. Keep event details local.

```sh
python3 -I experiments/slow-phase/score.py
python3 -I experiments/slow-phase/check.py
```
