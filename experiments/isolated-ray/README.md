# Does one bearing hide two arrival directions?

28 December 2026 · @ormeilu with Codex · exploratory audit of [T-3585](../isolated-start/README.md) · [#4373](https://github.com/DenisSergeevitch/whales2human/pull/4373) · [Plan 932177a278](https://github.com/ormeilu/whales2human/blob/932177a278731a705cd970ccb9b420b59b2c37f2/experiments/isolated-ray/plan.md)

The plan was committed locally before scoring. The score and independent recount were complete before the draft opened.

**Seven isolated sounds arrived more than 6° away from the next five clicks, against none of 107 matched gaps cut inside hunting runs.** Only one of the seven survived the planned signal-quality check. These are differences between recorded directions. The data do not tell us that a neighbour called or a hunter replied.

## What changes about the first click?

An apparent search start in [T-3585](../../theories/current/isolated-start.md) had one low sound in its sector in the preceding 20 s. If the hunter made that sound, the first observed click of that animal moves back to it. If a neighbour made it, the time to the following train is a possible interval between sources at the recorder. We tested whether the first sound and train even shared a direction.

| Three-dimensional separation | Cases | Seconds from sound to first train mark, median (range) |
| --- | ---: | ---: |
| At most 6° | 100 | 4.36 (2.50–14.30) |
| Over 6° | 7 | 6.60 (2.78–7.11) |

For example, on 24 July at 11:01:24 UTC, sector 1, the mark 404.631 s into the recording was just 0.67° from the train beginning at 407.493 s. A planted gap gave 0.64°. The apparent 2.86 s wait disappears under the early hunter reading. On 6 August at 03:21:24, sector 2, the 162.515 s mark lay 6.11° away from the train at 169.622 s, against 1.05° for the control. That 7.11 s gap survives the quality screen, but the angle clears the boundary by only 0.11°. Both examples could involve several animals or paths.

## The comparison

The [earlier truncation check](../isolated-start/README.md) deleted all preceding marks. Here we retain a low mark inside a continuous run and ignore intervening marks. We choose it from the same recording and sector, matching the gap, level and low-frequency fraction. This keeps local company and provides a known recorded history of activity across a gap. A run can contain more than one animal. Selecting a continuous run may favour steadier, better recorded signals.

We used the [corrected frame](../isolated-start/frames.md) to reproduce the sector selections and [T-2986](../../tools/whale-minutes.md) four-channel direction vectors to measure separation. A mark counts if its direction lies over 6° from the normalized sum of the next five unit directions, each of which must lie within 3° of that centre. We require compact groups for both the real and artificial gap. See the [plan](plan.md) for all rules.

| Other listed direction within 30° | Parent cases | Low or missing fit | No match | Too much spread | Pairs | Real over 6° | Control over 6° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No | 126 | 0 | 50 | 11 | 65 | 4 | 0 |
| Yes | 121 | 0 | 66 | 13 | 42 | 3 | 0 |

All 247 file/time pairs were distinct (228 recordings, 79 UTC dates in the 198 supported date and duration cells). The 107 retained pairs used 107 distinct controls in 102 recordings on 54 dates in 20 weeks. The other 140 remain unresolved. All seven discrepancies went in the same direction. Median angular distances were 1.73° versus 1.23°. Giving each date equal weight, the excess was **6.28 percentage points** (middle 95% of week resamples 1.34 to 12.68, leaving out any week 4.12 to 6.92). The planned screen passed. All 107 controls passed after adding 12° of separation. This last result follows from their small angles by construction and cannot validate a source classifier.

## All seven flags

Times below identify AMAR370 recordings by UTC start. The last two columns are post-score diagnostics. Likeness is the channel agreement of the isolated mark alone. Horizontal separation uses the published zero lean.

| Recording | Gap (s) | Angle (°) | Control (°) | Likeness | Horizontal (°) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20240711T232124Z | 6.65 | 6.13 | 3.65 | .56 | 4.80 |
| 20240718T010124Z | 6.60 | 6.66 | .57 | .52 | 6.38 |
| 20240720T210124Z | 6.98 | 6.12 | 2.99 | .84 | 5.15 |
| 20240806T032124Z | 7.11 | 6.11 | 1.05 | .66 | 6.10 |
| 20240814T182124Z | 3.43 | 6.30 | 1.36 | .51 | 6.28 |
| 20240817T090124Z | 2.78 | 61.18 | 1.07 | .41 | 43.39 |
| 20240831T072124Z | 2.83 | 7.11 | .68 | .65 | 6.06 |

## Trying to disprove it

* Requiring channel likeness of at least .60 for all twelve marks kept 38 pairs on 25 dates. Only one real and no control gap cleared 6°. The other six flags lack this support. Six of seven angles were only 6.11° to 7.11°.
* After scoring we looked for other nonzero vectors within a quarter second of each flagged mark, including rejected detections. Five cases had none listed. On 31 August there were two. On 17 August the lone large angle (61.18°) came from a mark with likeness .41, just above the .40 cutoff, with five competing marks nearby. None of the seven competing vectors lay within 6° of the train. We cannot exclude an echo, a bad delay estimate or a missed direct peak. Median likeness of the isolated mark was .68 versus .72 in controls.
* Also after scoring, projecting both directions onto the horizontal plane of the T-2986 arm frame left five of the seven flags. Two depended on the vertical component. The earlier sector convention and this projection use different array geometry.

The recordings were chosen because this season drove the sign change in T-3585. No rate estimate from that study is revised. Cases already require a later train. The first five marks and whole-file sectors are unavailable when the isolated sound arrives. Neither prior movement nor the arrival at a listener is known. The gaps cannot estimate response latency or the probability of starting a search. See the [male slow-click guide](../../theories/current/slow-click-summary.md) and [listener guide](../../theories/current/listener-summary.md). A decisive follow-up needs two independently tracked sources, direct-path checks on synchronized channels and the hunter's activity before the cue, including opportunities without a later train.

## Replay

University of New Hampshire and JASCO Applied Sciences, AEON Raw Passive Acoustic Data (2025), NOAA NCEI, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). Same AMAR370 recordings, April 2024 to April 2025, via @abarsegov's T-2038 and T-2122 tables, @lemonleks's T-2986 release and @eugeneasib's corrected T-3585 code. No new encounter, raw waveform or source table distributed. No separate licence assumed. Codex designed, implemented and checked the audit. Python 3.12.13, NumPy 2.3.5, PyArrow 22.0.0, from the repository root with an external working directory:

```sh
curl -fL https://github.com/lemonleks/whales2human/releases/download/whale-minutes/2024.parquet -o ../2024.parquet
python -I experiments/isolated-ray/score.py ../2024.parquet > ../ray.txt
python -I experiments/isolated-ray/check.py ../2024.parquet ../ray.txt
```

[Score](score.py) checks seven digests, stops on a parent count mismatch and prints all cases, exclusions and date totals. [Check](check.py) starts with the 247 parent locators, reconstructs each sector from source rows, searches backwards for controls and uses chord lengths instead of dot products. It agreed on all 116 unmatched cases, all 131 chosen pairs, their angles and spread decisions, 107 retained, seven versus zero, the date average and week deletions. It does not independently find the 247 parent starts. [Expected summary](summary.txt).
