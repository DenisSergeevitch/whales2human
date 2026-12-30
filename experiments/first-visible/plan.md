# Can loss alone move the phase of the first visible hunting click?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement test for [T-2827](../../theories/current/slow-click-beat.md)

On exactly the spent Northeast Channel encounters and 162 matches of [#3723](../slow-phase/README.md), which erased a whole second and scored three later clicks, an immediate 20 ms delay should help predict the **first** recorded B click after A more than it helps at earlier comparison times even when losses there have the same quarter-second profile and can cluster arbitrarily within a window.

[#4028](https://github.com/DenisSergeevitch/whales2human/pull/4028) waits for an apparent miss and predicts a second beat on different ADEON recorders. Here we never condition on a miss. [#3804](https://github.com/DenisSergeevitch/whales2human/pull/3804) counts marks after swapping slow gaps. [#3871](https://github.com/DenisSergeevitch/whales2human/pull/3871) uses two hunting trains on S09. The [slow-click guide](../../theories/current/slow-click-summary.md), [T-2038](../../discoveries/slow-click-listeners.md), [#3075](../recheck-slow-click-mask/plan.md), [#3218](../recheck-slow-click-recorder-loss/plan.md), [#3723](../slow-phase/output.txt) including first detection times, pre-cue and later phase results, and T-2827's loss table informed this plan. No first-visible gain or loss bounds computed. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) yielded no verified new paired arrivals for this test.

## Fixed panel

Use the three compressed [T-2827 exports](../slow-click-beat/) as of 1bdd5075a7. Check SHA-256 before parsing. [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences (2025), *AEON Raw Passive Acoustic Data*, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12), found by @yesetsissenov. NOAA requests credit, no named archive licence. Use only @maxim-k's derived times from @abarsegov's T-2038 detector and directions. Release aggregate calculations and example locators only.

| Export | Recorder | SHA-256 |
| --- | --- | --- |
| trains-2022.csv.gz | AMAR511 | b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce |
| trains-2023.csv.gz | AMAR700 | e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c |
| trains-2024.csv.gz | AMAR370 through 2025 | 9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128 |

Every row in all 509 recordings is development evidence, no training or reserved observations. Keep all directions and simultaneous views together by file start date (eight digits after first dot), weeks from Monday. Repeated whales and links across weeks unknown. Reject bad dates, duplicate export/file/case keys, unsorted or tied times within a train and precision finer than 0.1 ms. Use exact boundaries.

A is a listed slow row, B the hunting direction nominally ≥15° away. [Extraction](../slow-click-beat/beat.py) takes marks within 6° of each bearing, keeps the first hunting peak within 6 dB of the strongest in a group spanning <0.2 s, and requires ≥15 B marks during the slow span. Four channels share a 16 kHz recorder clock, no offset adjustment. No compass, mirrored bearings, possible 2023 tilt and correlated errors ([faults](../../tools/known-faults.csv)). Use only existing local labels, no headings, speeds or assignment across files. Echoes, clipping, missed direct paths, merged sources and processing delays remain unresolved. Under direct paths a response via B cannot reach the recorder before A. The arrival time at B is unknown and could postdate the outcome. No known animal, movement, hearing or biological order. The full row, isolation and detection labels use later marks, so the forecast is retrospective conditional on the panel.

Rebuild [#3723 rules 1–3](../slow-phase/plan.md#freeze-the-comparison) unchanged, in order.

1. For each interior A tick t require |2t − previous − next| > 0.2 ms to exclude possible equal subdivisions. Require [t−3,t+3) seconds inside the first to last A span and just one slow tick there counting all rows in that file including possible fills, deduplicating by caller bearing and full slow vector.
2. Use the last three B marks in [t−2,t−0.25). Both ordered gaps p,q must lie strictly between 0.25 and 1.6 s, larger ≤1.25 times smaller. Freeze period P=(p+q)/2 and last reference L. Leave the final quarter for a pre-cue check, beyond the detector grouping horizon from the references.
3. For each B mark b consider earlier sham u=b+t−L with u+6 ≤ t, [u−3,u+3) inside the same span and no slow tick there. Require the same B history with last reference b and each ordered gap within 15% of the corresponding real gap. Minimize summed absolute gap differences then take latest u. Allow reuse. Do not select again after losses. This matches elapsed time since reference, local pace, recorder, direction and bout, leaving prey, level and changing activity uncontrolled.

## Score and loss model

At each center c (t or u) project B's own grid L+kP using that arm's history. Compare it with the same grid 20 ms later, the T-2827 plant. Take the first B mark x in [c,c+3 s). Gain in ms is absolute distance to the nearest old beat minus distance to the nearest delayed beat, wrapping each residual to [−P/2,P/2). Whole cycles are invisible. An empty window scores zero gain for both clocks. Report missing support separately, never infer silence. Count paired wins, ties and losses against the unmasked sham and show extreme contrasts (first file, case, one-based tick on ties).

For each sham try deleting marks **before** choosing the first survivor. Treat [T-2827 observed deficits](../slow-click-beat/after_score.txt) as hypothetical marginal deletion probabilities for each mark in successive left-closed quarters from zero, 0.303, 0.131, 0.072, 0.035, then zero from 1 s. These are scenario inputs, not measured dead times. Hold the real marks as recorded.

* Central control is one random dead time per window. Delete mark i if one shared uniform draw in [0,1) is below its probability r_i. Also calculate independent deletion and no deletion.
* Bound expected sham gain over **all** within-window dependencies with these individual marginals. Let z_i be the probability the first i marks all disappear. z_0=1, z_1=r_1, then 0 ≤ z_i ≤ min(z_{i−1},r_i), since adjacent loss probabilities sum to <1. Any such choice is feasible by placing the remaining deletion probability outside the preceding joint loss. Sum (z_{i−1}−z_i) times each mark's gain. Stop at the first certain survivor or the window end. Optimize both ways separately in each window. These are bounds on an average of window expectations, allowing a reused control to be masked afresh. They do not cover phase-dependent marginal risks, false marks, or changes in extraction.
* Subtract each control from real gain. Give one vote per pair within week then equal weight to weeks. Primary is the **smallest** contrast (largest expected sham gain). Show mean ±1.96 sample SD of week means divided by square root of week count for ≥3 weeks, per export and omitting the most populated week (earliest on ties). Report weekly support and primary means.
* Pre-cue placebo uses the first B mark in [c−0.25,c) with the same zero rule and no deletion. Plant +20 ms on all B marks at or after u before window selection and loss assignment, compare expected planted and unplanted gains under shared dead time. Shift all B times ±0.1 ms separately and rebuild matches and primary. Check that changing all B marks from t onward including insertion exactly at t cannot change that match or grid with labels fixed. Independently enumerate matches and verify primary and central gains, extrema and plant from exports.

Require ≥10 weeks, real gain positive, primary ≥2 ms (one tenth the maximum individual gain as in #3723), lower descriptive limit positive, positive after omission and both timing shifts, primary above placebo and planted advantage ≥2 ms for a timing lead. With enough weeks a nonpositive real or primary gain misses this forecast. Otherwise unresolved. Preserve every comparison.

## What could this study detect?

This audit asks how much the dependence of missing marks matters for a fixed first-click predictor. A surviving perfect 20 ms shift on a 500 ms grid gains 20 ms instead of losing 20 ms. The sham plant measures recoverability on noisy, selected trains. Even perfect recovery on every week gives zero verified reception times at B. No biological exclusion, independent replication or Listener check is possible here.

Replay from repository root with Python 3.11+ standard library. Print exclusions, coverage, scores and sensitivity, then verify using the second calculation.

```sh
python3 -I experiments/first-visible/score.py
python3 -I experiments/first-visible/check.py
```
