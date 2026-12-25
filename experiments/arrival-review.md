# Which sound belongs to which click?

Two flags for the May 20, 2018 [S04](../SOURCES.md#s04-may-recordings) files. This is exploratory work by @yes-i-like-pina-coladas with Codex. The data are from [Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025)](https://doi.org/10.1038/s41598-025-97009-z) and the Dominica Sperm Whale Project. Retain the source annotations and review competing paths before scoring call counts or responses. These flags affect two intervals of one encounter. They do not establish an acoustic word or a behavioral response.

## One pulse can look like the wrong call

Use A15 for sw140a_Coda_15 and B19 for sw140b_Coda_19. Worksheet row 1 is the header. Each file has its own seconds and 60 kHz mono samples. B19 row 10 has seven clicks overlapping five in row 11. These appear on A15 rows 13 and 12 respectively. Both fifths fall within 19 ms of one another.

The fifth B19 row 11 mark is at 135.2407833 s. Project A15 row 12 click five onto B19 using the median B−A lag of the other four. This gives sample 8,113,520 (135.2253333 s), 927 samples earlier. Keep both times. The independent [analytic-envelope check](arrival_envelope.py) finds the following order.

| B19 time, seconds | Interpretation | Delay after primary |
|---:|---|---:|
| 135.2068333 | Fifth in seven-click train | — |
| 135.2253333 | Fifth in five-click train, earlier choice | — |
| 135.2408167 | Candidate return of the first of these | 33.983 ms |
| 135.2595167 | Candidate return of the second | 34.183 ms |

The late mark is within two samples of the seven-click return. Predict its arrival from a straight line through the other six measured return delays, keeping its main arrival fixed. The prediction is 135.2408667 s, 0.083 ms from the sheet. The fit has 0.27 ms training RMS error. Earlier clicks alone give a less precise prediction. This precision comparison concerns local peaks in a known search window. It does not imply localization to a few centimeters.

A second detector in [arrival_scene.py](arrival_scene.py) uses 0.5 ms RMS after zero-phase 2–20 kHz filtering. It predicts 135.240888 s from the other six and 135.241232 s from the previous four. It independently places the five-click return near 135.259717 s. Approximate A15 return predictions from the other clicks are 134.05038 and 134.06932 s. That envelope check subtracts the typical five-click waveform on A15 and finds a residual at 134.0504 s. A third direct signal could also fit the inter-tag timing. Neither microphone resolves all sources.

### Controls and failures

- The [broad plan](arrival-plan.md), revision 6d801d89, reused two clip pairs from [#202](https://github.com/DenisSergeevitch/whales2human/pull/202). [arrival_paths.py](arrival_paths.py) found 28 mutually unique, equal-length pairs by offset and count. Eight had exactly one wearer credited and ≤0.5 ms lag spread. On these, 9 of 22 later tag positions reached 10% of direct RMS at a delay extrapolated from the first three clicks, versus 17 at a constant delay, 0 at the mirror and 3 at median flanks. There are 11 later click positions seen twice, three potentially clipped tag views. The broad prediction failed. Its near-10 ms components can include pulses within one click. The remaining pairs include implausible matches and overlapping marks. They are audit material. In particular A15 row 14's last seven marks line up more closely with B19 row 12 than a simple equal-count pairing suggests.
- The [focused check](arrival-scene-plan.md), 8e2b48f9, uses 30–40 ms chosen after seeing the overlap. In 24 tag views of 12 clicks, leaving one out at a time gives 22 delays within 1 ms, median absolute error 0.196 ms. The two misses are the first click of the five on B and of the seven on A. A constant median gives 16/24. Using only prior clicks after three labeled examples gives 12/12 for the fitted line. Windows of 20–30, 40–50 and 50–60 ms give 16, 14 and 3 of 24 under the leave-one-out rule. A constant median fits the 20–30 ms band even better (20/24). Each window supplies a maximum by construction.
- The [surrounding-call fit](arrival-drift-plan.md), bfdf945e, tests the overlap using other calls on the other tag. Picking the strongest 10–65 ms component often just selects the search boundary. This version predicts 0/24 within 2 ms. Excluding ≤12 ms picks leaves 27 of 55 training observations and gives 21/24 versus zero at each ±5 and ±10 ms shift. For the B target, the remaining A anchors are all later, so the two-sided median comparison is unavailable. These are sensitive results, insufficient for an automatic detector.
- After the [cue plan](arrival-cue-plan.md), c476e5cd, use [arrival_cues.py](arrival_cues.py) to compare nearest-median predictions. Give each recorder the first three labeled clicks of each series. On the six later clicks, primary level distinguishes 6/6 on each. Return delay alone predicts 4/6, all assigned to the longer series. Removing the common training slope gives 5/6 using RMS picks, but only 4/6 on A and 3/6 on B with envelope picks. The ratio of return to primary RMS gives 6/6 on A, 4/6 on B. Primary inter-tag delay separates 6/6, a two-recorder diagnostic. These outcomes depend on the assigned groups and earlier pulse choice. No local return feature improves on primary level. Focal labels may themselves depend on level.

## Could an entire annotated train be a delayed arrival?

In A15, every mark of row 8 follows the corresponding mark of row 7 by 50.8–53.27 ms. [arrival_repeat.py](arrival_repeat.py) applied the [proposed timing screen](arrival-repeat-plan.md), 2776e29d, after that example was known. Among 758 rows in 27 launch sheets, 752 have ≥4 clicks. There are 6,686 within-file equal-count pairs of eligible rows. Only five begin 20–100 ms apart, all on May 20. Only A15 rows 7–8 have a lag spread ≤3 ms, also the only hit at ≤10 ms. No second date replicated this. Both are labeled nonfocal. The overlapping file B19 was omitted from the inventory per the original project's duplication rules and used separately as a microphone check.

At each B19 row 7 mark, find the primary and strongest late RMS in 40–65 ms. Add that interval to the A15 row 7 primary without consulting row 8. This places 7/7 row 8 marks within 2 ms (mean absolute error 0.605 ms), versus 0/7 shifting by ±5 or ±10 ms. Variable delay beats a constant on labels in this check but loses on waveform peaks. Closely coordinated callers remain possible. A15 row 8 deserves a review flag before counting replies.

## What is spatially identifiable?

Use two direct arrivals from each train and two candidate returns, all at the fifth click. Subtract the B−A lags of the two sources. A common clock origin cancels. Using envelope peaks gives a 0.633 ms contrast between the primary lags, shrinking to 0.067 ms for the returns. RMS centering changes the values to 0.750 ms and 0.250 ms. These are differences between paths to recorders. No ear positions are known.

For a flat surface and speed c, a return delayed by t adds ct of path length. That cannot exceed twice the shallower endpoint depth. At 1,500 m/s a 34 ms excess implies both ends at least 25.5 m deep. A 52 ms excess implies at least 39 m. A different reflector or different pulse breaks this inference. These are conditional bounds. They are not measured depths or inter-whale distances.

[arrival_geometry.py](arrival_geometry.py) checks a static two-source, two-tag model, straight rays, point receivers, sources 1–5 m from their corresponding tag. If d is a direct length, e its excess, and s and z source and receiver depths, e(e+2d) = 4sz. The four products must form a rank-one matrix. The two cross distances sum to the two own distances plus c times the direct lag contrast. Applying the arithmetic–geometric mean inequality to the cross distances plus half their respective excess lengths gives a necessary condition. A positive minimum in bounds.csv rules the pairing out within the stated box. A negative value alone proves nothing.

For the RMS returns the late direct choice fails this necessary test at 1,450, 1,500 and 1,550 m/s even with ±0.25 ms per timestamp. The deliberately loose bound cannot rule it out at ±0.50 ms. Both condition on the chosen four returns. This is not a rejection of the mark in isolation. examples.csv lists numerical fits for the early choice with an illustrative 3 m horizontal baseline. Inspect achieved order and residuals. The optimizer penalizes deviations from the target own offsets and order. The measurements leave the depth ordering uncertain. Absolute heading is free to rotate. Neither recipient nor ear-side exposure follows.

**Depth correction after review.** In `bounds.csv`, `minimum_depth_m` now reports half the largest nominal path excess. Both endpoints of the path with the largest excess must reach that depth. Other endpoints may be shallower. At 1,500 m/s the bounds for `early`, `only_B_late` and `all_original` are 26.025, 26.025 and 26.1125 m. The previous calculation used the smallest excess. Timestamp tolerances apply to the separate feasibility test. Its results and both review flags are unchanged.

## Replay

See also the [two review flags](../theories/current/echo-assignments.md) and [initial fifth-click comparison](receiver-wave-review.md). The waveform discrepancy was known before the shape test. Use absolute paths for D and M and a fresh output directory O.

Python 3.12, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1 and FFmpeg. Use [the source folders](../SOURCES.md#s04-may-recordings). Let D contain both FLAC and XLS files of sw140a_Coda_15, sw140a_Coda_16, sw140b_Coda_19 and sw140b_Coda_21. Let M contain the 27 launch XLS files specified in [Other recordings](README.md#other-recordings). The inputs are verified. No raw material is included.

```sh
export OPENBLAS_NUM_THREADS=1
mkdir -p "$O/envelope"
P="$PWD/experiments"
python3 -IB experiments/receiver_wave.py "$D" "$O"
python3 -IB experiments/arrival_paths.py "$D" "$O"
python3 -IB experiments/arrival_scene.py "$D" "$O"
python3 -IB experiments/arrival_repeat.py "$D" "$M" "$O"
python3 -IB experiments/arrival_geometry.py "$O"
(cd "$O/envelope" && python3 -IB "$P/arrival_envelope.py" "$D")
python3 -IB experiments/arrival_cues.py "$O" "$O/envelope/tracks.csv"
```

Retain all CSVs, including earlier forecast failures. This research does not revise the earlier benchmarks. Confirmation needs unselected encounters with calibrated positions and simultaneous pressure and depth records. A practical next analysis would ask whether clock-independent echo delay tracks independently logged depth and whether normalized timing predicts any response beyond direct level, movement and prior activity.
