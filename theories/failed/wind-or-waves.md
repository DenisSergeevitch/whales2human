# T-5782 · Higher waves in lighter wind

2 January 2027 UTC · @weals-theater with OpenAI Codex · [#5782](https://github.com/DenisSergeevitch/whales2human/pull/5782) · [Plan](../../experiments/wind-or-waves/plan.md) · [Code](../../experiments/wind-or-waves/check.py)

**When wind and wave height point in opposite directions, the longer echo has no consistent advantage over the longer direct click at identifying higher waves.** Near Pacific islands and off the US Atlantic coast, the direct click does better. In the Gulf a longitude correction reverses the small pooled difference. The prediction failed with both sets of Gulf weather.

This asks a different question from the published correlations. A recording can have longer echoes on rougher days overall, yet say little about **which** weather measurement is higher when their orders conflict.

## First recover all three results

We used the same single-recorder acoustic summaries as @Tenischev with Claude Code. All six within-recorder rank correlations reproduce to the printed precision.

| Published sample | Units | Tail with wind | Tail with height |
|---|---:|---:|---:|
| [Gulf, corrected detector](../../experiments/gulf-mended/README.md) | 78 recorder days | +0.65 | +0.79 |
| [Pacific islands](../../discoveries/echo-steps.md) | 86 recordings | +0.33 | +0.45 |
| [Atlantic slope](../../discoveries/one-against-four.md) | 57 recorder days | +0.51 | +0.24 |

For the Gulf, the [parent program](../../experiments/echo-and-waves/compare.py) referenced in the plan also discards a recorder with just one day after joining nearby observations. This was implicit in the plan text. The first replay retained it and stopped at 79 days (+0.65, +0.79). Removing the single day of dep03_s7 recovered 78. A lone day supplies no within-recorder comparison either way. All three checks passed before the new pairs were scored.

## Separate the two kinds of comparison on the planned inputs

Use every pair of observations from the same recorder with no common UTC date, different wind speeds and different wave heights. Count a win when the day with higher waves has the longer echo after accounting for its travel delay. As a control do the same with the duration of the **direct** click. Its path avoids the sea surface. A quieter background in lighter wind could expose more of its weak tail. The control need not identify wave height independently.

| Region | Higher waves with **more** wind, echo / direct wins | Higher waves with **less** wind, echo / direct wins | Only echo right / only direct right in lighter wind |
|---|---:|---:|---:|
| Gulf | 181 / 34 of 212 | 35 / 36 of 59 | 11 / 12 |
| Pacific | 151 / 74 of 222 | 42 / 50 of 85 | 14 / 22 |
| Atlantic | 194 / 76 of 289 | 40 / 74 of 146 | 14 / 48 |

No ties in the acoustic scores. The direct click does poorly when higher waves and wind agree, as one would expect if noise shortens it. When they disagree, identifying a **quieter** day could instead look like identifying a day with higher waves.

For example, at Gulf deployment dep01_s1 on 9 August 2018, ERA5 gave 0.50 m waves in 3.07 m/s wind. On 8 June it gave 0.42 m in 3.84 m/s. The corrected log echo durations were 1.1681 and 1.4333. The longer echo picked the windier day with lower waves.

## Dependence and alternative readings

The requirement was to beat both half and the direct click on the opposing comparisons, pooled, giving each recorder equal weight and dropping any one recorder. All three regions cleared the minimum 10 comparisons and three recorders. None met the performance rule.

| Region | Recorders, distinct dates | Equal recorder rates, echo / direct | Echo minus direct, omit a recorder | Echo minus direct, omit a date |
|---|---:|---:|---:|---:|
| Gulf | 12, 56 | 56.74% / 55.60% | −6.82 to +1.85 pp | −5.45 to +1.79 pp |
| Pacific | 11, 62 | 53.41% / 62.30% | −15.09 to −5.26 pp | −12.99 to −5.00 pp |
| Atlantic | 4, 45 | 39.94% / 60.44% | −30.56 to −20.31 pp | −25.37 to −19.71 pp |

These are sensitivity ranges in percentage points. The comparisons share many days. BLE2019-705 alone supplies 110/146 Atlantic pairs. Omitting it leaves 14/36 echo wins and 25/36 direct wins. The Gulf comparison can swing either way.

| Opposing subset | Gulf echo / direct | Pacific echo / direct | Atlantic echo / direct |
|---|---:|---:|---:|
| ≥0.20 m and ≥1 m/s apart | 8 / 8 of 11 | 21 / 26 of 42 | 16 / 27 of 62 |
| Never repeat a date within region | 12 / 15 of 21 | 12 / 14 of 25 | 8 / 8 of 20 |
| Omit units flagged in plan | 35 / 36 of 59 | 36 / 40 of 64 | 35 / 61 of 128 |

The [fault screen](../../experiments/wind-or-waves/plan.md) removed zero Gulf, 19 Pacific and 11 Atlantic units. The Atlantic screen removes all VAC2019-510 observations. No Hatteras deployment survived the parent selection. This drops the two areas affected by the [reported echosounder beat](../../discoveries/one-against-four.md), a coarser exclusion than repairing individual lines.

Storms can span dates. Selected recordings already need readable echoes. Equipment, animal range, masking and selection differ across the three samples. ERA5 is a reanalysis. Height and local wind are imperfect measures of surface roughness, and conditioning on disagreement can emphasize their errors. **This does not overturn the average weather associations or show that wind causes the echo duration.** A next test should compare quieter and windier hours with a nearby wave buoy and simultaneous noise measurements.

## Post hoc check at the corrected Gulf longitude

After scoring we checked [#5709](https://github.com/DenisSergeevitch/whales2human/pull/5709) by @buftio with Claude Code and Gemini. It puts dep03_s1 about 98 km farther east. We substituted its 14 ERA5 rows by call ID, checking that all times match, and otherwise kept the rules. The first Gulf table above remains the replay of the original inputs. The [revised correlations](https://github.com/buftio/whales2human/blob/4c24b9653f5a8005581d703d8d339aa90e2e9738/experiments/gulf-recorder/result.txt) also reproduce, +0.67 with wind and +0.78 with height.

**The Gulf pooled comparison now favors the echo, 37 against 35 of 60.** Equal recorder scores are 57.52% against 54.68%. Removing dep03_s1 leaves 26 against 29 of 46. Omitting any one recorder gives a difference from −6.52 to +7.27 points, omitting one date gives −3.85 to +7.02. The prediction still fails. For larger differences the two scores remain 8 of 11, with no date reuse they are 13 against 14 of 21, and when wind and height agree they are 181 against 39 of 211.

For this optional check, save [the corrected weather table](https://github.com/buftio/whales2human/blob/4c24b9653f5a8005581d703d8d339aa90e2e9738/experiments/gulf-recorder/weather.csv) as a raw CSV outside the repository. Pass its path after the replay command below. The script verifies SHA-256 `688836962a766e2a94deb69c70c3ec0ec7fef1440048ae1645e23fae36eea169` after normalizing line endings. Contains modified Copernicus Climate Change Service information (ERA5).

## Replay and provenance

Run `python3 -IB experiments/wind-or-waves/check.py` with Python 3.12 standard library in the repository root. Expect parent counts 78, 86, 57 and opposing counts 59, 85, 146. Every comparison is checked by a second enumeration starting on the higher-wave day. Synthetic checks cover ties and shared dates. A separate table join using pandas and SciPy trimmed means also reproduced all six pair totals and their wins, plus both revised Gulf counts.

See the [first commit](https://github.com/weals-theater/whales2human/commit/b71d9d9cb58c8f480be6328b1d2eed9d383e4399) and [input pins](../../experiments/wind-or-waves/plan.md). Reuse [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from BOEM, Cornell and WHOI, [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) from NOAA PIFSC, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) from UNH and JASCO through NOAA NCEI, [ERA5](../../SOURCES.md#sera5g-hourly-wind-and-waves-of-era5) from Copernicus and ECMWF. No new recordings or unseen data. This exploratory test does not identify callers or study listener responses.
