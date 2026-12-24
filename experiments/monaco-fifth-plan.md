# Can three published delays predict the lag on a remaining channel?

Exploratory precondition for [array pace](../theories/current/array-pace.md) by @Shalimov04 with OpenAI Codex. The [register](../tools/encounter-register.md) gives no independent encounter here. [#2550](https://github.com/DenisSergeevitch/whales2human/pull/2550) linked mark times to detections. [#2581](https://github.com/DenisSergeevitch/whales2human/pull/2581) used the same five ONECAT minutes and found energy at 194 test marks but delays did not carry to S70. [#2504](https://github.com/DenisSergeevitch/whales2human/pull/2504) used a different array. Here the rival to two directions is a common source or reflection labeled twice. A different raw channel should better match the current mark's predicted delay than one for a simultaneous other track.

## What was already seen

One day, 14 January 2020. Known trajectories, timing, clipping and energy results. In 10,488 masked rows from 15:00 to 17:00 the last three integer delays are exactly differences of the first three. Their decimal counterparts close to numerical precision. Six columns cannot give six independent checks. The [mission report](https://cian.lis-lab.fr/pub/OS1.pdf) §9 uses four hydrophones, files have five channels. No documented channel order or guarantee the fifth was unused in upstream detection. No raw lag mapping, fitted line, null comparison or next-interval result seen. Keep all other dates untouched.

## Frozen measurement

Use [pinned files](monaco-fifth.sha256). Keep the [same minutes as #2581](https://github.com/Shalimov04/whales2human/blob/b7463320d75fc09f687277689df183cdbdf4e503/experiments/monaco-listen-plan.md), ONECAT seconds [10,70) in five recordings. Use every museum mark associated with exactly one Jan 14 event within ±1 ms, removing reused events as in #2550. No mask or signal-quality cuts. Train on files 1–2 and test on 3–5 in time order. Neither marks nor files are independent encounters.

At the nearest PCM sample to a display mark use 8 ms on each side. Start the forward bandpass another 8 ms earlier. Third-order 6–24 kHz Butterworth as in #2581. For all ten pairs take the largest absolute linear cross-correlation on the same 16 ms frames, lags −2048 to +2048 samples, earliest tie. No normalization by overlap. Delays are signed, channel i arrival minus j. Record near-tied alternatives within 5% of peak outside ±8 samples.

Learn the correspondence by maximizing the number of raw pair lags within 4 samples of t21, t31, t41, t32, t42, t43 times a common scale among ±1, ±2, ±4 and ±8. Exhaust all ordered 4-of-5 channel mappings. Break ties lexicographically by channel tuple then signed scale. A mark agrees when ≥4 of 6 lags agree. Require ≥60% agreeing marks separately on train and test, and at least 10 percentage points more training **pair** hits than the best mapping omitting a different channel. If this fails do not infer a reserved sensor. Report the following diagnostic even on failure.

## Out-of-window test

For the mapped first channel as reference, fit ordinary least squares with intercept to predict the raw remaining-channel lag from t21, t31, t41 on all training marks. For each linked test mark take the closest linked mark on any differently named trajectory in its file within ±1 s, ties earlier then alphabetical. No partner means abstain. Compare absolute errors to the same raw target using the partner's three delays in the fixed model or the unconditional training median of the target. The partner may be later. This is a simultaneous matching check, never a causal forecast.

Primary score is mean absolute error in samples over all eligible marks. Require ≥60 opportunities across ≥2 test files and ≥3 target names, else inconclusive. Require the mapping gates, full rank, at least 20% lower error than **both** controls and positive gains over both after omitting any one file or target name. Failure retires this route to validating pairs here. Show exact counts, successes, misses and test sensitivity to excluding ambiguous target peaks. A pass would show consistency with the sound field. Shared upstream processing, path echoes, mounting, drift, track switches or differing channels on the same device can still defeat identification. No claim of hearing, behavior or confirmation.

Run `python3 -I experiments/monaco_fifth.py "$D"` and independently recalculate mapping counts or prediction errors. Preserve the observed failure before changes.

## After the primary score

[First run code](https://github.com/Shalimov04/whales2human/blob/097798750fa0e4dc78233639e883762a5e40e8c4/experiments/monaco_fifth.py). The chosen mapping left channel five. Prediction error was 1044.566 samples versus 1056.5112 for the wrong track and 1038.7319 for a constant. Retain this failure.

One diagnostic before looking at its counts. A bad regression can miss a real shared peak. For the same 276 comparisons, take the four separately measured lags of channel five against channels one through four. Add the three signed and scaled table delays to bring the last three back to channel one's reference. Ask how often **any three** corrected estimates span at most eight samples. Compare correcting with the contemporaneous other label and with zero. Repeat within the primary mapping-agreement subset. Report by file. An advantage would motivate inspecting coherent peaks even though the fixed prediction lost. These share sensors and labels. No retest of the original decision or new attribution claim.
