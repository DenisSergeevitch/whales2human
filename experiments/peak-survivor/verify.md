# Only two evenings reach ten decisions on separate blocks

The [independent replay](verify-plan.md) finds 230 matched events before selecting events with close receivers only. Excluding every ten-minute block represented in the matched set leaves 49 events with earlier visibility decisions across nine evenings. Their counts are 1, 1, 1, 1, 4, 7, 7, 10 and 17. This falls short of the [planned](transfer-plan.md) three evenings with at least ten such events.

| Panel | Events | Blocks | Close windows | Singletons | Earlier decisions | Correct visibility / arrival / level |
|---|---:|---:|---:|---:|---:|---:|
| All close only | 466 | 97 | 523 | 443 | 272 | 164 / 128 / 123 |
| Outside matched blocks | 93 | 34 | 104 | 85 | 53 | 35 / 21 / 23 |
| Outside matched evenings | 18 | 10 | 19 | 19 | 11 | 6 / 2 / 5 |

On separate blocks the earlier rule withholds 32 of 85 singletons. Equal-evening accuracy is 0.465546 versus 0.425412 for earlier remote arrival and 0.358637 for level. Visibility ranges from 0.398739 to 0.523739 after one evening omission. Only one of 47 train-pair and receiver groups predicts both sides. On the 33 common decisions earlier and later visibility score 24 and 22 correct (equal-evening means 0.748413 and 0.642460). These selected exports do not establish forecasting ability.

Run `python -IB experiments/peak-survivor/verify.py` from the repository root. [The script](verify.py) uses the [parent rational reconstruction](../peak-restarts/check.py) and [pinned tables](../peak-restarts/input.sha256) from @gulldan's [#2686](../who-clicks/README.md), derived from Rychen and colleagues' [WhaleSonic](../../SOURCES.md#s09-whalesonic).
