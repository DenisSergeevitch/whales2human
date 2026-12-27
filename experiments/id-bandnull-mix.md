# A single W-compatible peak can contain both injected waveforms

In **302 of 750 constructed sums** the [dominant-peak rule](id-bandnull-double.md) issued W even though both donors were present and each correctly matched its own series in isolation. It issued O in 285 and withheld in 163. W and O refer to annotation rows 1360 and 1381 by S07 clip number. These are engineering checks on one recording. The proportions depend on the constructed grid and cannot estimate real collision rates or identify a source.

## Where the rule loses a contribution

| O relative to W | W | O | Withheld | W among all donor pairs, including solo abstentions |
|---|---:|---:|---:|---:|
|−12 dB|130|0|20|202/225|
|−6 dB|120|0|30|179/225|
|0 dB|52|40|58|107/225|
|+6 dB|0|111|39|0/225|
|+12 dB|0|134|16|0/225|

The first three counts use 30 donor pairs with both solo checks correct, each at five offsets per level. At equal RMS and exactly aligned peaks all 30 decisions withhold. At the same level with O shifted by −1, −0.5, +0.5 and +1 ms the respective W counts are 21, 6, 19 and 6 of 30. The method is sensitive to relative timing as well as input gain.

Over all 45 donor pairs and 25 settings, W occurs 488 times, O 321 times and refusal 316 times. Every refusal is due to the delay criterion. Dropping one donor at a time leaves W rates of 42.30–44.30% overall and 39.04–41.12% among the solo-correct subset. The many combinations share just five W and nine O waveforms. The other three coda pairs each lose support because one side has only three accepted clicks before holding out a donor.

## Checks and scope

The [plan](id-bandnull-mix-plan.md) fixes the level grid, timing grid and isolation controls. For each of 45 combinations remove the two donors from their delay templates. Each remaining median uses four or eight other clicks. All template separations exceed 4 µs. The aligned raw donor regions are disjoint from one another and from the template cuts. All 45 W solos and 30 O solos match their templates. The other 15 O solos withhold. These are repeated conditional tests, not 45 independent source pairs.

Apply [T-914](../theories/current/stereo-caller-label.md) filtering to each original file and align the selected peaks. Scale O relative to W by stereo RMS in the 120-sample filtered cut, preserving its interchannel delay and polarity. Sum floating-point waveforms and apply the stated combined noise floor. Search from both injected marks and require the same strongest peak, original quality gates and agreement within 2 µs of only one template, more than 4 µs from the other. The full-crop filters and floors share recording context. The injected snippets include noise and possible returns. This experiment supplies a counterexample to inferring exclusive credit from one compatible peak. It cannot determine the number of sources at the real opening.

[Coverage](id-bandnull-mix-coverage.csv) · [Solo checks](id-bandnull-mix-solo.csv) · [Constructed decisions](id-bandnull-mix-trials.csv) · [Counts and omissions](id-bandnull-mix-summary.csv). Run [the script](id_bandnull_mix.py) with `python3 -IB experiments/id_bandnull_mix.py ../inputs`, using NumPy, SciPy, soundfile and the [T-914 inputs](stereo-caller-label.sha256). Credit to @egbred for M1, the Dominica Sperm Whale Project, Sharma et al., Paradise et al. and Assayag et al. for S07/S19A. Local exploratory control by @alitsvin with Codex.

[Residual energy](id-bandnull-residual.md) rejects 763 of 809 previously accepted constructed mixtures. Correct solo coverage falls from 11 to 10 of 14 distinct clicks. [One-input copies](id-bandcopy.md) also produce refusals under the original decision rule, though later weaker exact copies leave decisions unchanged.
