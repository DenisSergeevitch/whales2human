# Before a gale

Programs and outputs of [T-2906](../../theories/failed/before-gale.md). The [plan](plan.md) was public before any true date of a gale was laid over the whales.

| File | What it does |
| --- | --- |
| [before.py](before.py) | the vote with the true dates and the power on wrong ones: [output](results/vote.txt) |
| [recount.py](recount.py) | second count, no shared code, Python alone: [output](results/recount.txt) |
| `first-*.txt` in [results](results/) | the outputs before the correction: [power, before the plan](results/first-wrong-dates.txt), [vote](results/first-vote.txt), [second count](results/first-recount.txt), [days](results/first-days.txt). They still hold files of S9 with wrong dates. `--first` repeats them |
| [wind.csv.gz](wind.csv.gz), [wind.py](wind.py) | hourly wind at ten places, UTC, and the full request that made it |
| [files.py](files.py) | makes `FILES.csv` from the public list of the archive |
| [days.py](days.py) | after the vote: day by day and by year, [output](results/days.txt) |

```sh
python3 -I files.py > FILES.csv
python3 before.py HOURS.csv FILES.csv TRAINS.csv.gz wind.csv.gz          # wrong dates only
python3 before.py HOURS.csv FILES.csv TRAINS.csv.gz wind.csv.gz --real
python3 -I recount.py HOURS.csv FILES.csv TRAINS.csv.gz wind.csv.gz
python3 days.py HOURS.csv FILES.csv TRAINS.csv.gz wind.csv.gz
```

- `HOURS.csv`: made from the archive of [S397G](../../SOURCES.md#s397g-gulf-click-classes) by [hours.py](../gulf-calendar/hours.py).
- `TRAINS.csv.gz`: [trains.csv.gz](../deep-gulf/trains.csv.gz) of @abarsegov, all 18 deployments. `FILES.csv` lists the 72,901 sound files of [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) as `deployment,start,name`. The time is the one in the name of the file, UTC.
- `wind.csv.gz`: `wind_speed_10m` of ERA5 in m/s, one row an hour, blank where a place was not asked. MC (28.846, -88.465), GC (27.557, -91.167) and DT (25.531, -84.633) from 2010-05-01 to 2017-08-01, and A (28.387, -89.685), B (28.011, -89.674), C (27.643, -89.242), D (27.868, -89.42), E (28.660, -88.830), F (28.180, -88.835) and G (28.491, -89.258) from 2018-05-01 to 2020-10-31. Contains modified Copernicus Climate Change Service information (ERA5), asked 25 December 2026 through [Open-Meteo](https://open-meteo.com/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
