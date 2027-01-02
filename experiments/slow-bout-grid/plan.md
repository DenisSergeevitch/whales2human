# Plan: how much of the bout set, the listener score and H2 of T-2038 is an accident of where the bearing grid starts?

Written on 2 January 2027, before any bout was built at a grid start other than the two [T-5613](https://github.com/DenisSergeevitch/whales2human/pull/5613) already published. This is a check of method on published recordings. Every outcome at the published grid start was already known. It is **exploratory**. It is not a new test, and nothing about whales is decided by it.

The question. `bouts` in [`experiments/slow-listeners/slow.py`](../slow-listeners/slow.py) keeps slow clicks in windows of 6 degrees around `np.arange(-180, 180, 4.0)`, and keeps an event only when its bearing is within 4 degrees of that grid point. `listeners` uses a grid of 1 degree. The zero of the bearing is an accident of how the array lay on the sea floor and of the vector `azel` picks in the plane. Adding one constant to every bearing of a recording changes no angle between two whales. It changes only where the two grids fall.

T-5613 rebuilt the bouts of [T-2038](../../discoveries/slow-click-listeners.md) from the single clicks of [T-2986](../../tools/whale-minutes.md) twice, on the same clicks: once with the directions turned back to the array T-2038 used, and once with the corrected directions. About one bout in seven appeared under one array only, the listener score kept both published verdicts, and the onset reading H2 moved. One candidate for that difference needs no physics. If turning every bearing by a fraction of the 4 degree step changes the bout set as much as the change of array does, the differences T-5613 reported are of the size of an accident of the grid, and the p of H2 at one grid start is one draw from a spread. If the bout set hardly changes, the grid is ruled out and the array is what matters. Either answer is a result.

Owner of the track: @lari4. Pull request: #5616. Track: T-5616.

## What was opened before this commit

No bout was built from the release. No listener change and no H2 were computed at any grid start, including the two T-5613 published. What was opened:

- [AGENTS.md](../../AGENTS.md) and [`.agents/skills/autoresearch/SKILL.md`](../../.agents/skills/autoresearch/SKILL.md).
- [discoveries/slow-click-listeners.md](../../discoveries/slow-click-listeners.md), [`experiments/slow-listeners/plan.md`](../slow-listeners/plan.md), [`slow.py`](../slow-listeners/slow.py) (`events`, `bouts`, `listeners`, `beginnings`, `exposures`, `interval`, `answers`, `score`), and the verdict lines of `test.txt` and `development.txt`.
- The whole of the T-5613 packet that is not on this branch: its plan, its page, `recount.py` and `recount.txt`, `onset.txt`, `reading.txt`, and `h2_of`. The link is [pull request 5613](https://github.com/DenisSergeevitch/whales2human/pull/5613).
- [tools/whale-minutes.md](../../tools/whale-minutes.md) ("Published directions"), [`experiments/whale-minutes/listen.py`](../whale-minutes/listen.py) (`arrays`), [`experiments/adeon/lander.py`](../adeon/lander.py) (`azel`, `directions`), and the three rows of [`experiments/whale-minutes/recorders.csv`](../whale-minutes/recorders.csv). `moved.csv` has no row for `2022`, `2023` or `2024`.
- [tools/onset-level.md](../../tools/onset-level.md), [`experiments/onset-lean/lean.py`](../onset-lean/lean.py) (`Line`), [`tools/onset_bench.py`](../../tools/onset_bench.py) (`Table`, `by_weeks`, `week`), [tools/onset-flip.md](../../tools/onset-flip.md) and [`experiments/onset-flip/flip.py`](../onset-flip/flip.py) (`p_flipped`, 19,999 sets of signs, seed 0).
- [experiments/onset-single-clicks/README.md](../onset-single-clicks/README.md) and the `lander-slow` rows of [`tools/known-faults.csv`](../../tools/known-faults.csv).
- The SHA-256 and the row counts of the three Parquet files, and their column names. Not a bearing, and not a click time.

## What is already known

The values at a turn of 0 degrees, on both arrays, are published in T-5613 (`recount.txt`, `onset.txt`, `reading.txt`). No other grid start has been computed by anyone. The published verdicts on the tables of T-2038, which the first reading below is held against, are in `test.txt`: they go on hunting, and not answered.

## Files and their SHA-256

The program checks the three Parquet hashes before it reads a row. A mismatch stops the run and writes nothing else. `DATA` is the folder of the three files. Nothing from it is copied into the repository.

| File | Rows | SHA-256 |
| --- | ---: | --- |
| `2022.parquet` | 2,193,708 | `cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc` |
| `2023.parquet` | 2,126,855 | `ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03` |
| `2024.parquet` | 1,639,373 | `24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625` |

Columns, from the file schema, not from a row: `recording`, `second`, `whale`, `echo`, `bearing`, `height`, `loud`, `low`, `khz`, `alike`, `x`, `y`, `up`. The program reads `recording`, `second`, `loud`, `low`, `alike`, `x`, `y` and `up`. It does not read `echo`, `whale`, `bearing`, `height` or `khz`. The release `bearing` is the compass column, which T-5613 does not use, and this program does not use it either.

| File | SHA-256 |
| --- | --- |
| `experiments/slow-listeners/array.json` | `4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1` |
| `experiments/whale-minutes/recorders.csv` | `5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e` |
| `experiments/whale-minutes/recordings/2022.csv.gz` | `2babd9ff9420d8ef5a14a3d12b902ef641f4056e6a796b81c2409477056c14bf` |
| `experiments/whale-minutes/recordings/2023.csv.gz` | `fa271377246c60fa783e0fdff4b2eb4ec8f455230626383ccce8c1311fa7c201` |
| `experiments/whale-minutes/recordings/2024.csv.gz` | `6d7df56c72851186bca5cb494dd69f4b5d56803f8bf1ebefbb9841840e2dbbd8` |
| `experiments/slow-listeners/slow.py` | `884795cb61d1e70e53d9e325521dae14f9b5ed32e075393367b5b9d740e96bbe` |
| `experiments/adeon/lander.py` | `0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643` |
| `experiments/whale-minutes/listen.py` | `7393184d155deadd6819f23595e1ca2cd99b030d44419cfade73d387665df153` |
| `experiments/onset-lean/lean.py` | `fc0f7f520b040be09a0780def39f563fc691492df973e5d9cbff832202595546` |
| `experiments/onset-flip/flip.py` | `640cab9b94c322bb0d1f9f0b0d51e40a60c59d1b204a0d986fe2fd3ccb9d9330` |
| `tools/onset_bench.py` | `6ba143737e0ca66960ed104b168efc3c43e3697d8e39fb52a3aab5755b8b73c9` |

The program also checks `array.json`, `recorders.csv` and the three `recordings/*.csv.gz` hashes before it uses them. `slow.py` and the onset modules are imported, not copied, except `h2_of` as named below.

The published bout, listener and recording tables of T-2038 are read only for the H2 check on those tables. Their hashes are the ones in the plan of T-5613. A mismatch stops the run before a rebuilt bout.

## How the two sets of directions are obtained

Copied from the plan of T-5613 ("How the earlier directions are obtained"), which is not on this branch. The link is [pull request 5613](https://github.com/DenisSergeevitch/whales2human/pull/5613). Nothing in the map is fitted to a bout, a bearing or a case.

The release stores, for every click, the vector `v_c = (x, y, up)` of the delays after the corrected matrix, rounded to three decimals. It does not store the delays.

**Corrected array.** `listen.arrays` in [`experiments/whale-minutes/listen.py`](../whale-minutes/listen.py), from `recorders.csv` and `lander.VERT`. No row of `moved.csv` names these three deployments, so one calibration covers each. All three have `corner` 3, so the corner hydrophone is index 2, and `swapped` is empty, so `ends` is `[1, 3, 0]`. The shape is the stack of `VERT[h] - VERT[2]` for those `h`. The arms are `x_cm`, `y_cm`, `up_cm` divided by 100, in metres: 0.497, 0.499, 0.506 on `2022`; 0.476, 0.460, 0.511 on `2023`; 0.498, 0.486, 0.447 on `2024`. `T_corrected = shape / arms[:, None]`. The vertical is `(sin lean · cos toward, sin lean · sin toward, cos lean)` with the angles in radians. The lean is 0° on `2022`, 6.1° toward bearing 115° on `2023`, and 0° on `2024`. The corrected vertical is `(0, 0, 1)` on `2022` and on `2024`.

**Earlier array.** `T_earlier` and `up_earlier` from `experiments/slow-listeners/array.json` for that deployment. These are the matrices `slow.py` passed to `lander.directions` and `lander.azel`.

**The map.** With `v_c` as stored,

```
v_e = v_c @ inv(T_corrected).T @ T_earlier.T
```

Let `n = ||v||` for the vector of that array (`v_e` or `v_c`). The click is admitted when `abs(n - 1) < 0.12` and `loud > 11.8` and `alike > 0.4`, the gate of `lander.directions` at `snr=11.8`. The comparisons are the ones `recount.py` of T-5613 applies after `astype(float)` of the stored values. The unit vector is `u = v / n`. The bearing is `lander.azel(u, up)[0]`, with `up_earlier` or `up_corrected`. Nothing is added to it here. The turn below is the only addition, and it is applied after `azel`.

`M = T_earlier @ inv(T_corrected)` is not a rotation. T-5613 records that its determinant is positive on `2022` and negative on `2023` and on `2024`. This program does not replace `M` by a rotation. Echoes are not removed. `slow.py` does not remove them. The `echo` column is not read.

**Recordings.** The stamp in the release is the published name without the prefix: `AMAR511` for `2022`, `AMAR700` for `2023`, `AMAR370` for `2024`. Seconds come from `experiments/whale-minutes/recordings/<year>.csv.gz`. The program keeps every stamp in that table. A stamp that the release does not have is a recording with no clicks, so the recording counts stay 3,654, 3,030 and 2,695 and the second criterion still sees the neighbours 15 to 45 minutes away. A stamp in the release that is not in the table stops the run. The names passed to `slow.py` are `AMAR511.<stamp>` and the same for the other two prefixes.

Known faults that are not a screen here, as T-5613 listed them: `lander-mirrored`, `lander-leaning`, `lander-upside-down`, `lander-lifted-2025`, `lander-slow-not-2038`, `lander-lost-slow-clicks`, `lander-slow-sounder`, `lander-slow-8khz`. This program does not read the folder `slow`.

## The rules of slow.py that the turn does not change

Taken from [`experiments/slow-listeners/slow.py`](../slow-listeners/slow.py). The program calls `bouts`, `listeners`, `beginnings`, `exposures`, `answers` and `interval`. It does not reimplement them. It does not call `score` or `later`: `score` prints lines that do not decide, and `later` needs the whale counts. The verdict words are the expressions in `score`, copied below and not rewritten. Constants: `BIN = 5` seconds, `AWAY = 15` degrees, `WINDOW = 60` seconds, `QUIET = 90` seconds, `MARGIN = 0.04`. `turn(x) = (x + 180) % 360 - 180`, the same formula as the lambda in `slow.py`. It maps onto `[-180, 180)`, and `turn(180) = turn(-180) = -180`.

**Bouts**, `bouts(t, az, loud, low)`. For each grid bearing `g` in `arange(-180, 180, 4)`:

- Keep clicks with `abs(turn(az - g)) < 6`. Skip `g` if fewer than 5.
- Clicks less than 0.7 s apart are one event. The event keeps the loudest click. It has a start, an end, a loudness, a `low` and a bearing.
- An event is kept when its duration is under 0.6 s, the gap from the previous event's end is over 2.5 s (the first gap counts as 99), the gap to the next event's start is over 2.5 s, `low > 0.55`, and the event bearing is within 4° of `g`.
- The starts of the kept events, in pieces cut where two starts are more than 20 s apart. A piece needs at least 5.
- Of the gaps in the piece, those strictly between 3.5 s and 9 s, as logarithms. Need at least 4, and at least half of the gaps.
- Scatter: each logarithm minus the median of itself and up to two neighbours on either side, values clipped at 0.4 in absolute value, then the root of the mean square. The usual gap is the exponential of the median of those logarithms.
- The bearing of the piece is `turn(g + median(turn(event bearing - g)))`.
- Sort pieces by scatter above 0.12, then by more clicks first. The sort is stable, so a tie keeps the order of the grid scan. Keep a piece when no kept piece lies within 10° and overlaps it in time, with 20 s of slack at each end.
- Then keep the piece only when its scatter is under 0.12 and its usual gap is strictly between 4.3 s and 8 s.

**Listeners**, `listeners(t, az, callers)`, callers the bearings of the kept bouts.

- Drop a click unless `abs(turn(az - b)) > 15` for every caller.
- On a grid of 1° from −180 to 179, count clicks within 6°. While the maximum is at least 30, take that centre (`argmax`, the first maximum), take the click times within 6° of it, and keep the centre when at least 20 intervals are strictly between 0.25 s and 1.6 s. Then zero every grid point within 13° of the centre.

The listener bins are the histogram of those click times on `arange(0, seconds + 5, 5)`, each bin capped at 35, as `slow.table` writes a listener string. A bin is on in `exposures` when it holds at least 2 clicks, so the cap does not change a case. The pace array passed to `exposures` is empty. The lines of `score` that read the pace are not run.

**Beginnings**, `beginnings`. Bouts in order of `begin`. A bout is a beginning when its begin is more than 90 s after the previous bout's begin and at least 60 s from both ends of the recording. The previous begin is updated even when the bout was not a beginning. The score uses the full-precision begin, as `recount.mean_change` of T-5613 does. That is the path that printed the means this plan has to meet.

**Criterion 1.** `exposures` with `who="listener"`, then `interval` with 4,000 draws and `default_rng(0)`. For each beginning, `i = int(round(begin / 5))` and `k = 12`. The change is the mean of the 12 bins after `i` minus the mean of the 12 bins before `i`. The score is the mean of those changes. The week is `minute(name) // 10080`.

**Random moments**, as `score` makes them, because the verdict "a reaction" needs the band. One generator `default_rng(1)`. Two hundred draws. Each draw places every beginning at `uniform(60, seconds - 60)` inside its own recording and takes the mean change. The band is the 2.5 and 97.5 percentiles of those 200 means.

**The words of criterion 1**, the branch order in `score`, which tries "they go on hunting" first:

- `THEY GO ON HUNTING, no change of more than 0.04` when the whole interval lies strictly inside −0.04 and +0.04.
- else `A REACTION` when the interval leaves out 0 and the score lies strictly outside the random-moment band.
- else `open`.

The plan of T-2038 says that both can be true and that the page would then say so. The function `score` does not. This program follows the function. The line in the plan of T-2038 that withholds a verdict below 300 listeners or 12 weeks is not in `score` and is not applied. These sets are above both floors at the published start.

**Criterion 2**, `answers`, and the interval `score` builds for it, which is not `interval`. For every bout, not only the beginnings: another bout of the same recording more than 15° away, and the same for recordings whose start minute differs by 15 to 45 minutes, inclusive. The score is the share in the same recording minus the pooled share in the nearby recordings (`sum of the nearby counts / sum of the nearby denominators`). The interval draws whole weeks 4,000 times with `default_rng(0)`, the same index draw as in `score`. The words are `ANSWERED` when the lower end is above 0, `NOT ANSWERED, at most half as often again` when the upper end is under half the pooled nearby share, and `open` otherwise.

**H2.** Copied from `h2_of` in the T-5613 packet, which imports `Line`, `Table` and `p_flipped` and does not reimplement them. For a recording with at least one listener, the beginnings are the beginnings `slow.beginnings` returns on the full-precision bouts. Each kept begin is then rounded to 0.01 s with Python `round` (halves to even), which is the digit `slow.table` writes, and the onset step is `round(begin / 5)` on that rounded value. The residual is the second value of `Line.residuals` at that step. The case weight is `Table.cases`, the number of listeners. A recording with no listener is skipped, so H2 can report fewer beginnings than the score while the case count stays the number of listeners at the beginnings that remain. Weeks are `onset_bench.week`, summed by `by_weeks` in order of the week number. The score in points is `100 * sum(residuals) / sum(cases) / 12`. The p is `p_flipped` with 19,999 sets of signs from one `random.Random(0)`. The program stops if `onset_bench.week(name)` and `slow.minute(name) // 10080` disagree on a recording that has a bout.

On the published tables the begins are already written at 0.01 s, so the rounding does nothing. The listener strings are the published base-36 bins. That call is the check that the copied function still gives the page's H2.

## The turn

For a constant `c` in degrees, every admitted click gets the bearing `turn(az + c)` after `lander.azel` and before `bouts` and `listeners`. Nothing else changes: the same clicks, the same gates, the same functions.

The turn is applied to each of the two arrays:

- **earlier**, the stored vector mapped to the array of T-2038;
- **corrected**, the stored vector as it is, with the corrected vertical.

## The 16 starts

`c` = 0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 3.75 degrees. Sixteen starts. They are `k / 4` for `k` from 0 to 15, which are exact in binary floating point. They cover one step of the 4 degree grid of `bouts` and four steps of the 1 degree grid of `listeners`. `c = 4` is not one of the sixteen. It is only the second check.

## Two checks with a known answer

Both run before any of the other fourteen starts is scored. If either fails, the program writes the check lines, writes no table of the sixteen starts, writes no `starts.csv`, and exits with status 2.

**Check 1.** `c = 0` on each array gives the numbers of T-5613 exactly. Counts are exact integers. The mean is exact when printed to six decimals, as `recount.txt` prints it. H2 points and p are exact when printed to four decimals, as `onset.txt` and `recount.txt` print them.

| Array | Seasons | Bouts | Beginnings | Cases | Mean |
| --- | --- | ---: | ---: | ---: | ---: |
| earlier | 2022 with 2024 | 755 | 528 | 1,078 | −0.010745 |
| earlier | 2023 | 344 | 235 | 574 | −0.015244 |
| corrected | 2022 with 2024 | 750 | 523 | 1,065 | −0.015180 |
| corrected | 2023 | 356 | 237 | 580 | −0.022701 |

H2 on those rebuilt cases: −0.7293 points, p = 0.1451; −1.1047, p = 0.1083; −0.8690, p = 0.0877; −1.5218, p = 0.0267, in that same order.

H2 on the published tables of T-2038: −0.6622 points, p = 0.2029, and −0.8463 points, p = 0.1827.

**Check 2.** `c = 4` gives the bouts of `c = 0`, every one with the same beginning and the bearing turned by 4 degrees, and the same cases and the same mean, on both arrays and all three seasons.

What "the same" allows. The beginning is the same when the two begins are the same float. The begin is a click time, and the turn does not change a click time, so a piece that is the same piece has the same begin to the last bit. Printed as `slow.table` prints it, that is the same to 0.01 s, which is the last digit that table writes. The bearing is the same when it is within 1e-9 degrees of `turn(bearing_at_0 + 4)`. The mean is the same when the two unrounded means differ by at most 1e-9. The case count is the same when the integers are equal.

Whether an exact match is expected. The set of grid points of `bouts`, `arange(-180, 180, 4)`, is invariant under `g → turn(g + 4)`. The point 176 goes to `turn(180) = -180`, which is the first point of the scan, and every other point moves one place later. The angular windows are unchanged, because `turn` is periodic and the same constant is added to every bearing. So each piece is built again at the rotated grid point, with the same begin and with the bearing turned by 4 degrees, up to the sort. The sort is stable and the scan order has rotated by one place: the pieces that were built at 176 degrees are now built first. Where two pieces tie on the sort key (scatter above 0.12 or not, then the click count) and lie within 10 degrees and overlap in time, the one that appears first is kept. A pair that straddles the cut at ±180 can change which piece is kept. The grid points 176 and −180 are 4 degrees apart, and a piece bearing lies within 4 degrees of its grid point, so those two pieces can lie within 10 degrees. An exact match of every bout is therefore not guaranteed. The same rotation moves the listener grid by four steps of 1 degree. `listeners` takes the first maximum. A tie in the click count that straddles the last four grid points can change which centre is chosen, and then which other centres the 13 degree zeroing removes, even when every bout matched. An exact match of the cases is therefore not guaranteed either. Both are properties of the scan order. Neither is a property of the whales.

The stopping rule. A bout of `c = 0` is matched when `c = 4` has a bout in the same recording with the same begin and with the bearing within 1e-9 of `turn(bearing + 4)`. The match is one to one, greedy on recording and begin. The run stops when the unmatched bouts are more than 1% of the bouts of `c = 0`, on any array and any of the three seasons, and also on 2022 with 2024 pooled. One percent exactly does not stop the run: the test is `unmatched / bouts > 0.01`. A smaller difference does not stop the run. Every unmatched bout is listed with its recording and its beginning. The case count and the mean at `c = 4` are printed beside those of `c = 0` even when they differ. A difference there, with the bout list within 1%, does not stop the run. The page says what the listed bouts are, and whether the cases and the mean moved.

## What is counted at each of the 16 starts

For each array, for 2022 with 2024 and for 2023:

- bouts, beginnings, cases;
- how many bouts of that start have a bout at `c = 0` of the same array that begins within 0.5 s in the same recording, and how many have none. A bout is counted once. The match is not one to one: two bouts may share a partner. At `c = 0` every bout matches itself;
- criterion 1: the mean change, its 95% interval from `interval`, and the verdict words above, including the random-moment band;
- criterion 2: the score, its interval, the pooled nearby share, and the verdict words;
- H2: points and p.

The same 0.5 s match, in the other direction, is used for the stable bouts and for the comparison with the change of array. It is the tolerance T-5613 used for "the same bout".

## Summaries

For each array and each pair of seasons (2022 with 2024, and 2023), over the 16 starts: the smallest, the median and the largest of bouts, cases, mean change, H2 points and H2 p. And how many of the 16 starts have H2 p ≤ .05. The comparison uses the full p and `p <= 0.05 + 1e-12`, which is the "found" cut of `p_flipped` (k ≤ 999 out of 19,999). The median of 16 values is the average of the 8th and the 9th in sorted order. The median of 15 values is the 8th.

**The stable bouts.** A bout of `c = 0` is stable when every one of the other 15 starts of the same array has a bout that begins within 0.5 s in the same recording. The match at each start is not one to one. Count the stable bouts, and the share of the bouts of `c = 0` they are, for each array, for 2022 with 2024, for 2023, and for all three seasons.

The first criterion and H2 are then read again, at each start, on the beginnings whose bout is stable. The restriction is made as follows, and not by deleting bouts and calling `beginnings` again. `beginnings` runs first, on all bouts of that start, so the 90 s rule is the rule of the full set. A beginning is kept when that bout's begin lies within 0.5 s of a stable bout of `c = 0` of the same array in the same recording. The kept beginnings are handed to `exposures` as a bout table that contains only them. That does not let a bout which failed the 90 s rule become a beginning: consecutive beginnings are more than 90 s apart, because each is more than 90 s after the previous bout and the previous bout is at or after the previous beginning. H2 uses the same kept beginnings and the same listener strings. Criterion 2 is not restricted. The random-moment band is not recomputed for the restricted set, because no verdict is taken on it.

For the restricted reading, the same smallest, median and largest, of cases, mean change, H2 points and H2 p. A start with no restricted case is left out of those three numbers, and the count of such starts is printed.

**The comparison with the change of array.** T-5613 found that the share of bouts at `c = 0` of one array with no bout within 0.5 s under the other array, over all three seasons, was 157 of 1,099 and 164 of 1,106, which is 14% to 15%. This program counts that share again with the same rule and prints it. The reading uses the shares this program counts. If they are not 157 and 164, the page says so.

Beside that share: for each of the 15 other starts, the share of bouts of `c = 0` that have no bout within 0.5 s at that start of the same array. Smallest, median and largest of those 15 shares. The shares are counted over all three seasons, which is the denominator of the 157 and the 164, and they are also printed for 2022 with 2024 and for 2023.

And the mean change on 2022 with 2024: is the value of the other array at `c = 0` inside the range of the 16 starts of this array? Inside means between the smallest and the largest, including the ends. The same question for H2 points and for H2 p, on 2022 with 2024. The same three questions on 2023, which decide nothing.

## The three readings

Written before the run. 2023 is the development season of T-2038. It is reported beside. It decides nothing.

1. *The verdict of T-2038 does not depend on the grid start* when all 16 starts of both arrays give, on 2022 with 2024, both published verdicts: `THEY GO ON HUNTING, no change of more than 0.04`, and `NOT ANSWERED, at most half as often again`. Any start that gives another word on either criterion counts against. It is named with its `c`, its array, its mean, its interval, its random-moment band and both verdicts.

2. *The difference between the two arrays is of the size of a grid accident* when, for the mean change on 2022 with 2024, each array's value at `c = 0` lies inside the range of the other array's 16 starts, and the median share of bouts lost between two starts of one array is at least half the share lost between the two arrays. The median is the median of that array's 15 all-season shares. Half the between-array share is half of the share this program counts for that array (earlier against corrected, and corrected against earlier). The difference is *larger than a grid accident* when neither value lies inside the other's range. Anything else is mixed. The page gives the numbers in every case.

3. *The p of H2 at one grid start is one draw from a spread.* The plan of T-5183 gives the Monte Carlo standard deviation of a p near .05 as 0.0015 with 19,999 sets of signs (the page prints 0.00154). A range of p over the 16 starts wider than 0.02, the tolerance T-5613 set for reproducing H2, means a later page should quote the median over the 16 starts and the range, and not the p at one start. A range under 0.02 means the grid is not why H2 failed to reproduce. A range equal to 0.02 is neither sentence, and the page says the number. The range is the largest minus the smallest. The reading is taken separately on each array, on 2022 with 2024. If the two arrays disagree, both numbers are given and the reading is mixed. 2023 is printed beside and decides nothing.

## The strongest rival explanation

A spread over grid starts need not be the 4 degree grid of `bouts`. It can be the 1 degree grid of `listeners`, or the order in which `bouts` sorts pieces that tie.

The sixteen starts fall into four groups of four that share the listener grid, up to a rotation by a whole number of degrees: `c` modulo 1. The groups are the starts with fractional part 0, 0.25, 0.5 and 0.75. Inside a group the four starts are 1 degree apart, which is a whole step of the listener grid and a fraction of a step of the bout grid. The program prints, for each array, each pair of seasons and each group, the smallest and the largest of the bout count, of the mean change and of H2 p.

The bout grid is at work when, inside at least one group, the four bout counts are not all equal. A move of the mean inside a group whose bout counts are equal can still be the sort, or the listener scan order at the wrap: the page says the bout counts were equal and gives the range of the mean. When every group has one bout count, and the means inside every group agree to 0.0005 (0.05 points, half the last digit of the discovery page), and the H2 p values inside every group agree to 0.0015, a spread that remains between the groups is what the listener grid can explain.

## What could this study detect

There is no listener response to detect here. The design adds a constant to every bearing. No angle between two whales changes, and no whale can have caused the constant. It can show how far the bout count, the case count, the listener score and the p of H2 move under that constant, and whether that move is as large as the move between the two arrays. It cannot say which grid start is the right one, because none is. It cannot say the corrected directions are better or worse than the earlier ones. It cannot say a listener heard the slow clicks, or how far away it was. It cannot say the verdict of T-2038 is true or false. It cannot say which whales stopped and which began. The score is a net over cases. 2023 decides nothing.

## Commands

`DATA` is the folder of `2022.parquet`, `2023.parquet` and `2024.parquet`. The interpreter needs numpy, scipy, pyarrow and numba. `slow.py` imports the array code. One process: a process pool is not used.

```sh
python3 -I -B experiments/slow-bout-grid/test_grid.py
python3 -I -B experiments/slow-bout-grid/grid.py DATA experiments/slow-bout-grid/output.txt experiments/slow-bout-grid/starts.csv
```

`test_grid.py` uses made-up numbers only. `grid.py` writes `output.txt` and, only when both checks pass, `starts.csv`. The csv is derived. Columns: `array`, `seasons`, `start`, `bouts`, `beginnings`, `cases`, `bouts_matched_to_0`, `mean_change`, `interval_low`, `interval_high`, `band_low`, `band_high`, `verdict_1`, `answers`, `answers_low`, `answers_high`, `near`, `verdict_2`, `h2_points`, `h2_p`. No click time and no source row. The random-moment band is in the csv because the verdict "a reaction" is not readable without it. `output.txt` has the checks, then one line per array, season pair and start, then the summaries, the stable bouts, the restricted reading, the comparison with the change of array, the four listener-grid groups, and the three readings with the verdict under this plan.

## Dated note, 2 January 2027, after the run

By the supervisor of the run. Nothing above this note was changed after the first commit, except the placeholders for the owner, the pull request and the track on line 9.

**The fifth number of check 1.** The plan has −0.015180 for the corrected array on 2022 with 2024. That was the mean of the second count of T-5613 when this plan was written. A review of that pull request then found that the second count took the beginning of a bout as `bouts` returns it, where the plan of T-5613 rounds it to 0.01 s before the score. Put right, it gives −0.015336, which is the number of the first program and of the page of T-5613. The program of this plan takes the beginning as `bouts` returns it, so check 1 passed on the number the plan names. The other numbers of check 1 are the same under both.

**A value stored on a gate.** The same review found that the release stores `loud` to 0.1 and `alike` and `low` to 0.01, and that the programs of T-5613, and this one, let a value stored exactly on a gate pass. T-2038 gated values that were not rounded. This plan did not name the choice.

Both were found after the run, so the page names them and gives the counts under the other readings. `grid.py` has two switches, `TIES` and `BEGIN`, whose defaults are the run of the plan, and `readings.py` counts the 16 starts under the four combinations into `readings.txt`. The committed `output.txt` and `starts.csv` come out the same to the byte with the switches in place.

When the pull request had its number, the placeholders for the owner and the pull request near the top of this file were replaced by @lari4 and #5616. The plan as first committed is `1aa9074566`.

## Dated note, 2 January 2027, after a review of the pull request

By the supervisor. A multi-agent review (revmux: three Claude reviewers and one Codex reviewer) returned eleven minor findings. What they change:

- **A planned count the program does not print.** The plan asks, on 2023 too, whether each array's value at the published start lies inside the other array's 16. `grid.py` prints this for 2022 with 2024 only. The page answers the 2023 questions from `starts.csv`: all six lie inside. They decide nothing.
- **The restricted set and the 4 points.** The plan takes no verdict on the beginnings of stable bouts, and the page had given a missing random-moment band as the reason. The first verdict needs no band. The page now says what the committed output shows: on 2022 with 2024 the lower end of the restricted interval is below −0.04 at 16 of 16 starts of the corrected array and at 6 of 16 of the earlier one. "Holds at every start" is said of the full bout set only.
- **The beginning of a bout** was fixed by this plan at full precision; the page had said the plan did not name it.
- **In the program, with no change of an output:** `build` stops on an unknown value of `BEGIN`; the two tests of the turn call `build`, the function of the run, and `pieces`, which only the tests used, is gone; a docstring is put right. 11 tests.
- Counts of clicks on a gate are quoted from pull request 5613 with their source, the labels of three all-season rows are put right, and the ledger texts say that the verdicts, the means and the p values are those of 2022 with 2024.
