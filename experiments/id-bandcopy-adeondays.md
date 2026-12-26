# The main T-1570 spectrum gain survives, but the additional BLE panel loses its fourth date

[Plan](id-bandcopy-adeondays-plan.md) · [Code](id_bandcopy_adeondays.py) · [Flags](id-bandcopy-adeondays-flags.csv) · [Inventory](id-bandcopy-adeondays-inventory.csv) · [Daily scores](id-bandcopy-adeondays-daily.csv) · [Summaries](id-bandcopy-adeondays-summary.csv) · [Cache hashes](id-bandcopy-adeondays-cache.csv)

The [T-3162 audit](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies.csv) lacked the T-1570 cache. All 62 original derived files were available locally. Independent backward history checks passed. Before screening, the main panel reproduced 96 tracks, 36,690 marks and 16 eligible dates, as well as both published balanced accuracies, all five gate counts and the four additional BLE date scores in aggregate.

| Panel | Excluded | Dates | Timing + level | Add spectrum | Gain, pp | Disjoint gain, pp |
|---|---|---:|---:|---:|---:|---:|
| Main | None or geometry only | 16 | 85.05% | 91.80% | 6.74 | 6.26 |
| Main | Days or both | 15 | 84.49% | 91.30% | 6.81 | 6.16 |
| Extra BLE | None | 4 | 79.00% | 86.13% | 7.12 | 8.18 |
| Extra BLE | Days | 4 | 79.07% | 85.80% | 6.72 | 7.66 |
| Extra BLE | Geometry | 3 | 80.86% | 87.84% | 6.98 | 8.26 |
| Extra BLE | Both | 3 | 80.87% | 87.55% | 6.67 | 7.71 |

Gains use unrounded proportions. Each training fit uses eligible dates at the other site. The additional dates use the corresponding SAV fit. Correct histories are supplied. Accuracy gives equal weight to the two answers within each date and equal weight to dates. Greedy disjoint cases share no marks within date. Track reuse remains possible.

**Main comparison.** Only SAV509 on 17 April 2019 intersects the 18 recorder-day flags, removing 1,340 represented and 1,282 neither queries. May 3, 2020 remains because its recording is SAV679 and the flag is for BLE705. The 15 retained dates all improved, by 6.19 points averaged at BLE and 7.73 at SAV. Omitting each date score left +6.30 to +7.09 points. Swapping the two spectral blocks scored 43.85%. The original closed comparison still meets its criteria.

The fixed .80/.20 gate made 2,330 correct and eight wrong assignments among 11,492 represented queries and held 9,154. False assignments among neither queries rose from 141/9,482 (1.49%) to 166/8,200 (2.02%) despite fewer queries. Retaining individual predictions and deleting a date afterwards would miss the change in training.

**Additional BLE comparison.** The date screen changes only SAV training. Both recorder gains remain positive (+6.08 and +7.37 points), with +6.42 to +7.21 points after any date-score omission. The geometry screen removes the three recordings of BLE384 on 28 October 2019. Both geometry rows are descriptive. Three dates fall short of the [planned four-date minimum](id-adeonline-plan.md#replication-on-the-remaining-1152-ble-files). This audit does not rerun the separate .95 model or feedback experiment.

[Holding the retained queries fixed](id-bandcopy-adeonchanges.md) separates two effects. Dropping the SAV test date removes two false assignments. Retraining then introduces 48 and withdraws 21 on BLE. The same candidate led before and after each of those 69 threshold changes.

## What was excluded

Use all 18 recorder-day keys with kind other in [days.csv](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/days.csv). For the four instruments take the seven native-mast periods from [verticals.csv](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies/verticals.csv). Mark either height_bad or bearing_bad as a flag starting on the stated day, following the [native screen](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies/without.py). No periods were unknown. The T-1570 extractor uses the T-1435 pipeline with channel 3 at the corner and equal-length arms. This justifies the native screen as a sensitivity check.

All original tracks, pooled recorder arm calibration and spectral species selection remain embedded in the cache. Excluded files could have contributed to pooled calibration. Rebuilding geometry and tracking would require inputs absent from these arrays. A flag does not establish species or a particular mistaken direction. No inference about individual identity follows.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90), the authors of T-1060 and T-1435, and @lemonleks for the T-3162 screens. Use the existing [main](id-adeonline-replay.md) and [additional](id-adeonline-ble.md) derived arrays under adeonline-data and ble-rep in the input directory. No audio is read. Python 3.11 with NumPy 2.3.5, SciPy and SoundFile imports the original scorers from local Git revision 134c8a46e in a temporary directory. The cache hashes identify the local files used. Regenerated NPZ container bytes may vary.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandcopy_adeondays.py ../inputs
```

## T-1641 gap transfer

[Replay](id-bandcopy-adeongap.md) · Excluding one SAV training date leaves zero answers at 0.95. At fixed volume the natural outsider count among issued links rises from 7 to 10. Screening geometry leaves no BLE pairs.

## T-1622 peak transfer

[Replay](id-bandcopy-adeonpeaks.md) · After the same day exclusion full pick precision is 86.07% and 88.19%, below 90% in both directions. Equal budgets tie on recovered sequences.
