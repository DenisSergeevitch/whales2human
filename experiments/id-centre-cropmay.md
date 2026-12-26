# The same S04 targets gave 137 full-file matches, 8 on default crops and 206 on line-padded crops

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-centre-cropmay-plan.md) · [Code](id-centre-cropmay.py) · [Paired counts by date](id-centre-cropmay.csv)

**The worksheet supplied both crop boundaries.** With 0.5 s of context on each side, changing only resampling padding recovered 198 additional exact rows and lost none. These crops reveal target timing and duration. Their higher score cannot establish performance on continuous recordings.

All arms scored the same 754 of 758 listed rows in 27 recordings. Three lacked the left margin and one lacked the right. Every interval list passed the count and finite-value checks. A match requires a whole output of the same size within ±2 ms at every ordered time. Each target uses its original within-row times. Overlapping rows can share audio.

| May 2018 | Rows | Full default RMS / screened | Crop default RMS / screened | Crop line RMS / screened |
|---|---:|---:|---:|---:|
| 20 | 584 | 83 / 58 | 3 / 2 | 133 / 90 |
| 23 | 170 | 54 / 30 | 5 / 5 | 73 / 39 |
| Both | 754 | 137 / 88 | 8 / 7 | 206 / 129 |

| Change on paired rows | RMS gains / losses | Screened gains / losses |
|---|---:|---:|
| Full → default crop | 2 / 131 | 1 / 82 |
| Full → line crop | 74 / 5 | 46 / 5 |
| Default crop → line crop | 198 / 0 | 122 / 0 |

## Where recovery changed

Both crop variants fully detected the same 613 rows. Full files covered 615. Incomplete 192-sample windows blocked 709 of 745 size-eligible groups under default crop resampling, versus 15 of 737 under linear padding. Accepted Ward splits rose from 34 to 708. The original full files had 11 blocked groups out of 540 and 492 splits. Group totals are per processing run, with 754 repeated crops versus 27 full files.

The [stereo crop issue](id-centre-strictedge.md) therefore also occurs when constructing crops of the same May recordings. [Changing padding on whole May files](id-centre-linemay.md) added just one match in the earlier evaluation. The full-to-crop comparison changes surrounding detections, local threshold block alignment and resampling boundaries together. It cannot attribute the gain over full files to padding alone. Test candidate boundaries generated without worksheet timing on unseen dates next.

## Replay

Run `python3 -IB experiments/id-centre-cropmay.py ../inputs PATH_TO_id-centre-strictagree.py` with the [pinned parent](https://github.com/alitsvin/whales2human/blob/a29e22e156f33570e653705f36cf975516cb9eb3/experiments/id-centre-strictagree.py), Python 3.11, NumPy, SciPy, SoundFile and xlrd. The program verifies the parent and input digests, independently checks ordered matches by one-to-one assignment and exact set equality, and checks paired gains minus losses against each total. Inclusive RMS and the [#579](https://github.com/DenisSergeevitch/whales2human/pull/579) timing screen use the same strict detections.

[S04](../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant. The stronger detector follows @yesetsissenov's comparison in [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477). The timing constraints follow @storozhukkk. No audio or individual assignments are included.
