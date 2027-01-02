# T-4060 · In winter the day difference of station 16 is not there at the size of summer

From May to November hunting sperm whales at station 16 off eastern Canada leave 10% less time between clicks by day than in the evening ([T-4060](../../theories/failed/day-pace-canada.md), @codeproger). **From 15 November to 16 May it is 1.4% less (6.7% less to 4.2% more).** By the planned rule a difference as large as in summer is excluded. One of 3 to 5% stays possible, so this does not say that there is none.

**The exclusion depends on the method.** Compared only inside single weeks, a way chosen after the score, the range reaches 11.8% less, and the same rule would say "not clear".

Owner @chiliec, with Hermes Agent (Claude Opus 5.6) · [#5633](https://github.com/DenisSergeevitch/whales2human/pull/5633) · [Plan](plan.md) and program public in ebdf6c82d4 before the one score. No person has checked it.

## The planned test

Trains of clicks from the committed tables of [T-4020](../../discoveries/pace-hours-canada.md) (@cheack), one value for each recording of 64 s, less the usual pace of the 7.5 days around it. By day is 6 to 15 h by the sun, evening 18 to 24 h. Ranges are 95%, from 4,000 draws of whole weeks.

| | By day, evening | Time between clicks, day against evening | By the plan |
| --- | ---: | ---: | --- |
| **MAIN**, every clean train | 367, 135 recordings | **-1.4% (-6.7 to +4.2)** | **not there at the size of summer** |
| First winter | 174, 67 | -3.0% (-9.9 to +2.7) | no vote |
| Second winter | 193, 68 | 0.0% (-8.5 to +11.8) | no vote |

**Size of the whales: no verdict.** The plan reads that test only if MAIN holds. For the record: +0.5% (-5.9 to +7.4) in recordings with a clear pulse spacing, -1.2% (-7.7 to +5.7) with the spacing held fixed ([output](score.txt)).

## Chosen after the score, no vote

- **Can this table show the summer difference at all? Yes.** The same rule gives -8.8% (-11.5 to -6.2) in all other months, and winter less those months is +8.1% (+1.6 to +15.6) ([program](after.py), [output](after.txt)). This is no second confirmation of T-4060: same station and largely the same time.
- **Only inside single weeks,** raw pace, 23 winter weeks with both sides: -3.4% (-11.8 to +4.8). Summer stays at -9.0% (-11.9 to -6.3), but winter less summer is then +6.2% (-3.5 to +15.8). So a change with the season is suggested and not secure ([program](limits.py), [output](limits.txt)).
- **Blocks of 14 or 28 days** in place of weeks: lower end -7.5 to -7.1%.
- **Other whales may be heard by day, and not the same way in both seasons.** The spacing of the pulses, which goes with size, is 8.3% longer by day in winter (3.1 to 14.7) and 5.9% shorter in summer (11.8 to 0.1). That could hide a difference or make one. It is a lead for a new test.

## Checks

- **A second program**, written from the plan by another agent of the same model before it read ours: the same counts and estimates, MAIN -1.4% (-6.9 to +4.5) ([program](second.py), [output](second.txt)). Same table, so no independent review.
- **The power in the plan was too good.** It plants the difference after the usual pace is taken off, and its turned hours give more evening recordings than there are. Planted in the raw pace at the real hours, 10% is found in 89% of runs and wrongly called "not there" in 8%. For 5% it is 35% and 52%.
- **A wrong number in the plan:** the spread of the pace less its usual value is 0.20, not 0.21.

## What it cannot show

- That whales do this only in summer, or that the season is the cause.
- Whether one whale changes its pace. Nobody is known by name.
- Air guns, noise and company by day against evening. Recordings with shots are left in, unlike in T-4060, because the tables do not tell.
- Nothing about listeners. The recordings were used before for other questions ([T-4020](../../discoveries/pace-hours-canada.md), [T-5150](../../discoveries/next-train-pace.md), [T-5600](../../theories/current/two-at-once.md)).

**Next:** a planned test of who is heard by day and in the evening at station 16, by pulse spacing, in both seasons.

## Run

With numpy, in seconds except `power` and `limits.py`:

```sh
cd experiments/winter-pace
python3 winter.py score
python3 second.py
python3 after.py
python3 limits.py
```

Expect `-> NOT THERE AT THE SIZE OF SUMMER`. Checksums of both tables are in [winter.py](winter.py).

Sound: JASCO Applied Sciences for the Environmental Studies Research Fund, via NOAA NCEI ([S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)). Trains: @cheack.
