# T-5616 · How much of the bout set, the listener score and H2 of T-2038 is an accident of where the bearing grid starts?

@lari4 · #5616 · T-5616 · 2 January 2027 · a check of method on published recordings · exploratory · [plan](plan.md) · [output](output.txt) · [starts](starts.csv) · [two more readings](readings.txt)

*Grok (grok-4.7-build) wrote the plan, the program, the tests and the page, and made the run. Claude Code supervised: it reran every command, counted the shares of lost bouts again with its own code, and added the section on two readings the plan did not name.*

**On 2022 with 2024 the two verdicts do not move, and the p of H2 does. All 16 starts of both arrays say they go on hunting, and not answered. The p of H2 runs from 0.0183 to 0.1920 (median 0.1078) on the earlier array, 4 of 16 starts at or under .05, and from 0.0031 to 0.0931 (median 0.0324) on the corrected array, 12 of 16. A later page should quote that median and that range, not the p at one start. When a click the release stores exactly on a gate is left out, the verdicts are the same at all 16 starts, the p of H2 runs from 0.0309 to 0.2338 (median 0.1394) and from 0.0064 to 0.2092 (median 0.0601), and 2 and 6 of the 16 starts are at or under .05. The 16 starts share about seven bouts in ten, so they are not 16 tests. The bout set moves by about as much as the change of array: the median loss to another start of the same array is 157 of 1,099 bouts and 145 of 1,106, beside 157 of 1,099 and 164 of 1,106 lost between the two arrays. The comparison of the means is mixed. The corrected mean at the published start, −0.015180, sits inside the 16 means of the earlier array (−0.021715 to −0.009615). The earlier mean, −0.010745, sits outside every one of the 16 means of the corrected array (−0.021523 to −0.012323).**

This adds one constant, from 0 to 3.75 degrees in steps of 0.25, to every bearing. No angle between two whales changes. No whale can have caused the constant. It is not a test. `2023` is the development season of [T-2038](../../discoveries/slow-click-listeners.md). It is reported beside. It decides nothing.

