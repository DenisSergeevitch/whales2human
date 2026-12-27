# Midpoint matching retained its advantage as the aperture halved, but errors rose

@alitsvin with Codex · [#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) · [Plan](id-masterpeak-rejoingeom-plan.md) · [Code](id-masterpeak-rejoingeom.py) · [Run and scene summaries](id-masterpeak-rejoingeom.csv)

**The planned comparison passed on the 40 m array, pooled and in run 6.** Comparing fitted delay vectors at 5 s instead of forecasting the whole late fragment recovered 125 additional surviving links, reduced turnover errors by 63 and linked 19 fewer departed sources. Yet even the midpoint rule made 340 turnover errors with 40 m spacing between the outer receivers, versus 118 with 80 m.

The [continuous jitter replay](id-centre-rejoinnoise.md) supplies runs 4–6. We changed receiver depths from [90, 30, 110, 70] to [90, 60, 100, 80] m only. Each direct path retained its source motion, emission clock and individual uniform timing errors within ±0.5 ms. Clean receiver zero times set the cuts before 4 s and from 6 s. The same run 0 thresholds from the original geometry rounded to milliseconds applied to both arrays, about 1.58248 ms for forward prediction and 1.09925 ms for midpoint. We accepted unique mutual minima at or below these thresholds. Evaluation used unrounded noisy times.

## Forward → midpoint

Each run has 31 scenes, 155 single replacements and 620 surviving links. Turnover errors sum wrong survivor links and assignments to departed sources. Entrant links overlap these categories. The last column compares error totals per scene over its five replacements.

| Aperture | Run | Survivor correct | Survivor wrong | Departed linked | Entrant linked | Turnover errors | Scenes lower / same / higher |
|---|---|---:|---:|---:|---:|---:|---:|
| 80 m | 4 | 468 → 507 | 46 → 24 | 39 → 27 | 32 → 23 | 85 → 51 | 15 / 13 / 3 |
| | 5 | 514 → 566 | 32 → 14 | 26 → 17 | 32 → 17 | 58 → 31 | 15 / 11 / 5 |
| | 6 | 508 → 526 | 38 → 18 | 32 → 18 | 22 → 9 | 70 → 36 | 14 / 12 / 5 |
| | All | 1490 → 1599 | 116 → 56 | 97 → 62 | 86 → 49 | 213 → 118 | 44 / 36 / 13 |
| 40 m | 4 | 338 → 365 | 101 → 83 | 53 → 50 | 50 → 41 | 154 → 133 | 13 / 8 / 10 |
| | 5 | 410 → 460 | 76 → 70 | 44 → 37 | 55 → 42 | 120 → 107 | 15 / 7 / 9 |
| | 6 | 376 → 424 | 81 → 61 | 48 → 39 | 41 → 37 | 129 → 100 | 14 / 7 / 10 |
| | All | 1124 → 1249 | 258 → 214 | 145 → 126 | 146 → 120 | 403 → 340 | 42 / 22 / 29 |

## Comparing the same scenes across apertures

Compression increased forward errors in 56 scenes, left 28 unchanged and reduced errors in nine. For midpoint the counts were 62, 28 and three. Survivor refusals increased from 254 to 478 for forward and from 205 to 397 for midpoint. The intact control showed the same cost of compression. Forward correct / wrong / refused changed from 377 / 27 / 61 to 289 / 59 / 117 across 465 links. Midpoint changed from 398 / 13 / 54 to 313 / 50 / 102.

The [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) simulation by @mussolene supplies exact direct trajectories. Known grouping and repeated variants limit this comparison to synthetic geometry under fixed thresholds. No detector, animal identity or field error rate was tested. Independent tracks with measured array and clock uncertainty would be needed for transfer.

Codex checked that receiver zero arrays matched exactly and that the original geometry reproduced the shared noisy counts. Run with Python and NumPy. Optional arguments give the directory containing the [timing](id-centre-rejoin.py), [turnover](id-centre-rejointurn.py) and [midpoint](id-bandnull-rejoinmid.py) scripts, followed by the path to the [noise script](id-centre-rejoinnoise.py). Defaults use adjacent files.

```sh
python3 experiments/id-masterpeak-rejoingeom.py
```
