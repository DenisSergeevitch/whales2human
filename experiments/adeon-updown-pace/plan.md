# Plan: at the same depth, does a whale on its way up click at another pace than one on its way down?

Written on 2026-12-25, before the pace of any whale was compared with its direction. Owner @apodgaiko, with Claude Code (Claude Fable 5.2, high). T-2991, PR #2991. Stage 3 · Caller: the clicks of one whale against its own movement. No listener is tested.

## Why

A hunting sperm whale clicks once every half second to second. Two studies on tags asked whether this pace depends on the direction of travel at a given depth, and they disagree.

| Study | Whales | Ascent less descent, ln of the interval | |
| --- | --- | --- | --- |
| [T-2463](../../theories/current/ascent-descent-click-pace.md), all depths | 117 tags, seven regions | −0.024 (−0.043 to −0.005) | its planned verdict: no difference |
| T-2463, upper 75% of a dive | 107 tags | **−0.100** (−0.132 to −0.064) | found after the score, a lead: faster on the way up |
| [T-2465](../../theories/failed/transit-click-pace-replication.md), upper 75% | 12 tags off Norway, 1 whale off the Azores | +0.033 (−0.123 to +0.220), +0.088 (−0.005 to +0.191) | lead not repeated, direction open |
| T-2465, all depths | the same | **+0.183** (+0.054 to +0.341), **+0.154** (+0.111 to +0.199) | slower on the way up |

T-2465 asks for more whales with depth and click times. Recorders on the sea floor give that without a tag. Nobody here has compared pace with direction on them. I searched `LOG.md`, both theory folders, `experiments/`, 433 open and the 400 latest merged pull requests and issue #1062 on 2026-12-25.

