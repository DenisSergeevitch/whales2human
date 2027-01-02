# T-5613 · The listener reading of T-2038 stands on the corrected directions of T-2986

**Yes, on the years kept aside.** With the corrected directions the listeners' share of time clicking falls by 1.5 points in the minute after a bout begins (−3.3 to −0.1), on 1,065 listeners at 523 beginnings, and the rule still says they go on hunting. A second slow clicker is 1.0 points less common than in a recording 15 to 45 minutes away (−4.5 to +2.2), on 750 bouts, and the rule still says not answered. The check that turns the release back to the array of T-2038 passes: 1,006 of 1,047 published cases on 2022 with 2024, 547 of 559 on 2023, and 1,044 of 1,069 published bouts. Both verdicts also hold under the other reading of a value that the release stores exactly on a gate, which a review found after the runs: −1.1 points (−2.8 to +0.3) on 1,015 listeners. So whether the interval of the first criterion still includes zero depends on that reading, and on 2022 with 2024 the rule of T-2038 for a reaction is met under neither. The onset reading H2 is another matter: on the rebuilt cases it missed the band the plan set for it, so this page says nothing about what the directions do to H2. This is a reproduction and a sensitivity analysis. Every outcome on these recordings was already published. It is not a new test.

@lari4 · [#5613](https://github.com/DenisSergeevitch/whales2human/pull/5613) · T-5613 · 2 January 2027 · exploratory · [plan](plan.md) · [check](check.txt) · [reading](reading.txt) · [onset](onset.txt) · [cases](cases.csv) · plan, program, outputs and first page by Grok Build (grok-4.7-build) from a brief · second count, the section on it and the corrections by Claude Code · the two readings of a value on a gate after a multi-agent review (revmux: three Claude reviewers and one Codex reviewer) · no person has recounted

The recordings are the Northeast Channel deployments `2022`, `2023` and `2024` of ADEON and AEON, University of New Hampshire and JASCO Applied Sciences, kept by NOAA NCEI. The listener rule is [T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov. The directions and the single-click release are [T-2986](../../tools/whale-minutes.md) by @lemonleks. [T-5538](../onset-single-clicks/README.md) tried to build the cases from that release and its check failed. This page is the two steps that page named.

## The check

The release stores each click already multiplied by the corrected array. The earlier direction is that vector times the map fixed by the two committed calibrations. Nothing is fitted to a bout, a bearing or a case. [The plan](plan.md) has the map. Stage A runs the rules of [`slow.py`](../slow-listeners/slow.py) on those turned directions and asks for the published cases.

| | Published | Turned back | Floor |
| --- | ---: | ---: | ---: |
| Cases, 2022 with 2024 | 1,047 | **1,006** | 943 |
| Cases, 2023 | 559 | **547** | 476 |
| Mean change, 2022 with 2024 | −0.010 | **−0.0107** | within 0.015 |
| Mean change, 2023 | −0.011 | **−0.0152** | within 0.020 |
| Bouts, of 1,069 | 1,069 | 1,044 | not a floor |

The four floors pass. [check.txt](check.txt) has the lines.

The floor counts a published case as found when its beginning and its listener have a match in the rebuild. That is the count before the 90 s rule runs on the rebuilt bouts. On 2023 one of the 547 is then not scored: in `AMAR700.20230815T124138Z` the published case at 172.47 s has its match, but the rebuild also has a bout at 112.16 s that the publication lacks, 60.31 s earlier, and the rule drops the later one. So 546 of the 559 published cases are among the 574 scored ones. On 2022 with 2024 all 1,006 are among the 1,078 ([recount.txt](recount.txt)). The maintainer found this at review.

The turned-back score, printed to three decimals as `score` prints it, is −0.011 (−0.028 to +0.003) on 1,078 listeners and −0.015 (−0.051 to +0.020) on 755 bouts. Both verdicts match the published ones: they go on hunting, and not answered. On 2023 the first verdict matches and the second is open. 2023 is the season the plan of T-2038 was made on. It decides nothing.

Of the 25 published bouts that are not found, none lack an admitted click in the window, and none lack a click within 6° of the published bearing. All 25 are the screen. Of the 53 published cases that are not found, 48 lose their beginning and 5 keep it and lose the listener within 4°. The release omits 45, 27 and 25 recordings that the tables list. Each has no clicks and no published bout. Admitted clicks with `echo` true are 4,274, 4,137 and 5,291. They are counted and not dropped.

## The two readings

Same clicks. The second run uses the corrected directions as the release stores them, and recomputes the bearing. It does not use the compass column of the release.

| | Published | Turned back | Corrected |
| --- | --- | --- | --- |
| 2022 with 2024, change | −1.0 (−2.7 to +0.5), 1,047 | −1.1 (−2.8 to +0.3), 1,078 | **−1.5 (−3.3 to −0.1), 1,065** |
| Verdict | they go on hunting | they go on hunting | **they go on hunting** |
| 2022 with 2024, second slow clicker | −1.2 (−4.9 to +2.6) | −1.5 (−5.1 to +2.0) | **−1.0 (−4.5 to +2.2)** |
| Verdict | not answered | not answered | **not answered** |
| 2023, change | −1.1 (−3.1 to +1.3), 559 | −1.5 (−3.5 to +0.9), 574 | −2.3 (−3.5 to −0.7), 580 |
| 2023, second slow clicker | 0.0 (−7.0 to +6.7), not answered | +1.7 (−5.1 to +8.5), open | +2.9 (−3.2 to +8.9), open |

A point is one hundredth of the share of time, the unit of the discovery page. The program prints the share. On the corrected directions the interval for 2022 with 2024 no longer includes zero. It stays inside 4 points, which is the rule for "they go on hunting", so the verdict does not change. T-2038 calls it a reaction when the interval leaves out zero and the score also lies outside 95% of the random moments of the same recordings. Those run from −1.8 to +1.4 points, and the score of −1.5 sits inside that band, 0.3 points from its edge. Both verdicts can hold at once under that rule, and on 2022 with 2024 only the first does.

On 2023 both hold on the corrected directions. The interval (−3.5 to −0.7) leaves out zero and stays inside 4 points, and the score of −2.3 lies outside the random moments of that season (−2.1 to +1.6). The plan of T-2038 says of that case: "the change is real and small, and we say so." The program prints one line because `score` looks at the first rule first. With the earlier array the 2023 interval includes zero, so on this season it is the corrected directions that make the second rule met, under the reading of the plan. Under the other reading of a value on a gate it is not met (next section). The second criterion is open on both extractions. 2023 is the season the plan of T-2038 was made on and decides nothing.

## A value stored on a gate

Found by a review after the runs, and named here with the count under the other reading, as the project's rules ask.

The release stores `loud` to 0.1 and `alike` and `low` to 0.01. T-2038 gated the unrounded values: `loud > 11.8`, `alike > 0.4`, `low > 0.55`. A stored 11.8 can have been 11.76 or 11.84, so the release cannot say on which side such a click was. The program reads the stored number as the value just above the decimal, so every such click passes. The dated note in the plan says this is how `lander.directions` compares. That is wrong: given the stored column, `lander.directions` would fail every one of them. The note was written before any bout was built, and the choice was not made with a result in view, but it is one of two readings and neither is the gate of T-2038.

The rows concerned are many: 110,341 with `loud` 11.8, 26,346 with `alike` 0.40 and 70,179 with `low` 0.55, of 5,959,936. The stored value below 11.8 has no row and the value above has about as many as 11.8 itself, so the release appears to be cut near 11.75, and about half of those rows were above the gate before rounding ([recount.txt](recount.txt)).

[ties.txt](ties.txt) has every number under both readings. "Passes" is the reading of the plan and of every other section of this page.

| | A value on a gate passes | It fails |
| --- | --- | --- |
| Published cases found, 2022 with 2024 (floor 943) | 1,006 of 1,047 | 977 of 1,047 |
| Published cases found, 2023 (floor 476) | 547 of 559 | 531 of 559 |
| Of those, scored in the rebuild, 2022 with 2024 and 2023 | 1,006 and 546 | 977 and 531 |
| Published bouts found | 1,044 of 1,069 | 1,016 of 1,069 |
| Turned back, 2022 with 2024 | −1.1 (−2.8 to +0.3), 1,078 | −0.9 (−2.6 to +0.6), 1,026 |
| Corrected, 2022 with 2024 | **−1.5 (−3.3 to −0.1), 1,065** | **−1.1 (−2.8 to +0.3), 1,015** |
| Both verdicts, 2022 with 2024, either array | go on hunting, not answered | go on hunting, not answered |
| Turned back, 2023 | −1.5 (−3.5 to +0.9), 574 | −1.0 (−2.9 to +1.4), 546 |
| Corrected, 2023 | −2.3 (−3.5 to −0.7), 580 | −1.6 (−2.8 to +0.0), 555 |
| H2 turned back, 2022 with 2024 (published −0.66, p = .20) | −0.73, p = .145 | −0.67, p = .206 |
| H2 turned back, 2023 (published −0.85, p = .18) | −1.10, p = .108 | −0.69, p = .244 |
| H2 corrected, 2022 with 2024 | −0.87, p = .088 | −0.63, p = .209 |
| H2 corrected, 2023 | −1.52, p = .027 | −1.32, p = .031 |

What holds under both readings: the four floors of the check, the two verdicts on 2022 with 2024 on either array, and, on 2022 with 2024, a corrected score that is lower than the turned-back one by 0.2 to 0.5 points. What does not: the interval that leaves out zero, and the second rule met on 2023. On 2023 under the other reading the corrected score of −1.6 lies inside the random moments (−1.9 to +2.1).

Neither reading is the better rebuild on every count. More published cases are found when a value on a gate passes. On 2023 the mean of the turned-back cases is nearer the published −0.011 when it fails (−0.0104, against −0.0152 when it passes), and on 2022 with 2024 the two are about as near to −0.010 (−0.0088 and −0.0107). Neither is picked here. A later page that rebuilds these cases from the release should give both, or draw the side of each such click at random and say so before it runs.

## Where the cases differ

[cases.csv](cases.csv) has one row per case: the recording, the beginning, the listener bearing in each frame, and `common`, `earlier` or `corrected`. Bearings are grid centres in their own frame. They are not subtracted.

| | Common | Only turned back | Only corrected |
| --- | ---: | ---: | ---: |
| 2022 with 2024 | 892 | 186 | 173 |
| 2023 | 463 | 111 | 117 |
| All three seasons | 1,355 | 297 | 290 |

The next means pool all three seasons, 2023 included, because that is what the program printed. On the 1,355 common cases the mean is −0.0169 with the turned-back bins and −0.0174 with the corrected bins. The 297 earlier-only cases read +0.0087 (−0.017 to +0.035), the other sign. The 290 corrected-only cases read −0.0204 (−0.051 to +0.007), the sign of the common cases. Both intervals include zero. The matched listeners barely move, and the set of bouts does. That points to the cases only one array finds as the place where the score moves from −1.1 to −1.5 points. The split for 2022 with 2024 alone is not in a committed output, and the page cannot say the move is the vertical.

Bouts matched on recording and beginning within 0.5 s: 942, all with a direction. The median angle between the two caller directions, after the map, is 0.195°. Four of the 942 are over 15°. 157 bouts appear only under the earlier array and 164 only under the corrected one. Listeners that cross the 15° line: 31 of 1,784 when an earlier listener is mapped onto the corrected callers, and 29 of 1,779 the other way. Listeners with no counterpart within 6°: 227 of 1,974 and 232 of 1,983. None of them lacks a direction.

The planted silences of T-2038 were measured on its published cases. Of the 1,078 turned-back cases on 2022 with 2024, 892 are in common with the corrected extraction. That is not the same list. This page does not inherit those shares.

## What a later page should use

The corrected directions. The rule was fixed in the plan before this run. Stage A passed, both criteria on 2022 with 2024 keep the published verdict, and the median caller angle is under 15°. The condition for trusting neither was not met.

One half of that condition carries almost no information, and the plan did not see it. The caller angle compares the turned-back direction of a click with its corrected direction carried through the same map. For a single click those are the same vector, so the angle is zero whatever the vertical is. For a bout the program takes the median of each component in each frame and then maps one of the medians. That does not give the same vector even for the same clicks, and the two extractions do not keep exactly the same clicks either. The 0.195° is the two together, and they were not measured apart. Either way the angle says next to nothing about the vertical, so the answer above rests on the check, on the two verdicts and on the measurement of T-2986.

The listeners that cross the 15° line, 31 of 1,784 and 29 of 1,779, are under 2%. That count changes two things at once: the listener's direction goes from a grid centre to a mapped median, and the callers are those of the other extraction. It is the share that cross when the whole procedure changes, and not the effect of the vertical alone.

The onset reading H2 does not come along. On the turned-back cases it is −0.7293 points, p = 0.1451, on 1,078 cases at 466 beginnings, against the page's −0.66 and p = .20. On 2023 it is −1.1047, p = 0.1083, on 574 cases, against −0.85 and p = .18. The points on 2022 with 2024 are inside 0.10. The other three comparisons are not. The plan says the pipeline did not reproduce H2, and a move on the corrected cases is not attributed to the directions. Those corrected cases read −0.8690, p = 0.0877, and −1.5218, p = 0.0267. [T-5538](../onset-single-clicks/README.md) had reported −1.39, p = .0496, on 2023, on a set that had not passed its case floor. This page cannot say how much of that move the directions make.

The miss is not in the arithmetic. The same function, fed the published tables of T-2038, gives −0.6622 points, p = 0.2029, on 1,047 cases and −0.8463, p = 0.1827, on 559, which are the figures of [T-5183](../../tools/onset-flip.md) ([recount.txt](recount.txt)). What differs is the input: the list of cases, and the click strings of the cases that are found again, which are not the same strings as the published ones. On 2022 with 2024 the 1,078 turned-back cases hold 1,006 of the 1,047 published ones, and p goes from .20 to .15. On 2023 the 574 hold 546 of the 559 (547 have a match, and one of them is dropped by the 90 s rule of the rebuild), and p goes from .18 to .11. How much of that is the changed list and how much the changed strings was not counted.

The miss also depends on the reading of a value on a gate. When such a value fails, H2 on the turned-back cases of 2022 with 2024 is −0.67, p = .206, inside the band, and 2023 is −0.69, p = .244, outside it. The second check fails under both readings, on different seasons. Read together with T-5538, the p of H2 on one season moves by several hundredths with choices that no whale made: which clicks on a gate are kept, and which array names the bearings. On 2023 the corrected directions give p = .027 and .031 under the two readings. 2023 is the season the rule was made on, the check before it failed, and it is one of many numbers here. All of this was counted after the outcomes were seen.

## What was recounted

Every command of this page was run again by the supervisor of the run, and `check.txt`, `reading.txt`, `cases.csv` and `onset.txt` came out the same to the byte.

[`recount.py`](recount.py) is a second program, written from the plan before the numbers above were read. It loads the release, maps the directions, applies the gates and matches the published cases in its own code. It shares with the first program, and so does not check: `slow.bouts`, `slow.listeners`, `slow.beginnings` and `slow.exposures`, which the plan requires of any program, the azimuth of `lander.azel`, the corrected calibration of `listen.arrays` and the hash check. [recount.txt](recount.txt) has its lines.

| | First program | Second count |
| --- | ---: | ---: |
| Published cases found, 2022 with 2024 | 1,006 of 1,047 | 1,006 of 1,047 |
| Published cases found, 2023 | 547 of 559 | 547 of 559 |
| Of those, scored in the rebuild | not counted | 1,006 and 546 |
| Published bouts found | 1,044 of 1,069 | 1,044 of 1,069 |
| Turned back, 2022 with 2024: bouts, beginnings, cases, mean | 755, 528, 1,078, −0.010745 | 755, 528, 1,078, −0.010745 |
| Turned back, 2023 | 344, 235, 574, −0.015244 | 344, 235, 574, −0.015244 |
| Corrected, 2022 with 2024 | 750, 523, 1,065, −0.015336 | 750, 523, 1,065, −0.015336 |
| Corrected, 2023 | 356, 237, 580, −0.022701 | 356, 237, 580, −0.022701 |
| The same four means when a value on a gate fails | −0.008772, −0.010379, −0.010837, −0.016066 | the same |
| Bouts under one array only | 157 and 164 | 157 and 164 |

The first version of the second count gave −0.015180 for the corrected cases of 2022 with 2024. It passed the unrounded beginning of a bout to the score, where the plan rounds it to 0.01 s first; one bout at 282.5008 s then fell in the next 5 s step. With the beginning rounded as the plan says, the two programs agree to the last digit printed.

The same count asked what became of the bouts that only one array finds. Of the 157 under the earlier array, 48 overlap in time a bout the corrected array has in that recording, 26 lie beside a bout that does not overlap, and 83 are in a recording where the corrected array has no bout. Of the 164 the other way, 49, 27 and 88. So about half of these bouts are not the same bout with a later first click. They are there under one array and absent under the other, although the two use the same clicks. Which gate or screen decides that was not counted.

Not recounted by the second program: the intervals, the random moments, the second criterion, the split into common and other cases, the listeners that cross the line, and H2 on the rebuilt cases. Four reviewers read `corrected.py` and one of them ran its functions again with the columns kept as stored, which is how the two readings of a value on a gate were found. No person has recounted any of it.

## What this cannot show

That a listener heard the slow clicks, or how far away it was. The recorder heard both. Anything about a whale that was silent. That the corrected vertical is true up beyond what T-2986 measured, or where north is. A new test: the outcomes were published first. Which whales stopped and which began. The score is a net over cases. The hours after the 2024 recorder was lifted stay in, because they are in the tables of T-2038. This page does not say they are hours on the sea floor.

## Repeat it

`DATA` is the folder of the three Parquet files `2022.parquet`, `2023.parquet` and `2024.parquet`. The interpreter needs numpy and pyarrow. `slow.py` imports the array code, which imports numba. The commands recompute. `read` and `onset` do not read `check.txt`.

```sh
python3 -I -B experiments/slow-listeners-corrected/test_corrected.py
python3 -I -B experiments/slow-listeners-corrected/corrected.py check DATA experiments/slow-listeners-corrected/check.txt
python3 -I -B experiments/slow-listeners-corrected/corrected.py read DATA experiments/slow-listeners-corrected/reading.txt experiments/slow-listeners-corrected/cases.csv
python3 -I -B experiments/slow-listeners-corrected/corrected.py onset DATA experiments/slow-listeners-corrected/onset.txt
```

```sh
python3 -I -B experiments/slow-listeners-corrected/corrected.py ties DATA experiments/slow-listeners-corrected/ties.txt
python3 -I -B experiments/slow-listeners-corrected/recount.py DATA > experiments/slow-listeners-corrected/recount.txt
```

`test_corrected.py` reports 17 tests, OK. `ties` rewrites [ties.txt](ties.txt), 70 lines, and `recount.py` rewrites [recount.txt](recount.txt), 33 lines, both the same to the byte. `recount.py` checks the hashes of the three files before it reads a row. `check` exits 0 and [check.txt](check.txt) ends with `stage A: PASS`, `cases 2022+2024: 1006 of 1047`, `cases 2023: 547 of 559`, and `bouts found: 1044 of 1069`. `read` writes [reading.txt](reading.txt), which contains `The reading stands: yes` and `Trust: corrected`, and [cases.csv](cases.csv), 1,942 data rows. `onset` writes [onset.txt](onset.txt). Expect `2022+2024 stage A second check: FAIL` and `2023 stage A second check: FAIL`, and the sentence that the pipeline did not reproduce H2.
