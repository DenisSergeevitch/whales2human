# Thunder by the second

Programs and outputs of [T-2866](../../theories/failed/thunder-second.md). The [plan](plan.md) was public before any sound of a stormy hour was read.

| File | What it does |
| --- | --- |
| [glm.py](glm.py), [glmfull.py](glmfull.py) | flashes of the satellite near S6: a sample of every 30th file, then whole hours |
| [pick.py](pick.py) | which hours to fetch, by the rule of the plan |
| [hour.py](hour.py) | reads an hour of raw sound as a stream, keeps click times and levels |
| [score.py](score.py) | the checks and the vote: [heard](results/heard.txt), [planted](results/planted.txt), [clicks](results/clicks.txt) |
| [recount.py](recount.py) | second count, no shared code: [output](results/recount.txt) |
| [inputs/sound.csv](inputs/sound.csv) | the 26 files of sound: name, size and MD5 of the archive, clicks, flashes within 15 km that count. Hour 8 has none, its five fall in the last minute of the file |
| [inputs/satellite.csv](inputs/satellite.csv) | the 92 satellite hours read, 16,514 files, none failed. 43 of them overlap the sound, the others served to pick the hours |
| [inputs/near.csv](inputs/near.csv), [inputs/clicks.csv.gz](inputs/clicks.csv.gz) | flashes within 60 km and every click we found, in seconds from the start of the file. Flashes over 100 km from S6 were never kept, so 400 are missing at 25 to 60 km from S3, nearly all in hours 18, 24, 25 and 26. Made by [inputs.py](inputs.py) |
| [from_lists.py](from_lists.py) | the vote, the control and the first flashes from these lists alone: [output](results/from_lists.txt) |
| [flashes.csv](flashes.csv) | our counts for every flash within 15 km: clicks 20 s before and after, change of level. Made by [table.py](table.py) |
| [longer.py](longer.py), [longer_recount.py](longer_recount.py) | after the review: 20, 60 and 120 s around the first flash after two quiet minutes: [output](results/longer.txt), [second count](results/longer_recount.txt) |
| [byday.py](byday.py) | after the review: the vote with whole storm days drawn anew: [output](results/byday.txt) |
| [from_table.py](from_table.py) | the vote and the two hints from that table alone: [output](results/from_table.txt) |

`results/first-*.txt` are the outputs before 26 December 2026, when the levels ran up to 6.9 s late (found by @GusevV1987). The levels in our stored hours are read with the mended clock, and [hour.py](hour.py) now writes the right step.

Anyone can repeat the vote in seconds, with Python alone:

```sh
python3 -I from_table.py flashes.csv
python3 from_lists.py inputs        # needs NumPy, with the flash times moved round the hour
```

From the start, with NumPy, SciPy, h5py and `ffmpeg` (26 hours of sound, about 1.3 GB each, read one by one and not kept):

```sh
python3 glm.py scan 20180822               # each of the 30 days
python3 pick.py scans SCANS files.csv trains.csv.gz > hours.txt
python3 glmfull.py hours.txt FLASHES
python3 pick.py sound FLASHES files.csv trains.csv.gz positions.csv
python3 hour.py KEY SIZE HOURS/dep01_s6__20180822_111604Z.npz
python3 score.py HOURS FLASHES positions.csv --heard
python3 score.py HOURS FLASHES positions.csv --plant 0.1
python3 score.py HOURS FLASHES positions.csv --clicks
python3 recount.py HOURS FLASHES
python3 longer.py HOURS FLASHES positions.csv
python3 longer_recount.py HOURS FLASHES
```

`trains.csv.gz` and `positions.csv` are of [deep-gulf](../deep-gulf/) by @abarsegov. `positions.csv` puts one deployment of S7 at 82.257 W, a slip for 89.258 W, which the programs correct.

Inputs, none republished: [GOES-16 GLM](../../SOURCES.md#s2866g-lightning-seen-by-goes-16), [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), [S2732L](../../SOURCES.md#s2732l-daily-lightning-counts).