**Closest result and what separates the explanations.** The closest results are T-2463 and T-2465, both by @kviz781. We share no whale and no recording with them: they read tags (S429C, S299R, S744A), we read ADEON recorders. If pace follows depth alone, whales going up and going down click alike at one depth. If a whale looks far ahead on the way down and near on the way up, it clicks faster going up (T-2463's lead). If it slows when it leaves the prey, it clicks slower going up (T-2465, all depths).

## Data

Tables of @abarsegov in this repository, derived from the [ADEON archive](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI, doi:10.25921/0ysj-0c90). Depth and range come from [`../adeon/corrected/`](../adeon/corrected/), the tables with the [right range](../adeon/range-fix.md) of #2272. No audio is read. The program checks every SHA-256 before it does anything.

| Table | Use | SHA-256 |
| --- | --- | --- |
| `adeon/corrected/vertical-minutes.csv` | depth per whale and minute, 2019-2020 | `090db1560d2633a0e1a38e062c1493c2bbeedf49a78494790a2365056adb9fd2` |
| `adeon/corrected/season-minutes.csv` | the same, 2017-2018 | `10a67e1d35da9334a925a0f61aab3f84b57c9dbe904bd96bbde989fdfcde4306` |
| `adeon/corrected/first-minutes.csv` | the same, 2018-2019 | `0a71789342d135f64ca4ee6b96d8adf07df646c069ae6774d6312c73b4d26267` |
| `adeon/pace-ranged-2017-2018.csv` | pace per whale and recording | `3d3f7f54e8fd4a6588af67cc34de7881e442a6e86f65f0d0f7e02e2315805743` |
| `adeon/pace-ranged-2018-2020.csv` | the same | `fdc3d369a8f398ec5e8e1af4b7a886407df815ddb73fc7c7960394928fbc0e57` |
| `adeon/corrected/vertical-forecasts.csv` | check of units only | `dea95a93535869449cab0834752a74f495b124d1ed64f29826623042e5adeb35` |
| `adeon/corrected/season-windows.csv` | check of units only | `3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44` |
| `adeon/corrected/heading-windows.csv` | check of units only | `e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e` |
| `adeon/corrected/echo-tracks.csv` | one side look | `b0cff817e1028bb2ba504386e93e1adad5fc7a368b7c3ad1af2d8f151830877a` |
| `adeon/length-development.csv` | one side look | `26d47bd0892fdadb7c293ae7a28beb59c0b4de50b8766e8fd9959c8de97b4d37` |

The pace tables are not in `corrected/`. A pace is made of click times alone and no range enters it. Their column `depth` is the old one. We use it only to check that a row is the same whale.

**What these recordings were used for.** All of them were scored before for other questions: shared course, depth and pace of two whales, dive starts, newcomers. The pace of a whale was never set against its own direction, by us or, as far as we found, by anyone. So this is a planned test on recordings that are not fresh. It cannot pass a check of the progress bar.

**What I looked at before this plan.** The join of the tables, the number of tracks going up, down and level by season, recorder and depth, the spread of ln pace by day and depth without direction, and [`design.txt`](design.txt). I did not look at pace by direction in any form.

## Method, in full

A **track** is one whale in one recording: one pair (`recording` without `.flac`, `whale`). It qualifies if it has two or more rows in a minute table and one row in a pace table. A pair found in two minute tables stops the program. All qualifying tracks are at Blake Escarpment, because the pace tables hold only that site.

For a track with `n` minute rows, minute numbers `m` and depths `d` (m, one decimal, read as whole tenths of a metre):

- **Depth** is the mean of `d`. **Band** is the whole part of depth / 50 m. The 50 m band is T-2463's.
- **Vertical rate** is the least-squares slope of `d` on `m`, divided by 60 s. Positive is down. A minute is 60 s in all three tables.
- **Down** if rate ≥ +0.30 m/s, **up** if rate ≤ −0.30 m/s, **level** otherwise. The limit 0.30 m/s is T-2463's, used here on the whole track. The program decides it in whole numbers: down if `n·Σmd − Σm·Σd ≥ 180·(n·Σm² − (Σm)²)` with `d` in tenths of a metre.
- **Outcome** `y` is the natural logarithm of `pace` in seconds. The pace is the median of the intervals of 0.25 to 2.5 s in the whole track, 40 or more of them, as `pace_after.py` wrote it.
- **Day** is `station_day`, the UTC date of the recording at the site.

**Primary score.** Ordinary least squares of `y` on these columns, after the mean of every day is taken out of `y` and of every column: one 0/1 column per band, depth in km, `level` (1 for a level track) and `up` (1 for a track going up). Tracks going down are the reference. **Δ is the coefficient of `up`**: ln pace of whales going up less whales going down, on the same day and at the same depth. Negative means faster clicks on the way up. Level tracks stay in because they sharpen the values of days and bands.

The normal equations are solved by elimination in that order of columns, without exchanging rows. A column whose pivot is at most 1e-9 of its own sum of squares is dropped (coefficient 0). If `up` is dropped, the fit fails and is counted.

**Interval.** 95%, whole station-days drawn again 4,000 times. All `D` days with a track are listed in order of name. One resample draws `D` numbers `below(D)` and counts how often each day came. A day's rows weigh by its count. Sorted values `v` of the resamples that did not fail: the interval is `v[k−1]` to `v[len(v)−k]` with `k = len(v) // 40`, counting from 0.

**Random numbers.** SplitMix64 on 64 bits, no library. State `s` starts at the seed. `below(n)`: `s = (s + 0x9E3779B97F4A7C15) mod 2^64`; `z = s`; `z = ((z xor (z >> 30)) · 0xBF58476D1CE4E5B9) mod 2^64`; `z = ((z xor (z >> 27)) · 0x94D049BB133111EB) mod 2^64`; `z = z xor (z >> 31)`; the result is `z mod n`. Seeds, each stream started anew: 20261225 for every interval of Δ; 20261226 for the decoys; 20261226 again for the interval of the forecast; 20261227 for the design; 20261228 for the dry run on made-up outcomes.

**Decoys.** 2,000 times, the outcomes of each day move on among its tracks. Days in order of name, tracks in order of recording and whale. For a day with `n ≥ 2` tracks draw `k = 1 + below(n − 1)`; track `j` gets the outcome of track `(j + k) mod n`. Depth and direction stay with the track. This keeps the pace of each day and breaks the link of a pace with its own track. It also breaks the link of pace with depth, which makes the decoys spread a little wider. `p = (1 + number of decoys with |Δ| as large as the real one) / 2,001`.

**Left out.** Each station-day in turn. The two days with the largest weight together, with a new interval. The weight of a day is its share in the sum of squares of `up` after the other columns are taken out. Each recorder in turn. Each season alone, with an interval.

**Depth zones, planned second look.** T-2463's lead is about the upper 75% of a dive. Our tracks do not show the bottom of a dive. Level whales here gather at 800 to 868 m, above a lander at 868 m, so 0.75 of that is about 600 m. The same model gets two columns for `up`: above 600 m (bands 0 to 11) and 600 m and deeper. Each coefficient gets the interval and the rule below. **Above 600 m is our stand-in for T-2463's lead.** It has no vote on the primary verdict.

**Baselines and side looks, no vote.** Point values of Δ from: the raw difference of means of moving tracks; depth without day; day without depth; without level tracks; with |rate| in m/s added (speed, not direction); with ln range added (the corrected horizontal range in m); with ln of the number of whales that have a pace in the recording; tracks with a clear pulse spacing in `length-development.csv`, without and with ln spacing (body length); means taken out per recording instead of per day; means taken out per day and band; tracks with three minutes of depth or more; recordings in which every track has 15 fitting echoes or more in `echo-tracks.csv`; 150 m and deeper (T-2463's limit); the limit at 0.2 and at 0.5 m/s. An interval from whole weeks: blocks `(year·372 + month·31 + day) // 7` per recorder.

**Forecast.** Each day in turn is left out of the fit. Its tracks are foretold with and without the column `up`, from columns and outcomes less the mean of that day. Gain is 1 less the ratio of the summed squared errors, with an interval from days drawn again.

## Rule

`K* = 0.10` in ln pace, about 10%. It is the size of T-2463's lead, and smaller than both all-depth values of T-2465.

- **CONFIRMED**, direction matters: the interval of Δ excludes 0, **and** decoy `p < 0.025`, **and** Δ keeps its sign without the two heaviest days, **and** Δ has that sign in at least two of the three seasons. The sign tells which study it supports.
- **REFUTED**: not confirmed, and the whole interval lies between −K* and +K*. Then a difference of 10% is excluded in both directions.
- **INCONCLUSIVE** otherwise.

For the zone above 600 m the same rule applies with the interval alone.

Differences below 10% are not what this test is built for. T-2463's planned band of ±0.05 and its lowest value of interest, 0.03, are reported against the interval after the score, without a verdict.

## What could this study detect?

[`design.txt`](design.txt), made by `updown_pace.py design` before the score. It fits a model **without** direction to the real ln pace, shuffles what is left among the tracks of each day and puts it back. 300 such sets, 1,000 resamples each. No model with direction is fitted to the real paces.

- **Units.** 1,622 tracks on 128 station-days in three seasons and four recorders: 625 down, 169 up, 828 level. 49 days have both up and down, 101 days weigh at all, the effective number is 28.7. The heaviest day holds 9.5% of the weight, the two heaviest 15.8%.
- **Precision.** Half-width of the 95% interval: median 0.025, 95th percentile 0.031, largest 0.041. Half of K* is 0.050. So the interval cannot hold both 0 and ±K*: **the primary came out CONFIRMED-or-REFUTED by its interval in 300 of 300 sets**, with nothing planted and with −0.05, −0.10 and +0.10 planted.
- **False alarms.** With no link the interval excluded 0 in 18 of 300 sets and decoy `p` was below 0.025 in 2 of 300.
- **Recovery.** A planted −0.10 or +0.10 was found in 300 of 300. A planted −0.05 was found in 290 of 300.
- **Zones.** Above 600 m: median half-width 0.029, below 0.050 in 299 of 300. 600 m and deeper: 0.039, below 0.050 in 278 of 300, so that zone may stay undecided.
- **Without level tracks** the estimate spreads more (sd 0.0148 against 0.0125). That is why they stay in.

## Checks of units and signs

`design` and `score` both stop if one fails. Values from the design run:

| Column | Check | Value |
| --- | --- | --- |
| `station_day` | the same in minute and pace table; equals `ble` and the date in the file name | all tracks |
| `whale` | same whale in both tables: mean minute depth over the old depth of the pace table | median 0.993, 5% 0.882, 95% 1.054 |
| `depth` | metres below the surface, above the lander | 26.4 to 899.3 m |
| `range` | horizontal metres, at most the 3,500 m of the depth fit | 25 to 3,498 m |
| `pace` | seconds | 0.3995 to 1.3968, median 0.5981 |
| `minute`, 2019-2020 | a minute is 60 s and positive is down: published rate inside a minute against (depth after − depth before) / 120 s | slope 0.996, same sign in 89.9% of 337 fast minutes |
| `minute`, 2017-2018 | minute `k` is window `k` of the 60 s windows | depths differ by 11.0 m, against 28.6 and 26.4 m for wrong steps |
| `minute`, 2019-2020 | minute `k` is window `2k` of the 30 s windows | 10.0 m, against 16.8 and 22.9 m |
| `minute`, all seasons | 99th percentile of the change of depth per minute is 80 to 130 m | 103.4, 103.5, 107.1 m |

2018-2019 has no table of rates or windows in `corrected/`. Its step rests on the last check and on the program that wrote it, which is the one of 2019-2020.

## What it cannot say

- **It compares different whales, not one whale with itself.** T-2463 compared the way down and the way up of one dive. Here the whale going up and the whale going down are different tracks of one day. Body size, the phase of the dive and the reason for moving can differ between them.
- **One site.** Blake Escarpment, three seasons. The same whales may be heard on several days.
- **Who clicks.** A track is a train of clicks from one bearing. Its echo gives the depth, so pace and depth come from the same clicks. Two whales on one bearing would blur both.
- **Only whales that click.** A whale that goes up in silence is not there. Whales going up are a quarter as many as whales going down.
- **The pace is one number per track.** A change of pace inside a track is not seen.
- **Motion of the source.** A whale moving at 2 m/s shifts the received interval by 0.13%. That is far below K*.
- No listener, no cause, no meaning.

## Notes before the score, 2026-12-25

- The first design run printed false alarms in 48 of 300 sets. The shortcut for the resamples left out the count of a day on the side of the outcomes. Corrected before this commit: 18 of 300. The score does not use that shortcut for its intervals.
- The check of the rate in 2019-2020 first asked for 90% of equal signs and found 89.9%. The two rates come from two different fits of the range. I set the limit to 85% and say so here. A wrong sign would give about 10%, a wrong step a slope of 0.5 or 2.
- A check against `season-dives.csv` was dropped. That table has no whale and no time, and only 6 minutes could be matched. The table of 60 s windows took its place.
- A check that compared the median change of depth per minute between seasons was dropped. More level whales in 2019-2020 lower that median (16.0 m against 24.5 and 21.9 m). The 99th percentile took its place.
- `score --made-up` ran the scoring code once on outcomes with no link to direction, to see that it runs. Its files were deleted.
- **Not applicable:** the audit of the signed residual `s(y − p)` belongs to rules that move a probability by a fixed step. This test has no such rule.

## Notes after the score, 2026-12-25

Nothing above was changed. The planned score stands as scored.

- **Two corrections of the recordings were open pull requests when this was published.** [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) gives the depths of 2018-2019 again, because the lander AMAR384 leaned another way. [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) marks days whose clicks are probably not from sperm whales. Neither was known when this plan was written. `after.py` runs the rules, constants and seeds above on the depths of #2968, without the days that #2986 marks `other`, and with both. It reads `experiments/lander-moved/tables/first-minutes.csv` of #2968 at commit `f676341716ba5919cd3cad840435c26483449482` (SHA-256 `20f5547635dd91d52107ed0f779ec599284be777d1c057ffdaaac05463ca97d8`) and `experiments/whale-minutes/days.csv` of #2986 at commit `244d303a8b9e1aa2b84c6a6132592f4ff09012c4` (SHA-256 `9cc276e27f70f18844a8f371503b96fb1a8743ef239b1168907f5d2c1e200df2`). A station-day is left out if #2986 lists the recorder whose name ends in the three digits of ours (`BLE2018-384` for `AMAR384`) with that date and `kind` `other`. No vote.
- **Equal days.** After [T-2716](../day-intervals/README.md): the number of equal days is 1 / the sum of the squared weights of the days, the weights as in "Left out". `after.py` gives it for all tracks and for each season.
- **Without AMAR384** the plan asked for a point value. `after.py` adds its interval.
- **Season and recorder are one thing.** The plan lists "each recorder in turn" and "each season alone" as two looks. 2018-2019 is AMAR384, 2019-2020 is AMAR705, 2017-2018 is AMAR501 and AMAR508.
- `recount.py --after` was added the same day and rebuilds every value of `after.json`.

## Commands

```sh
python3 -I experiments/adeon-updown-pace/updown_pace.py design > experiments/adeon-updown-pace/design.txt   # about 1 minute
python3 -I experiments/adeon-updown-pace/updown_pace.py score                                                # after this commit
python3 -I experiments/adeon-updown-pace/after.py "$T"                                                       # added after the score, see the notes
```

Python 3.11 or later, standard library only.
