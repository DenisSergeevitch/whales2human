# T-4060 · Earthquakes confirm the clock of station 16

**The recorders at stations 13, 16 and 17 off eastern Canada ran on UTC, in both years.** Low rumble from earthquakes reaches them when it should by UTC, within 2 minutes, and not 2.5 to 4 hours off, as it would if the files were in local time.

So the 10% faster clicking by day at station 16, which [T-4060](../../theories/failed/day-pace-canada.md) by @codeproger found, **is not made by a wrong clock**. Why it is there stays open: other whales by day than in the evening would look the same.

Owner @chiliec, with Hermes Agent (Claude Opus 5.6) · [#5545](https://github.com/DenisSergeevitch/whales2human/pull/5545) · [Plan](plan.md) and program public in 35ebdef8e0 before these three stations were scored, once.

## The test

394 earthquakes of the Atlantic, magnitude 4.3 or more, with times from seismometers. For each we work out when its sound should arrive and ask whether the published sound level at 10 and 13 Hz goes up then. Then we move the clock by up to 12 hours either way and look where it fits best. "Clear" needs a height of 4.5 and a lead of 1.0 over every other time.

| Station | Year | Earthquakes | Best clock error | Height | Best elsewhere | Answer |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **16** | first | 207 | 0 min | 23.9 | 4.5 | **UTC** |
| **16** | second | 173 | -2 min | 13.3 | 3.3 | **UTC** |
| 13 | first | 214 | -1 min | 14.2 | 3.3 | UTC |
| 13 | second | 176 | -1 min | 11.8 | 4.2 | UTC |
| 17 | first | 207 | -2 min | 18.3 | 3.0 | UTC |
| 17 | second | 172 | -2 min | 12.2 | 2.8 | UTC |

By the plan all three stations are confirmed ([output](score.txt)). Stations 14, 15 and 19, whose clocks were known, come out as UTC too, but the rule was made on them ([output](known.txt)).

**By chance?** With the earthquakes moved to wrong days, a clear peak near 0 came up in 0 of 200 tries for every deployment.

**Changed on the way?** No sign of it. Each half of the earthquakes alone says UTC in all six deployments ([output](halves.txt)). Among the known stations four of twelve halves are not clear, none points to another clock.

**A second, simpler count** ([program](check.py), [output](check.txt)): how often is the level 3 dB above the hour before? At station 16 at 45 and 56% of the arrivals. With the clock moved by any of 48 half hours 4 to 16% and 14 to 32%. At 2.5 to 4 hours behind 9 to 14% and 16 to 25%. The same agent wrote both programs.

## From the sound levels to the file names

Added after the score. The earthquakes test the time stamps of the sound levels, and T-4060 reads its hours from the names of the sound files. Each name comes with a number of air-gun shots, and shots make the level at 50 Hz rise. The two fit best with nothing moved at stations 13, 16 and 17 in both years, at station 16 with 0.33 and 0.32 against at most 0.02 elsewhere. The link is weakest at station 13 in the second year, 0.09 against 0.03 ([program](names.py), [output](names.txt)). Station 14 is not clear here. Its clock was confirmed by T-4060 in another way.

## What it changes

- The condition "if their clocks are right" in T-4060 can go. The case of local time, in which the spread between stations would vanish, is ruled out.
- The answer of T-4060 for all six stations stays as it is.
- The archive says the same: its [notes to the sound levels](https://doi.org/10.25921/hkvj-6k95) state "Times are UTC".

## What it cannot show

- **Errors of a few minutes.** The speed of sound, the path and levels by the minute blur that much.
- **That a whale changes its pace by day.** Nobody is known by name there.
- Nothing about listeners.

**Next:** a planned test of day against evening at station 16 on recordings not used for this question, with a way to tell large males from others.

## Run

Download the twelve files named in [inputs.sha256](inputs.sha256) (0.57 GB) from `jasco/products/sound_level_metrics/jasco-esrf/` in `gs://noaa-passive-bioacoustic` into one folder `LEVELS`. The first and third need numpy, the others the standard library. About a minute each.

```sh
E=experiments/quake-clock
python3 -I $E/clock.py LEVELS score
python3 -I $E/check.py LEVELS
python3 -I $E/halves.py LEVELS
python3 -I $E/names.py LEVELS
```

Expect `-> UTC` in all six lines of the first.

Sound levels: JASCO Applied Sciences for the Environmental Studies Research Fund, via NOAA NCEI ([S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)). Earthquakes: U.S. Geological Survey, ANSS Comprehensive Earthquake Catalog ([S2694E](../../SOURCES.md#s2694e-earthquake-catalogue)), public domain, read on 2 January 2027. Shots: @lemonleks, through the [table](../day-pace-canada/recordings.csv.gz) of @codeproger.
