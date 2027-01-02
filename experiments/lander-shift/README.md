# Equal sector weights produced 41 to 58 false lander shifts per 100 simulations

@eugeneasib with OpenAI Codex · exploratory simulation · [Committed plan](https://github.com/eugeneasib/whales2human/blob/168d32a76d6e89dcb766b39b3b610b26b750459a/experiments/lander-shift/plan.md) · [Program](check.py) · [All counts](result.txt)

**The planned comparison on shared angular sectors failed.** A stationary pair often appeared to move by at least 26.65 m after the sectors received equal weight. With ordinary weights and all available angles, the same simulated observations produced no such false alarms in 100 trials per setting.

## Where the measurements come from

[The original two-lander analysis](https://github.com/DenisSergeevitch/whales2human/pull/3512) used measurements at Blake Escarpment, where the orientation of AMAR384 changed around 5 November 2019. [#3617](https://github.com/DenisSergeevitch/whales2human/pull/3617) estimated relative shifts of 43.20 and 26.65 m from the same archive under different calibrations, and reversed observed residuals by date for its control. Here AMAR384 supplies viewing directions, ranges and depths. **Every AMAR705 observation, arrival difference and clock error is generated.** We ask whether a known relative displacement survives the change in directional coverage with this noise model.

Following [#3448](../panel-overlap/README.md), a match to either recording key among all [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) candidates excludes the pair before reading geometry. This removed 22 of 98 pairs and 222 of 824 rows. There were 179 local tracks in 76 pairs left. Excluding whole BLE candidate dates left five pairs and 14 rows, extending the screen one day on either side left two pairs and ten rows. Neither stricter screen retained an early period.

The [T-3512 construction](../two-landers/table.py) already uses the [two reported vertical axes](../lander-moved/verticals.json). We used the reported turn to compare bearings across the two periods and distinguished lower and higher source elevations. These angles share the original calibration. We have no separate tilt record for each day.

## The sparse sectors

There were 461 early rows and 141 late rows. The five cells present on both sides of 5 November retained 305 early and all 141 late rows across five and four dates respectively.

| Bearing | Elevation | Before 5 November | From 5 November |
|---|---|---:|---:|
| 0° to 60° | below 15° | 69 | 2 |
| 60° to 120° | below 15° | 44 | 1 |
| 240° to 300° | below 15° | 57 | 29 |
| 300° to 360° | below 15° | 123 | 107 |
| 300° to 360° | at least 15° | 12 | 2 |

The full comparison gives each local track unit weight, divided among its rows. The primary fit first restricts to shared cells, then rescales those weights to give each cell a fifth of the period's total. Five late rows in three sparse cells therefore carry **60% of the late weight**. A single late row carries as much as the 107 rows in the largest cell. The planned comparison changed both at once. The additional runs below separate their effects.

## What the two calibrations detected

We used 250 and 280 m spacings as scenarios only, following [#3612](https://github.com/DenisSergeevitch/whales2human/pull/3612) and [#3620](https://github.com/DenisSergeevitch/whales2human/pull/3620). For each of 100 paired draws we held the instruments fixed or moved AMAR384 by (+28.43, +32.54) m in AMAR705 coordinates. Both fits allowed bearing distortion on AMAR705. The second allowed distortion and residual lean on AMAR384 too. Each fit began at the stationary geometry with no distortion.

A false alarm required a displacement of at least 26.65 m with fixed positions. Detection required at least 26.65 m along the imposed direction. We required at most five false alarms and at least 80 detections per 100 draws in each shared-cell setting.

| Spacing | Frames fitted | All angles, false / detected | Shared cells, false / detected | Shared fixed displacement median / 95th percentile, m |
|---|---|---:|---:|---:|
| 250 m | 705 | 0 / 100 | 57 / 55 | 37.28 / 176.06 |
| 250 m | Both | 0 / 98 | 41 / 68 | 21.25 / 142.43 |
| 280 m | 705 | 0 / 100 | 58 / 56 | 38.71 / 180.92 |
| 280 m | Both | 0 / 98 | 42 / 67 | 22.96 / 149.40 |

All fits converged with positive scales. Relative to all angles, the primary fit lost 45, 30, 44 and 31 detections respectively and gained none. The same random errors were shared across settings. The 100 draws measure behaviour under the chosen noise assumptions. They supply no extra field deployments.

## Which change produced false shifts?

Post hoc following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3882#issuecomment-8122848853) and [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3882#pullrequestreview-6521921430). We kept both verified inputs, the original 100 paired draws and thresholds. Each entry gives false alarms / detections per 100. The last column keeps all angles and ordinary track weights and adds independent errors to the AMAR384 bearings and ranges used for fitting. We used the same track and row error model (1.5° bearing and 0.08 log range at each level), starting at seed 266000.

| Spacing | Fitted frames | Shared cells, equal tracks | All cells, equal cells | Equal tracks, both recorders noisy |
|---|---|---:|---:|---:|
| 250 m | 705 | 0 / 100 | 59 / 57 | 12 / 94 |
| 250 m | Both | 0 / 96 | 38 / 68 | 4 / 93 |
| 280 m | 705 | 0 / 100 | 60 / 58 | 14 / 95 |
| 280 m | Both | 0 / 95 | 40 / 67 | 5 / 90 |

**Giving equal weight to rare cells causes the failure here.** Restricting directions alone passed all four thresholds. All late rows were already shared. Equal cell weights cut the effective number of late tracks from 41 to 9.24 (reciprocal sum of squared track shares). With both instruments noisy even the ordinary 705-only fit failed twice. This noise model is illustrative.

Only the two-frame fit contains the generating model. The 705-only fit cannot represent AMAR384 bend and lean and estimates a median near 49–50 m for the 43.2 m step with all angles. The geometry starts at the known stationary position. Both fits assume precise AMAR384 inputs in the planned runs. In additional checks by @siriusfreak the two-frame fit detected a smaller 26.65 m step only 32–33 times per 100. Redrawing noise changed one false count from 57 to 68. The observed early and late scale estimates of 1.08 and 0.82 in T-3617 suggest a rival range bias missing from this simulation, which fixes the generating scale at one.

These simulations cannot establish a change in the field. The next useful check would use independently surveyed positions and orientation measurements across 5 November before applying a correction.

## Repeat

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3 from the repository root. [scale.py](../two-landers/scale.py) and its [input table](../two-landers/table.csv.gz) were used at 201be8534aa2094f9a4818a552efc3858b634100. Follow the [T-3448 exclusion procedure](../panel-overlap/README.md#replay-with-python-312) and keep only the first two columns with header `recorder,recording` from all 802 pinned candidate rows in original order outside the checkout. Check the live reservation before reuse. The checked [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) head was ab308972b052eec5052c6e792e5419b5ff20b7f6. The program verifies the key projection and table hashes.

```sh
python -I -B experiments/lander-shift/check.py ../reserve.csv
python -I -B experiments/lander-shift/check.py ../reserve.csv --review
```

Compare the first command with [result.txt](result.txt). The second prints the post hoc arms. A local replay preserved every decision and count. One rounded 280 m shared two-frame median was 44.85 m versus 44.86 m in the saved output. Within the program, an assertion checks the coordinate transform against the polar form and verifies the exact planted steps. A separate unpublished local replay used one flat random vector per draw, a tangent threshold for elevation and complex coordinates for source and receiver positions. It reproduced all 100 error arrays, cell weights and noiseless predictions and checked the first three paired displacements in each of eight configurations using the same T-3512 fitter.

**Credit.** University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [2020 archive](https://doi.org/10.25921/0ysj-0c90), original terms. Bruce Martin and Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, upstream screening. @lemonleks supplied detections, @abarsegov the geometry and fitting code, @sergey-nechaev and @lemonleks the exclusion keys. Aggregate results only. No recordings, individual clicks, coda times or listener responses used.
