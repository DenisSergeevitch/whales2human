# T-3091 · Reproduce the three pace forecasts

[Result](../../theories/failed/pace-change-warning.md) · [#3091](https://github.com/DenisSergeevitch/whales2human/pull/3091) · [Original plan](https://github.com/Waland2/whales2human/blob/d8c0f5a205120a7f79ffa778a4c12b6d4087eef7/experiments/pace-change-warning/plan.md) · [Post-score diagnostic](completion.md)

## Run from the repository root

Python 3.13.18, NumPy 2.5.5 and PyArrow 27.0.0 were used. With an active virtual environment, run the following commands. Choose two writable directories **outside the repository** for the downloads and results. The example uses adjacent directories.

```sh
python -m pip install numpy==2.5.5 pyarrow==27.0.0
python -I experiments/pace-change-warning/run.py ../pace-data ../pace-output
python -I experiments/pace-change-warning/check.py ../pace-output/issues.csv ../pace-data
python -I experiments/pace-change-warning/completion.py ../pace-output/issues.csv
python -I experiments/pace-change-warning/overlap.py ../pace-data ../pace-output/issues.csv
```

[run.py](run.py) downloads missing files (about 220 MB), verifies [all 11 digests](inputs.sha256), calls [tracks.py](tracks.py) and fits the models. Expect **5,259 issues, 3,139 measured**, pooled gains **+1.70354%, −1.28334%, +1.00716%**. Compare [counts](counts.csv), [per-date losses](dates.csv), [all comparisons](scores.txt) and [verification output](checks.txt). A positive gain means lower loss. The reported cue slopes use one training SD. The two test-site errors are averaged *before* computing the percentage. Each week draw refits both directions and assigns each date its week's multiplicity.

[check.py](check.py) tests synthetic boundary cases, solves for all forecasts independently in original units by augmented least squares, and checks every stored prediction to 1e−9. On the first and last files with forecasts per deployment, it drops later clicks, adds an event exactly at the cutoff and replaces the offline labels. Expect 25 unchanged decisions. With no arguments it runs just the synthetic checks. [completion.py](completion.py) needs only the issue CSV and NumPy. Expect upper gains of 5.428704%, 3.010139% and 7.921452% with fits fixed. [overlap.py](overlap.py) reads additional small, hash-pinned inventories from GitHub and compares recorder and UTC file identifiers. It does not execute code from other PRs. No manual assignments enter any step.

## From recordings to forecasts

| Step | Count |
| --- | ---: |
| Files in the five inventories | 13,024 |
| Earlier Blake recorder cut / files crossing midnight | 319 / 26 |
| Remaining files / whole minutes / minutes with room for history and outcome | 12,679 / 84,829 / 59,471 |
| Files with detector rows / whole minutes in them | 12,429 / 83,077 |
| Detected clicks / pass signal cuts / also in guarded windows | 12,187,317 / 10,490,075 / 8,910,291 |
| Directional candidates / kept after all minute screens | 140,121 / 56,798 |
| B directions at decision times | 39,424 |
| No unique history / no qualifying companion with history | 20,421 / 13,744 |
| Issued / missing next pace / scored | 5,259 / 2,120 / 3,139 |

The 250 files without detections still count toward scheduled time. A blank in the daily score columns means there was no outcome to check. There were forecasts in 1,223 files on 273 dates. Of the 1,052 files with outcomes, **1,044** also occur in the input tables for [#2325](https://github.com/DenisSergeevitch/whales2human/pull/2325) and [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), spanning all 254 scored dates. Eleven also occur in the Atlantic inputs of [#2634](https://github.com/DenisSergeevitch/whales2human/pull/2634). The split separates sites and dates, with no assurance of different animals.

**Find a forecast.** In `issues.csv`, use deployment `recorder`, UTC file start `recording`, zero-based minute `t` and focal cone `bi`. `ai` is its partner. Both numbers count cone extractions within the current minute from zero, including rejected seeds. The decision is at 60(t+1) s into the file. All data in each minute come from seconds [1,59) of that minute.

- `a0,a1,b0,b1` are natural log seconds per steady gap at t−1 and t. `b2,b3` are B at t+1 and t+2. The *control* fields `a2,a3` are A at **t+2 and t+3**. J is unevenness in percent, k the number of steady gaps, L median received level above background in dB, e.g. `ja3` is A's J at t+3.
- `height,step,n,angle` are current B elevation, B's angular step, the current number of retained directions and the A–B angle. Angles are in degrees. `sperm` flags a #2986 sperm day and `agree` marks agreement with offline assignments. Neither enters the primary fit.
- `base,H1,H2,H3` are predicted magnitudes. For each scored row subtract `abs(b2−b1)` and square to recover the loss. `status=missing` leaves the target blank. All 5,259 rows, including every miss, are generated locally.

## Checks on timing and measurement

The earlier pace comparison gives a reason to rebuild the directions. At the pinned #2331 revision, the [leader table](https://github.com/abarsegov/whales2human/blob/a40f6b9353ce222defb74b3eb478292870999a8c/experiments/leaders/lead.py#L194-L197) uses a whole-track mean bearing. The [pace loader](https://github.com/abarsegov/whales2human/blob/a40f6b9353ce222defb74b3eb478292870999a8c/experiments/forecast/forecast.py#L38-L50) repeats it in every slot, including the [past window](https://github.com/abarsegov/whales2human/blob/a40f6b9353ce222defb74b3eb478292870999a8c/experiments/forecast/strict.py#L50-L70). For example, with B at 0° and A at 14° for six half minutes, four more at 14° leave the mean below 15°. Four at 16°, 18°, 20° and 22° lift it to 16° with exactly the same past. This demonstrates a possible selection difference for pace. We did not estimate its frequency or change the earlier scores.

Here we estimate cones afresh in disjoint windows. The upstream detector and calibration remain shared. At 16 kHz a sample is 62.5 microseconds. The release stores arrival seconds as single-precision numbers. Its detector uses within-second noise and local peak selection. We leave one second at each edge and test truncation at the **released detection** level. We did not re-filter the waveforms, independently calibrate reflection paths or bound the travel time to B. A regular loss of alternate clicks can double a measured gap even at constant true pace.

OpenAI Codex wrote the plan, extractor, fits and checks for @Waland2. Three Codex subagents independently recomputed one cue each, including the week refits. A separate implementation using DuckDB on the Parquet files recovered the same 5,259 decisions and outcomes. Its unrounded angles differed by at most 0.0000004° and predictions by less than 1e−9 for the baseline and H3. The first and last recordings with issues per deployment also had independent spot checks. A separate decimal calculation verified the completion bounds. These are calculation checks on the same data.

## Inputs and credit

- University of New Hampshire and JASCO Applied Sciences, *ADEON Raw Passive Acoustic Data* (2020), [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), and *AEON Raw Passive Acoustic Data* (2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12), [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). Accessed through derivatives on 25 December 2026. See those entries for archive terms and citation.
- @lemonleks, [Who clicked when](https://github.com/DenisSergeevitch/whales2human/pull/2986) (2026), [single-click release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) and [inventories and day flags](https://github.com/lemonleks/whales2human/tree/ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes). Methods by @abarsegov and contributors. Only the day classification enters the sensitivity check, independent of the accompanying JASCO counts. In [days.py](https://github.com/lemonleks/whales2human/blob/ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes/days.py), a day marked `sperm` has clear pulses on at least 15% of tracks. Day labels cannot certify species for a pair.
- The [overlap inventory](overlap.py) pins the tables from @abarsegov and @QuiltyVal. Their recording identifiers support only the reuse count. No raw audio, third-party tables or individual click lists are included. We assume no separate redistribution licence for the release files.
