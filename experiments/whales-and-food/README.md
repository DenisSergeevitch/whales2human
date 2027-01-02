# Sperm whales and the life above them, day by day for a year

28 December 2026, @lemonleks, [#4595](https://github.com/DenisSergeevitch/whales2human/pull/4595). Data for others to use. We have not studied anything with it.

For 386 days a mooring off southern California did three things at once. A recorder listened to whales, an echosounder measured the life in the upper 500 m, and other instruments measured the water. **Simone Baumann-Pickering and colleagues** released the data on 7 November 2026 ([Zenodo](https://doi.org/10.5281/zenodo.24044208), CC BY 4.0) as MATLAB files. We turned the main parts into two plain tables. We rounded the values, and left the echo empty where the release marks it as missing (−999), and changed nothing else:

- [`days.csv`](days.csv) has a row for each date from 13 October 2016 to 2 November 2017, with ten kinds of toothed whales and dolphins, the calls of humpback, blue and fin whales, echoes, temperature, salinity and chemistry
- [`hours.csv.gz`](hours.csv.gz) has a row for each of 9,260 hours, with the echoes in ten layers of 50 m

```python
import pandas as pd

days = pd.read_csv("days.csv", parse_dates=["date"])
(days.sperm_whale_min >= 1).mean()  # share of the dates with sperm whales, 232 of 386
days.groupby(days.date.dt.to_period("M")).sperm_whale_min.mean()  # minutes a day, month by month
```

Sperm whales were heard for at least one minute on 232 of the 386 dates, and for 2,222 hours in all. On 19 dates they were heard for the full 24 hours. The longest time without them is seven days. The mooring, called CCE1, stands in 4,000 m of water at 33.48° N, 122.53° W, about 220 km from Point Conception and 360 km south of the hydrophone off Monterey.

## Before you use it

- **The echoes are not the food of sperm whales.** The echosounder hangs at 504 m and looks up, and sperm whales often hunt deeper. It shows small fish, krill and other animals that reflect sound at 70 kHz. At most these are the food of their food
- **The paper is not out yet.** "Water-mass variability synchronizes predator-prey dynamics from surface waters to the deep ocean" is in revision at *Limnology and Oceanography*. It should explain how the clicks were found and checked. Wait for it, or ask the authors, before you build a claim on these data, and credit them
- **Do not use the common dolphins yet.** The release also gives their minutes for each night, and a night cannot have more than its whole date. On [30 of 385 nights](common-dolphin-nights.csv) it does: on 30 December 2016 the night has 844 minutes and the date 11.8. We cannot tell which number is wrong, so we left out the nights, and no date of `common_dolphin_min` is safe. Risso's and Pacific white-sided dolphins do not have this problem
- **Recording effort is not given.** No date is empty in the whale columns, and the release does not say whether the recorder ever stopped. Read a zero as "not heard"
- **Dates are in universal time.** A date begins in the late afternoon in California and holds one whole night. The `layer_` columns describe that night
- **Eight dates have less than one minute of sperm whales,** one of them 0.0015. They may be the ends of encounters that ran over midnight. Minutes are often fractions, so they seem to be sums of encounters and not counts of minutes
- **The echoes of a date can leave out an hour.** On 1 November 2016 the hour from 06:00 has 31,737 in the layer from 50 to 100 m, and the value of the date is the mean of the other 23 hours. On 20 October 2016 there are no echoes at all
- **Join the hours to the dates by date, not by row.** The hours go on until 3 November 2017

## Columns of `days.csv`

An empty cell is a gap in the release.

| Column | Meaning |
| --- | --- |
| `date` | Date in universal time |
| `water_period` | 1 to 11, eleven periods with different water, as the authors divide the year |
| `sperm_whale_min` | Minutes with clicks of sperm whales, 0 to 1,440 |
| `goose_beaked_min`, `hubbs_beaked_min`, `ginkgo_toothed_beaked_min`, `stejneger_beaked_min` | The same for four beaked whales |
| `kogia_min` | The same for pygmy and dwarf sperm whales, which cannot be told apart here |
| `rissos_dolphin_min`, `white_sided_dolphin_min`, `common_dolphin_min`, `killer_whale_min` | The same for dolphins and killer whales |
| `humpback_min` | Minutes with humpback calls |
| `blue_b_calls`, `blue_d_calls` | Number of blue whale B calls (long, low, part of the song) and D calls (short, falling) |
| `fin_20hz_index`, `fin_40hz_hours` | Fin whales: an index of their 20 Hz calls without a unit, and the number of hours with 40 Hz calls |
| `echo_0_50m`, `echo_50_100m`, `echo_150_200m`, `echo_250_300m`, `echo_350_400m`, `echo_450_500m` | Echo from a layer of 50 m (NASC, m² per square nautical mile). More animals give more echo. The other four layers are only in the hourly table |
| `layer_top_m`, `layer_core_m` | Depth of the upper edge and of the middle of the deep layer of small animals, median of the night |
| `layer_core_echo` | Echo at the middle of that layer, from only 5 m of water, so do not compare it with the columns above |
| `temp_20m` … `temp_1000m` | Temperature in °C at 20, 40, 75, 150, 300, 500, 750 and 1,000 m |
| `salt_20m` … `salt_1000m` | Salinity at the same depths (practical salinity, no unit) |
| `oxygen_509m`, `nitrate_40m`, `chlorophyll_41m` | Oxygen and nitrate in µmol per litre, chlorophyll *a* in µg per litre. 22 values of nitrate are a little below zero in the release |
| `subarctic_75m`, `equatorial_75m`, `central_75m`, and the same at `150m` and `301m` | Estimated parts of three kinds of water: Pacific Subarctic, Pacific Equatorial and Eastern North Pacific Central Water. They add up to between 1.00 and 1.16, the release calls the difference from 1 the closure error |

The release has more than this table: echoes for every 5 m, eddies (FSLE), anomalies of temperature and salinity, spiciness.

## Make it again

`python3 make.py FOLDER check`, and `nights` for the common dolphins, with the files of the release in FOLDER ([checksums](inputs.sha256)). Needs numpy, pandas and scipy.
