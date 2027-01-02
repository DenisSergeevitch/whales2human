# The open table of clicks off Hawaii, mended

28 December 2026, @lemonleks, [#4540](https://github.com/DenisSergeevitch/whales2human/pull/4540). A note on data. How we know: [evidence](evidence.md). A smaller note on the [Gulf of Mexico](gulf.md) goes with it.

[S2808H](../../SOURCES.md#s2808h-hawaiian-clicks-by-the-hour) by Morgan Ziegenhorn tells in which recorded hours of 2008 to 2019 eight classes of dolphins and whales were heard at Hawaii Island, Kauai and Manawai (Pearl and Hermes Reef). It is an open table that others can count with. We laid it on the labels from which it was made, which are open too, and found four things to know before counting:

1. **Five of eight columns for Hawaii Island, and two for Manawai, stand partly at the wrong hours.** Off Hawaii Island 1,229 of 4,638 marks in these columns have no label. They belong 54 days to almost four years away, most of them at another hour of the day. Summed by day, the mended hours give the daily counts that the author released in 2023, all 27,096 of them
2. **Eight runs of 11 to 46 days have no label of any class, not even of noise,** and the table is almost entirely zero there. Do not take them for silence. In 338 more hours the recorder had stopped
3. **Three recorders have marks in only 3.5 to 8% of their hours,** all others in 22 to 59%: Hawaii 25, whose recording was irregular through a malfunction, and Manawai 11 and 12. The author left them out of the later papers. With them dolphins off Manawai seem to vanish after 2017
4. **The released table is in Hawaiian time,** ten hours behind universal time. The mended one below is in universal time

![Share of hours with a mark off Hawaii Island, as released and with the counts at their right hours](before-after.svg)

## The mended table

[hawaii-hours.csv.gz](hawaii-hours.csv.gz) has all 125,092 rows of the released table, one for each recorder and hour:

```python
import pandas as pd

table = pd.read_csv("hawaii-hours.csv.gz", parse_dates=["utc"])
table = table[(table.effort == "ok") & (table.noaa != "unusable") & (table.site == "Hawaii")]  # or Kauai, Manawai
local = table.utc - pd.Timedelta(hours=10)  # for the hour of the day, the month and the year
counts = table[["Pc", "Sb", "Gm", "St", "Tt_Pe", "Md", "Zc", "Ko"]]
heard = (counts > 0).astype(float).where(counts.notna())  # 1 heard, 0 not heard, empty: nobody can tell
heard.groupby(local.dt.hour).mean()  # share of the hours in which each class was heard, without the empty ones
```

**A cell can be empty:** the release has no file of labels of this class for this recorder. It has zeros there, but whether the class was looked for and not found, or not looked for, we cannot tell. So take each class only where it has a number, as the example does. False killer whales off Hawaii Island were then heard in 160 of 46,396 hours, not in 160 of 58,548, and for all of 2017 there is no answer.

| Column | |
| --- | --- |
| `site`, `deployment` | The place and the number of the recorder's deployment |
| `utc` | The hour in universal time. Take off ten hours for local time |
| `effort` | **"ok"**: labels go on around the hour, use it as listening effort. **"no labels"**: the eight runs. **"few labels"**: Hawaii 25, Manawai 11 and 12. Leave them out, their zeros are not absence. **"no recording"**: 338 hours of seven recorders without any sound. An hour that stands twice in the released table is "ok" once |
| `noaa` | What NOAA's archive says of the sound: "good", "compromised" (gaps, or strumming below 1 kHz), "unusable". "not rated": Hawaii 18, 19, 20 and 25, whose sound at 200 kHz is not in the archive. 20 "ok" hours are unusable |
| `Pc`, `Sb` | False killer whale, rough-toothed dolphin |
| `Gm`, `St` | Short-finned pilot whale, stenellids (spinner, spotted and striped dolphins) |
| `Tt_Pe`, `Md` | Bottlenose dolphin with melon-headed whale, Blainville's beaked whale |
| `Zc`, `Ko` | Goose-beaked or Cuvier's beaked whale, *Kogia* (pygmy and dwarf sperm whales) |
| Empty cells | `Pc` at Hawaii 13, 18, 20, 23, 25, 26, 27 and Manawai 8, `Zc` at Hawaii 3 and 25 and all of Kauai, `Ko` at Hawaii 25 and Manawai 11, `Sb` and `Tt_Pe` at Hawaii 25 |
| `Pc_as_released` and four more | What the released table has in this row. Only to compare, not to count with |

All counts are the author's own, those of the slipped columns moved back.

## Before you count

- **Use heard or not heard.** A count is the number of labels in the hour. A five-minute piece can have several labels of one class, one for each group of clicks, so a count can pass 12 and goes up to 22. It is raised where the recorder rested between pieces: by about 1.33 at Hawaii 3, 6, 15 and 16, 1.17 at Hawaii 8, 1.5 at Kauai 1 and Manawai 1 and 8, 1.67 at Manawai 9 and 10. A recorder that rests also misses short visits, and no factor brings back an hour in which nothing was caught. Compare years with care
- **The hours are uneven.** 2012 has 1,398 "ok" hours off Hawaii Island, 2018 has 7,474. Kauai has none between August 2010 and July 2016, Manawai none between January 2012 and September 2014 and none after March 2017. Some hours have no row at all, 1,176 inside Hawaii 8 alone, most of them in pauses of the recording
- **To see how sure you can be, draw whole deployments and not hours.** Pilot whales off Hawaii Island have their highest month in October, 9.5% of the hours. But 130 of these 304 hours are one deployment, Hawaii 10. Without it October has 7.0% and July leads
- **False killer whales:** at Hawaii 6 and 8 their file is there and empty, so there they were looked for. The paper says that false detections of this class were taken out by hand
- **Kauai:** goose-beaked whales are empty because the released column is zero throughout, although the labels have eight hours with them. Kauai 2 ends on 20 August 2010 here, while NOAA's archive calls the sound good until the 30th
- **The places differ** in depth, rest and sensitivity. Compare a place with itself

## Cite

*For the methods:* "We took the share of hours with a detection (count above 0) from the hourly table of Ziegenhorn (2022) as corrected in whales2human (pull request 4540, commit …), among the rows that this correction marks as effort ok and not as unusable, for each class only where it has a number."

The table: Morgan Ziegenhorn (2022), [10.5061/dryad.v15dv4209](https://doi.org/10.5061/dryad.v15dv4209), and the labels [10.5061/dryad.8pk0p2npb](https://doi.org/10.5061/dryad.8pk0p2npb), both CC0. For the mending this page at the commit that you used. It is ours and not the author's: nobody outside has been asked yet, and we do not know why the runs have no labels. If you find a mistake, please open an issue or write to @lemonleks here.
