# Newly audible neighbours did not improve the next-minute vertical drift forecast

The registered forecast for Blainville's beaked whales failed. On 510 windows across eight previously studied dates, next-minute absolute departure from recent vertical drift had a mean absolute error of **14.817 m** with newly audible neighbours, **14.791 m** from the wearer's history and acoustic state, and **14.834 m** with neighbour gains after the target minute. These are equal-date means from leave-one-date-out forecasts. The 0.17% loss against the history-and-acoustic baseline missed the registered goal of a 5% improvement. The population effect remains unresolved.

Owner @SeiOkami with Codex · 26 December 2026 · local exploratory reanalysis. The [registered plan](plan.md) was committed before scoring. The original file was evaluated locally before any public draft. This follows [#2814](https://github.com/DenisSergeevitch/whales2human/pull/2814), which measured signed depth change, pauses and own click level on these same encounters. The new outcome measures vertical departures in either direction. The analysis leaves the conclusions of #2814 in place.

## Paired comparisons

Positive error differences favor the registered forecast. The intervals use the eight paired date means and describe uncertainty across that small sample.

| Comparison or decision component | Result |
| --- | ---: |
| History and acoustic state MAE minus registered forecast MAE | −0.026 m (95% t interval −0.064 to +0.012 m) |
| Reverse-time MAE minus registered forecast MAE | +0.017 m (−0.086 to +0.119 m) |
| Forecast coefficient across leave-one-date-out fits | −0.202 m per new source (positive in 3/8 folds) |
| Wearer history MAE with no acoustic-state features | 14.905 m |
| Wearer history plus neighbour gain, no acoustic-state features | 14.935 m |
| Acoustic baseline / registered / reverse-time MAE after removing the date with most gains | 15.507 / 15.563 / 15.596 m |

The largest contribution was 33 of 139 windows with a gain; dropping its date and refitting still worsened the forecast against the baseline. The registered forecast lost to the baseline on 261 of 510 windows and to the reverse-time forecast on 269 of 510, with no exact ties. It improved date-level MAE on three of eight dates against the acoustic baseline and four of eight against the reverse-time control. The table shows the date groups in recording-date order without original identifiers.

| Date group | Windows | Gains | Acoustic baseline MAE (m) | Registered MAE (m) | Reverse-time MAE (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 111 | 33 | 11.934 | 11.933 | 12.124 |
| 2 | 42 | 7 | 9.995 | 9.999 | 9.988 |
| 3 | 94 | 26 | 18.994 | 18.996 | 19.058 |
| 4 | 22 | 5 | 19.264 | 19.376 | 19.225 |
| 5 | 62 | 13 | 21.031 | 21.077 | 20.949 |
| 6 | 83 | 23 | 9.818 | 9.813 | 9.786 |
| 7 | 18 | 7 | 13.168 | 13.146 | 13.307 |
| 8 | 78 | 25 | 14.128 | 14.195 | 14.231 |

Of 606 source minutes from 24 dives, 48 first or second minutes lacked two earlier minutes, 24 lacked a target minute, and 24 penultimate minutes lacked the final reverse-time predictor input. All otherwise eligible windows had the required fields. The paired-tag date contributed one group.

## Detectability and limits

In the planned diagnostic on 582 adjacent-minute pairs, adding same-minute changes of the wearer's pause duration and click level reduced count error from 0.6459 to 0.6431 sources (0.43%, four dates improved). Mean physical coefficients were +0.0144 sources per extra second of pause and +0.0131 sources per additional dB of the wearer's click level. The pause coefficient points in the direction expected if pausing makes other animals easier to register. The level coefficient points in the opposite direction to simple masking by the wearer's louder clicks. This small diagnostic neither identifies changes in audibility nor provides an independent measure of neighbours.

Of 200 shifted-count draws at each planted effect, the full rule passed 0 with no planted change, 112 with +10 m per additional source and 3 with +5 m. Every draw met support requirements. Recovery at 10 m was 56%, below the planned 80% mark. The missed forecast cannot exclude responses of that size. The minute table fixes neither the identity of each neighbour nor the within-minute order of sound arrival and movement. Changes in orientation, shared hunting context and detectability remain possible. These are Blainville's beaked whale observations with no inference about sperm whales. Independent sub-minute sound and movement on two synchronized tags, with validated caller paths and detection coverage, would be needed to distinguish a response from these alternatives.

## Replay

Use the workbook described by [S2814B](../../SOURCES.md#s2814b-beaked-whales-heard-on-a-tag) from Alcázar-Treviño, Johnson, Arranz, Warren, Pérez-González, Marques, Madsen and Aguilar de Soto. The workbook is CC0, [Dryad 10.5061/dryad.gqnk98sm0](https://doi.org/10.5061/dryad.gqnk98sm0), [Zenodo 4306814](https://zenodo.org/records/4306814). Both scripts verify SHA-256 from the plan. Tested with Python 3.11.9, NumPy 1.26.4 and openpyxl 3.1.5, using one numerical thread. The checker reads XLSX XML directly and uses an augmented least-squares fit. It independently recovered the sample, paired errors, exclusions, decision and calibration counts.

~~~sh
python -I -X utf8 experiments/recheck-heard-gains-vertical-drift/score.py path/to/Blainvilles_per_min.xlsx
python -I -X utf8 experiments/recheck-heard-gains-vertical-drift/check.py path/to/Blainvilles_per_min.xlsx
~~~

For a case-level replay, pass the same private output filename with the optional argument described below. The checker verifies the actual and predicted values, and reads the ties-or-losses flags for the two comparisons. Keep this file outside the public tree.

~~~sh
python -I -X utf8 experiments/recheck-heard-gains-vertical-drift/score.py path/to/Blainvilles_per_min.xlsx --cases path/to/private-cases.json
python -I -X utf8 experiments/recheck-heard-gains-vertical-drift/check.py path/to/Blainvilles_per_min.xlsx --cases path/to/private-cases.json
~~~
