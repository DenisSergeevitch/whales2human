# Did a lander move?

[Page](../adeon/lander-moved.md). Python 3.11 or later with numpy, scipy and matplotlib. Without audio, five minutes:

```sh
cd experiments/lander-moved
python3 moved.py step windows.csv.gz                        # step.txt
python3 moved.py blocks windows.csv.gz                      # blocks.txt
python3 moved.py verticals windows.csv.gz verticals.json    # verticals.txt
python3 second.py both.csv.gz verticals.json                # second.txt, and the vertical from 5 November 2019
python3 horizon.py show horizon.csv                         # horizon.txt
python3 both.py compare both.csv.gz verticals.json          # both.txt
python3 figure.py depth-by-two.png
```

Expect a step of **9.0 degrees between 26 August and 3 October 2019**, another of **7.8 degrees on 5 November**, and on two landers **4% of 135 whales more than 100 m apart** from 28 October to 4 November. The fourth stand has a [plan of its own](plan-november.md).

**From the audio.** Make clicks and tracks with [`../adeon/scan.py`](../adeon/scan.py) from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), as for [the shared course](../../discoveries/shared-course.md). `D` holds `ble384.pkl`, `ble705.pkl` and their folders of clicks:

```sh
python3 moved.py windows "$D"/ble384.pkl "$D"/ble384/clicks windows.csv.gz
python3 horizon.py read "$D"/ble384.pkl "$D"/ble384/clicks verticals.json horizon.csv
python3 both.py match "$D"/ble384.pkl "$D"/ble384/clicks "$D"/ble705.pkl "$D"/ble705/clicks both.csv.gz
python3 follow.py "$D"/ble384.pkl "$D"/ble384/clicks verticals.json "$D"/new/ble384.pkl      # follow.txt. With --season it gives the tracks of echo_check.py back, to the last digit
sh rescore.sh PLAIN CHECKED scores/after
python3 other_shape.py "$D"/ble384.pkl "$D"/ble384/clicks "$D"/ble705.pkl both.csv.gz verticals.json      # other-shape.txt
```

`PLAIN` and `CHECKED` hold the tracks of all landers before and after `echo_check.py`. No step needs a manual decision. The four outputs with `forecast` or `three-seasons` in their names come from [`../moves-together`](../moves-together) with the corrected table of 2018 to 2019, `scores/before` with the published one. `scores/three` holds all of it with three stands, as this page had it until 25 December 2026, `scores/other-shape` with the shape and leans of @lemonleks, on the tracks of [#3016](https://github.com/DenisSergeevitch/whales2human/pull/3016). `forecast-table.txt` is made by the program of [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331). `others.txt` holds `step` for the eleven other landers, made the same way. `moment.txt` holds `after.py`, `hour.py score` and `moves.py` of [`../moves-together`](../moves-together) on the corrected tracks of all three seasons.

**Programs that read our tables and not the tracks**, most of them studies of others:

```sh
python3 again.py scores/after/again      # numpy, no audio, two minutes
```

Expect +0.308 (+0.151 to +0.466) on 91 days in `depth-equal-days.txt`, and +0.530 and +0.280 in `forecast-equal-days.txt`.

## Tables

| Table | What is in it |
| --- | --- |
| `windows.csv.gz` | 18,809 half minutes of one whale on AMAR384: direction of the direct sound and of the echo in the frame of the array, delay in s. First row: the published vertical |
| `horizon.csv` | for each recording, sounds and those more than 3 degrees below the horizon by each vertical |
| `both.csv.gz` | 885 half minutes of 264 whales heard on both landers |
| `verticals.json` | the vertical of each stand. From 5 November 2019 it comes from AMAR705 |

Tables of other pages that rest on this lander, corrected here for range (#2272) and vertical. `rescore.sh` writes them. `later-forecasts.csv` comes from `season_tables.py later`.

| In `tables/` | In place of |
| --- | --- |
| `first-minutes.csv`, `first-pairs.csv` | the same names in [`../adeon`](../adeon), depths and pairs of 2018 to 2019 |
| `later-forecasts.csv` | the same name in `../adeon` |
| `tide-depth-development.csv` | the same name in `../adeon` |
| `development-whales.csv` | the same name in [`../moves-together`](../moves-together) |
| `whales.csv` | the same name in [`../depth-ahead`](../depth-ahead) and [`../depth-by-distance`](../depth-by-distance) |