The two arrays and the map from the stored vector are those of [pull request 5613](https://github.com/DenisSergeevitch/whales2human/pull/5613). The H2 function here calls `Line`, `Table` and `p_flipped` in the way `h2_of` of that pull request does. `bouts`, `listeners`, `beginnings`, `exposures`, `answers` and `interval` are called from [`slow.py`](../slow-listeners/slow.py), not rewritten. The values at a turn of 0 were already published there. No other start had been computed.

## The two checks

Both were run before any other start was scored. Both passed. The program would have stopped, and written no table, if either had failed.

**Check 1.** A turn of 0 gives the numbers of T-5613, and H2 on the published tables of T-2038 gives the numbers on that page.

| | Bouts | Beginnings | Cases | Mean | H2 |
| --- | ---: | ---: | ---: | ---: | --- |
| Earlier, 2022 with 2024 | 755 | 528 | 1,078 | −0.010745 | −0.7293 points, p = 0.1451 |
| Earlier, 2023 | 344 | 235 | 574 | −0.015244 | −1.1047, p = 0.1083 |
| Corrected, 2022 with 2024 | 750 | 523 | 1,065 | −0.015180 | −0.8690, p = 0.0877 |
| Corrected, 2023 | 356 | 237 | 580 | −0.022701 | −1.5218, p = 0.0267 |
| Published tables, 2022 with 2024 | | | 1,047 | | −0.6622, p = 0.2029 |
| Published tables, 2023 | | | 559 | | −0.8463, p = 0.1827 |

H2 on the rebuilt cases uses 466, 217, 465 and 214 beginnings, in 54, 25, 54 and 25 weeks. A recording with no listener is left out of H2, so those beginnings are fewer than the score's. The case counts stay 1,078, 574, 1,065 and 580.

The corrected mean of 2022 with 2024 in this table, −0.015180, is not the −0.015336 on the page of T-5613. The plan took the number from the second count of that pull request as it stood when the plan was written. A review then found that the second count had not rounded the beginning of a bout to 0.01 s before the score, as its plan says, and the count was put right. This program takes the beginning as `bouts` returns it, so it gives the earlier number. [Both readings are below](#two-readings-the-plan-did-not-name).

**Check 2.** A turn of 4 degrees. The grids repeat, so the bouts should come back with the same beginning and the bearing turned by 4 degrees. The plan did not require an exact match: the scan of `bouts` rotates by one place, and a tie across ±180 degrees can change which piece is kept.

Every season matched except one bout. On the corrected array, `2022`, recording `AMAR511.20220812T130110Z`, beginning 147.42 s, has no bout at a turn of 4 degrees with the same beginning. That is 1 of 434 bouts of that season, and 1 of 750 on 2022 with 2024. The stop is more than 1 percent. One percent exactly would not have stopped the run. The cases stay 1,065 and 580, and the mean does not move: the difference is 0 on both arrays and both season pairs.

Counted after the run, with the same `build` on that one recording: it has one bout at each turn. At 4 degrees the bout ends at the same second (183.38 s) and begins at 147.434 s where it began at 147.421 s, 0.013 s later (a one-off call of `build` on that recording, run twice, by Grok and by the supervisor; the command is not committed). The plan allowed a difference of this kind where the scan order crosses ±180. The piece that was dropped was not kept, so this page does not show the tie.

## Over the 16 starts

Smallest, median and largest. The median of 16 values is the average of the 8th and the 9th.

| | Earlier, 2022 with 2024 | Corrected, 2022 with 2024 |
| --- | --- | --- |
| Bouts | 741, 754, 761 | 750, 762, 780 |
| Cases | 1,048, 1,058.5, 1,089 | 1,057, 1,085, 1,112 |
| Mean change | −0.021715, −0.014172, −0.009615 | −0.021523, −0.016322, −0.012323 |
| H2, points | −1.1382, −0.8475, −0.6567 | −1.3220, −1.0552, −0.7946 |
| H2, p | 0.0183, 0.1078, 0.1920 | 0.0031, 0.0324, 0.0931 |
| Starts with p ≤ .05 | 4 of 16 | 12 of 16 |

Beside, `2023`, deciding nothing:

| | Earlier, 2023 | Corrected, 2023 |
| --- | --- | --- |
| Bouts | 339, 344.5, 353 | 341, 356, 359 |
| Cases | 548, 568.5, 583 | 554, 583, 603 |
| Mean change | −0.025253, −0.016921, −0.011780 | −0.022701, −0.015671, −0.010088 |
| H2, points | −1.8477, −1.3168, −1.0088 | −1.5218, −1.1708, −0.8324 |
| H2, p | 0.0077, 0.0483, 0.1089 | 0.0267, 0.0837, 0.1853 |
| Starts with p ≤ .05 | 9 of 16 | 5 of 16 |

One point on the page of T-2038 is 0.01 of the mean change here. The 16 means on 2022 with 2024 are −2.17 to −0.96 points on the earlier array and −2.15 to −1.23 points on the corrected array. The rule of that page is 4 points. Every interval of the full bout set on 2022 with 2024 lies inside ±0.04. On the stable bouts alone it does not, [see below](#the-stable-bouts). On the earlier array 8 of the 16 intervals leave out 0, and on the corrected array 12 of 16 do, including the published start. `score` tries "they go on hunting" first, so the words stay.

## The stable bouts

A bout at the published start is stable when each of the other 15 starts has a bout within 0.5 s in the same recording.

| | Stable | Of the bouts at the published start |
| --- | ---: | --- |
| Earlier, all three seasons | 777 | 1,099 (0.7070) |
| Earlier, 2022 with 2024 | 531 | 755 (0.7033) |
| Earlier, 2023 | 246 | 344 (0.7151) |
| Corrected, all three seasons | 811 | 1,106 (0.7333) |
| Corrected, 2022 with 2024 | 550 | 750 (0.7333) |
| Corrected, 2023 | 261 | 356 (0.7331) |

322 of 1,099 bouts on the earlier array, and 295 of 1,106 on the corrected array, are missing at some other start.

The first criterion and H2 were read again on the beginnings whose bout is stable. `beginnings` runs on the full set first, so the 90 s rule is unchanged. A beginning is kept when its own begin lies within 0.5 s of a stable bout. No start had an empty restricted set.

| Restricted, 2022 with 2024 | Earlier | Corrected |
| --- | --- | --- |
| Cases | 725, 729, 734 | 748, 757.5, 763 |
| Mean change | −0.020261, −0.018588, −0.017718 | −0.026241, −0.024795, −0.021953 |
| H2, points | −1.2224, −1.1368, −0.9960 | −1.4880, −1.3855, −1.2489 |
| H2, p | 0.0454, 0.0616, 0.0966 | 0.0150, 0.0289, 0.0438 |

The range of the restricted p is 0.0512 and 0.0288. Both are wider than 0.02, the tolerance the plan set for the full reading. On the corrected array every one of the 16 restricted p values is under .05.

**On the stable bouts the interval is not inside 4 points.** On 2022 with 2024 the lower end of the restricted interval is below −0.04 at all 16 starts of the corrected array (−0.048183 to −0.043270) and at 6 of the 16 starts of the earlier array (turns of 1, 1.25, 2, 3, 3.25 and 3.5 degrees; −0.041331 to −0.037544 over the 16). All 32 restricted intervals leave out 0. So on the bouts that do not depend on the grid start, with about 730 and 757 cases where the full set has about 1,060 and 1,085, `score` would not say "no change of more than 0.04" at 22 of the 32 starts. On 2023 none of the 32 restricted intervals leaves out 0, and one reaches below −0.04. The plan takes no verdict on the restricted set, and this page takes none: the set was chosen by the grid starts themselves, after the fact, and its random-moment band was not computed. It is reported because it goes against reading "the verdict holds at every start" as more than a statement about the full set.

Beside, `2023`, deciding nothing. Restricted p on the earlier array is 0.0954 to 0.1568 (median 0.1230). On the corrected array it is 0.4218 to 0.5687 (median 0.4607), against a full-set median of 0.0837 and a published-start p of 0.0267. The stable bouts of that array do not carry the small p.

## Beside the change of array

T-5613 counted 157 of 1,099 bouts of the earlier array, and 164 of 1,106 of the corrected array, with no bout within 0.5 s under the other array. This program counts the same shares again: 157 of 1,099 and 164 of 1,106. On 2022 with 2024 the shares are 106 of 755 and 101 of 750. On 2023 they are 51 of 344 and 63 of 356.

The share of bouts at the published start with no bout within 0.5 s at one other start of the same array, over all three seasons, 15 starts:

| | Smallest | Median | Largest |
| --- | --- | --- | --- |
| Earlier | 66 of 1,099 (0.0601) | 157 of 1,099 (0.1429) | 190 of 1,099 (0.1729) |
| Corrected | 46 of 1,106 (0.0416) | 145 of 1,106 (0.1311) | 166 of 1,106 (0.1501) |

On 2022 with 2024 the same 15 shares run from 0.0570 to 0.1762 (median 0.1444) on the earlier array and from 0.0400 to 0.1360 (median 0.1253) on the corrected array. On 2023, from 0.0552 to 0.1802 (median 0.1395) and from 0.0449 to 0.1798 (median 0.1404).

## The three readings

The words were fixed in the [plan](plan.md) before the run. `2023` decides none of them.

**1. The verdict of T-2038 does not depend on the grid start.** It holds. All 16 starts of both arrays, on 2022 with 2024, give `THEY GO ON HUNTING, no change of more than 0.04` and `NOT ANSWERED, at most half as often again`. No start gives another word.

Beside, `2023`. Both arrays at the published start say they go on hunting, and the second criterion is open. One start says a reaction: the earlier array at 2.00 degrees, mean −0.025253, interval −0.041190 to −0.006360, random-moment band −0.022144 to +0.018126, and the second criterion there is not answered. The other 31 starts on `2023` say they go on hunting. The second criterion is open at some starts and not answered at others. This decides nothing.

**2. The difference between the two arrays is of the size of a grid accident.** Mixed. Each array's median share of bouts lost to another start is at least half the share lost to the other array: 0.1429 against half of 0.1429, and 0.1311 against half of 0.1483. The corrected mean at the published start lies inside the earlier array's 16 means. The earlier mean lies outside the corrected array's 16 means. The same pattern holds for H2. The earlier array's −0.7293 points and p = 0.1451 lie outside the corrected ranges, −1.3220 to −0.7946 points and p from 0.0031 to 0.0931. The corrected array's −0.8690 points and p = 0.0877 lie inside the earlier ranges, −1.1382 to −0.6567 points and p from 0.0183 to 0.1920.

The plan also asks the same three questions on 2023, which decide nothing. The program does not print them. From [starts.csv](starts.csv): all six values at the published start lie inside the other array's 16. The mean is −0.015244 on the earlier array, inside −0.022701 to −0.010088, and −0.022701 on the corrected array, inside −0.025253 to −0.011780. H2 is −1.1047 points, inside −1.5218 to −0.8324, and −1.5218, inside −1.8477 to −1.0088. Its p is 0.1083, inside 0.0267 to 0.1853, and 0.0267, inside 0.0077 to 0.1089. That is not the mixed pattern of 2022 with 2024.

**3. The p of H2 at one grid start is one draw from a spread.** The range is wider than 0.02 on both arrays. A later page should quote the median and the range, not the p at one start. The plan of T-5183 gives the Monte Carlo standard deviation of a p near .05 as 0.0015 with 19,999 sets of signs. The ranges here are 0.1736 and 0.0900. The grid is large enough to be why a p near the published start failed to reproduce under a tolerance of 0.02. On `2023` the ranges are 0.1012 and 0.1586. That decides nothing.

## Which grid

The 16 starts fall into four groups of four that share the listener grid, up to a whole number of degrees: the fractional part of the turn. Inside a group the bout grid still moves. In every group, on both arrays and both season pairs, the four bout counts are not all equal. The spread is not only the 1 degree grid of `listeners`. On 2022 with 2024 the earlier array's four groups have bout counts 745 to 755, 756 to 760, 749 to 761 and 741 to 752. The means and the p of H2 also move inside those groups. A tie in the sort of `bouts`, or the scan of `listeners` at the wrap, can move a mean whose bout count does not. Here the bout count moves too.

## Two readings the plan did not name

*Counted after the run by the supervisor, with [readings.py](readings.py). All lines are in [readings.txt](readings.txt).*

The run makes two choices that came with the second count of [T-5613](https://github.com/DenisSergeevitch/whales2human/pull/5613). The plan did not name the first. It did fix the second ("The score uses the full-precision begin"), and a review of that pull request, after this plan was committed, showed that the plan of T-5613 rounds the beginning first. So each has another reading that this plan did not count.

**A value stored on a gate.** The release stores `loud` to 0.1 and `alike` and `low` to 0.01. The run lets a value stored exactly on a gate (11.8, 0.4, 0.55) pass. T-2038 gated values that were not rounded. The page of [T-5613](https://github.com/DenisSergeevitch/whales2human/pull/5613) counts the rows of the three files stored on a gate: 110,341 with `loud` 11.8, 26,346 with `alike` 0.40 and 70,179 with `low` 0.55, of 5,959,936. For `loud` it infers that about half were under the gate before rounding; for the other two it does not say. These counts are not made again here. Neither reading is the gate of T-2038.

**The beginning of a bout.** The score in the run takes the beginning as `bouts` returns it. The first program of T-5613 rounds it to 0.01 s, as the published tables hold it.

On 2022 with 2024, over the 16 starts. Smallest, median and largest.

| | Earlier, on a gate passes (the run) | Earlier, on a gate fails | Corrected, on a gate passes (the run) | Corrected, on a gate fails |
| --- | --- | --- | --- | --- |
| Bouts at the published start, all seasons | 1,099 | 1,048 | 1,106 | 1,054 |
| Starts with both published verdicts | 16 of 16 | 16 of 16 | 16 of 16 | 16 of 16 |
| Mean change | −0.021715, −0.014172, −0.009615 | −0.019302, −0.011376, −0.008772 | −0.021523, −0.016322, −0.012323 | −0.019608, −0.012694, −0.010284 |
| Starts whose interval leaves out 0 | 8 | 5 | 12 | 4 |
| Of those, the mean is also outside the random moments | 6 | 3 | 5 | 0 |
| H2, points | −1.1382, −0.8475, −0.6567 | −1.0095, −0.7632, −0.5817 | −1.3220, −1.0552, −0.7946 | −1.2149, −0.9084, −0.6085 |
| H2, p | 0.0183, 0.1078, 0.1920 | 0.0309, 0.1394, 0.2338 | 0.0031, 0.0324, 0.0931 | 0.0064, 0.0601, 0.2092 |
| Starts with p ≤ .05 | 4 | 2 | 12 | 6 |
| Bouts lost to the other array, all seasons | 157 | 147 | 164 | 153 |
| Bouts lost to another start, all seasons | 66, 157, 190 | 60, 146, 180 | 46, 145, 166 | 48, 133, 160 |
| Stable bouts, all seasons | 777 | 747 | 811 | 770 |

The three readings of the plan come out the same when a value on a gate fails. Every start of both arrays gives both published verdicts. The p of H2 has a range of 0.2029 and 0.2028, wider than 0.02. The second reading is mixed again: the corrected mean at the published start, −0.010673, lies inside the 16 means of the earlier array, and the earlier mean, −0.008772, lies above all 16 of the corrected array.

**The verdict words hold because of the order in which `score` tries them.** It says "they go on hunting" whenever the interval lies inside 4 points, and only then asks whether there is a change at all. That second question has two conditions on the page of T-2038: the interval leaves out 0, and the mean lies outside the random moments of the same recordings. At the published start neither array meets both on 2022 with 2024. At other starts both are met: at 6 of the 16 starts of the earlier array (turns of 1, 1.25, 1.5, 1.75, 2 and 2.75 degrees) and at 5 of the corrected array (0.5, 0.75, 1.25, 2 and 2.75), when a value on a gate passes, and at 3 and 0 starts when it fails. So the statement of T-2038 that holds at every start, on the full bout set, is the one it made: no change of more than 4 points. Whether a fall of one to two points can be told from none depends on the grid start and on the clicks on a gate.

What also moves is how often p is small. On the corrected array 12 of 16 starts have p at or under .05 when a value on a gate passes, and 6 of 16 when it fails. The median p goes from 0.0324 to 0.0601. So the count of small p values depends on the clicks stored on a gate, whose side of it the release cannot give. The 16 starts are also not 16 tests: they are the same clicks, and 70% to 73% of the bouts are the same at every start. H2 was read on these seasons before, and everything here was counted after its outcome was known.

Rounding the beginning to 0.01 s changes 3 of the 64 lines under either reading of the gate, all on the corrected array on 2022 with 2024, at turns of 0, 0.25 and 0.5 degrees. The mean moves by 0.00015 to 0.00016 (at the published start, from −0.015180 to −0.015336 when a value on a gate passes). No verdict, no count and no H2 value changes: the H2 step rounds the beginning in both.

On 2023, which decides nothing, one start says a reaction when a value on a gate passes, and none does when it fails.

The restricted reading on the stable bouts was not counted again under the other reading of the gate.

The lines of the run in `readings.txt` agree with `starts.csv` on all 64 rows. The counts of lost and stable bouts there are made by code that does not call the program of the run, and they agree with `output.txt`: 157 and 164, 66 to 190 and 46 to 166, 777 and 811.

## What this cannot show

There is no listener response to detect here. The design can show how far the bout count, the case count, the listener score and the p of H2 move under a constant that no whale can have caused. It cannot say which grid start is the right one, because none is. It cannot say the corrected directions are better or worse than the earlier ones. It cannot say a listener heard the slow clicks, or how far away it was. It cannot say the verdict of T-2038 is true or false. It cannot say which whales stopped and which began. The score is a net over cases.

## Repeat it

`DATA` is the folder of `2022.parquet`, `2023.parquet` and `2024.parquet` from the single-click release of T-2986. The interpreter needs numpy, scipy, pyarrow and numba. One process. The run takes several minutes. `test_grid.py` uses made-up numbers only.

```sh
python3 -I -B experiments/slow-bout-grid/test_grid.py
python3 -I -B experiments/slow-bout-grid/grid.py DATA experiments/slow-bout-grid/output.txt experiments/slow-bout-grid/starts.csv
for r in "admit full" "admit rounded" "reject full" "reject rounded"; do python3 -I -B experiments/slow-bout-grid/readings.py DATA $r; done | diff experiments/slow-bout-grid/readings.txt -
```

Expect the six lines of check 1 to say `PASS`, with the counts in the table above, and check 2 to say `PASS` on every season, with one line `unmatched corrected 2022 AMAR511.20220812T130110Z 147.42`. Then `reading1 holds`, `reading2` ending in `mixed`, and `reading3 wider than 0.02`. The program writes `starts.csv` only when both checks pass. Columns are the array, the seasons, the start, the bout and case counts, the mean and its interval, the random-moment band, both verdicts, and H2. No click time and no source row. The last command prints nothing when the four readings come out as committed. It takes about six minutes for each reading.

## Credits

The recordings are ADEON and AEON, from the University of New Hampshire and JASCO Applied Sciences through NOAA NCEI. [@abarsegov](https://github.com/abarsegov) made T-2038 and `slow.py`. [@lemonleks](https://github.com/lemonleks) made T-2986 and the single-click release. Pull request 5613 gives the map between the two arrays and the H2 function. No audio was read. The release is not in this repository.
