# Plan: does the listener reading of T-2038 stand on the corrected directions?

Written on 2 January 2027, before any listener change was computed on either set of directions. This is a reproduction and a sensitivity analysis. Every outcome on these recordings is already published. It is **exploratory**. It is not a new test.

The question has three stages. Stage A rebuilds the bouts, the listeners and the cases of [T-2038](../../discoveries/slow-click-listeners.md) from the single clicks of [T-2986](../../tools/whale-minutes.md), with the directions turned back to the array T-2038 used, and asks for the published cases. Stage B, only if that check passes, reads the same clicks with the corrected directions. Stage C, only if the check passes, reads H2 of [T-5134](../../tools/onset-level.md) with the p of [T-5183](../../tools/onset-flip.md) on both sets of cases. If stage A fails, B and C are not run.

Owner of the track: @lari4. Pull request: #5613.

## What was opened before this commit

No bout was built from the release, and no listener's change was computed on any direction. What was opened:

- The rules in [`experiments/slow-listeners/slow.py`](../slow-listeners/slow.py), [`plan.md`](../slow-listeners/plan.md), `test.txt`, `development.txt` and `power.txt`.
- [`tools/whale-minutes.md`](../../tools/whale-minutes.md) on the published directions and on the release; [`experiments/whale-minutes/check.py`](../whale-minutes/check.py) (`clicks`, `turned`, `rotation`, `directions`); `check.txt`, `clicks.txt`, `directions.txt`; [`tables.py`](../whale-minutes/tables.py) `every_click`; [`listen.py`](../whale-minutes/listen.py) `arrays`, `shape`, `ends`, `vertical`.
- The two calibrations below, and the angle a rounding to three decimals makes on made-up unit directions. That is a property of the matrices, not a bout.
- The schemas and the row counts of the three Parquet files, after the SHA-256 check. The recording column only, to see which stamps are present. Not a bearing, not a click time used as a listener.
- [`experiments/onset-single-clicks/`](../onset-single-clicks/) (`README.md`, `plan.md`, `attempts.md`, `single.py`, `after.py`, `after.txt`), as the attempt that did not pass and as the model for a loss count.
- [`experiments/onset-lean/lean.py`](../onset-lean/lean.py) `Line`, [`experiments/onset-flip/flip.py`](../onset-flip/flip.py) `p_flipped`, [`tools/onset_bench.py`](../../tools/onset_bench.py) `Table`, and the real-table lines of [`experiments/onset-flip/output.txt`](../onset-flip/output.txt).
- Every `lander-` row of [`tools/known-faults.csv`](../../tools/known-faults.csv), and `python3 -I tools/known_faults.py SADEON`. [`experiments/slow-listeners-gulf/`](../slow-listeners-gulf/) is a neighbour and is not repeated. `experiments/listener-horizons/` is not on this branch.
- The published bout and listener tables, only to count rows and to see that the recordings missing from the release hold no published bout.

## Files and their SHA-256

The program checks every hash before it uses the file. A mismatch stops the run and writes nothing else.

The single-click release of T-2986, three files. The folder is the argument `DATA`. Nothing from it is copied into the repository.

| File | Rows | SHA-256 |
| --- | ---: | --- |
| `2022.parquet` | 2,193,708 | `cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc` |
| `2023.parquet` | 2,126,855 | `ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03` |
| `2024.parquet` | 1,639,373 | `24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625` |

Columns, from the file schema: `recording` (dictionary of string, stamp `YYYYMMDDTHHMMSSZ`), `second` (float), `whale` (int16), `echo` (bool), `bearing`, `height`, `loud`, `low`, `khz`, `alike`, `x`, `y`, `up` (all float). `x`, `y` and `up` are the un-normalised direction `delays @ T.T` rounded to three decimals, from `every_click` in `tables.py`. They are of length 1 when the delays fit the array. The release `bearing` is not used. See below.

| File | SHA-256 |
| --- | --- |
| `experiments/slow-listeners/array.json` | `4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1` |
| `experiments/start-stop/array.json` | `4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1` |
| `experiments/whale-minutes/recorders.csv` | `5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e` |
| `experiments/whale-minutes/moved.csv` | `a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308` |
| `experiments/whale-minutes/recordings/2022.csv.gz` | `2babd9ff9420d8ef5a14a3d12b902ef641f4056e6a796b81c2409477056c14bf` |
| `experiments/whale-minutes/recordings/2023.csv.gz` | `fa271377246c60fa783e0fdff4b2eb4ec8f455230626383ccce8c1311fa7c201` |
| `experiments/whale-minutes/recordings/2024.csv.gz` | `6d7df56c72851186bca5cb494dd69f4b5d56803f8bf1ebefbb9841840e2dbbd8` |
| `experiments/slow-listeners/2022-bouts.csv` | `878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4` |
| `experiments/slow-listeners/2022-listeners.csv` | `01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4` |
| `experiments/slow-listeners/2022-recordings.csv` | `22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0` |
| `experiments/slow-listeners/2023-bouts.csv` | `173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b` |
| `experiments/slow-listeners/2023-listeners.csv` | `43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919` |
| `experiments/slow-listeners/2023-recordings.csv` | `fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d` |
| `experiments/slow-listeners/2024-bouts.csv` | `65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31` |
| `experiments/slow-listeners/2024-listeners.csv` | `9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40` |
| `experiments/slow-listeners/2024-recordings.csv` | `62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9` |

The two `array.json` files are the same bytes. For `2022`, `2023` and `2024` the objects are the same. T-2038 read `experiments/slow-listeners/array.json`. T-2986's `check.py clicks` read `experiments/start-stop/array.json`. Either file is the earlier array.

## How the earlier directions are obtained

The release does not carry the delays between hydrophones. It carries, for every click, the vector those delays make after the corrected matrix. That is enough. The relation is fixed by the two committed calibrations. It is not fitted to a bout, a bearing or a case.

**Corrected array.** `listen.arrays` in [`experiments/whale-minutes/listen.py`](../whale-minutes/listen.py), from `recorders.csv` and `lander.VERT`. No row of `moved.csv` names `2022`, `2023` or `2024`, so one calibration covers the deployment. All three have `corner` 3, so the corner hydrophone is index 2, and `swapped` is empty, so `ends` is `[1, 3, 0]`. The shape is the stack of `VERT[h] - VERT[2]` for those `h`. The arms are `x_cm`, `y_cm`, `up_cm` divided by 100, in metres: 0.497, 0.499, 0.506 on `2022`; 0.476, 0.460, 0.511 on `2023`; 0.498, 0.486, 0.447 on `2024`. `T_corrected = shape / arms[:, None]`, the division that scales each row. The vertical is `(sin lean · cos toward, sin lean · sin toward, cos lean)` with the angles in radians. The lean is 0° on `2022`, 6.1° toward bearing 115° on `2023`, and 0° on `2024`. So the corrected vertical is `(0, 0, 1)` on `2022` and on `2024`.

**Earlier array.** `T_earlier` and `up_earlier` from `experiments/slow-listeners/array.json` for that deployment. These are the matrices `slow.py` passed to `lander.directions` and `lander.azel`.

**The map.** In `every_click`, `v = delays @ T.T` and the file stores `v` rounded to three decimals, not the unit vector. With `v_c = (x, y, up)` as stored,

```
v_e = v_c @ inv(T_corrected).T @ T_earlier.T
```

which is the same as `T_earlier @ inv(T_corrected)` applied to `v_c` as a column. Let `n = ||v_e||`. The click is admitted when `abs(n - 1) < 0.12` and `loud > 11.8` and `alike > 0.4`, the gate of `lander.directions` at `snr=11.8`. The unit vector is `u_e = v_e / n`. The bearing is `lander.azel(u_e, up_earlier)[0]`. Nothing is added to it. `tables.py` `compass` adds 90° before it writes the release column `bearing`. T-2038 did not. Stage A does not read that column.

The same formula run backwards, `v_c = v_e @ inv(T_earlier).T @ T_corrected.T`, is the inverse. Both are tested on made-up matrices and on made-up vectors.

`M = T_earlier @ inv(T_corrected)` is not a rotation. Its determinant is positive on `2022` and negative on `2023` and on `2024`, so the map itself contains a reflection on the two later deployments. The reflection is the determinant of the two committed matrices. It is not chosen, and it is not fitted. Replacing `M` by the nearest rotation, which is what `check.py turned` does before it compares shapes, would not be the array T-2038 used. `check.py clicks` applies the earlier `T` to the delays. This is that, with the delays recovered from `v_c`.

On 1,000 made-up unit directions drawn before any bout, the angle between the exact earlier direction and the direction from `v` rounded to three decimals had median 0.022°, 0.021° and 0.019° on the three deployments, and maximum 0.048°, 0.080° and 0.082°. A click within 0.0005 of the norm gate can change sides because of that rounding. `loud` is stored to 0.1 and `alike` and `low` to 0.01, so a click that sat just above `11.8`, `0.4` or `0.55` can fall just on the wrong side of a strict `>`. The gates stay strict. The loss counts below are where that would show. They are not a reason to move a gate.

**Stage B** uses the corrected directions of the same clicks. Admit on `||v_c||` with the same two inequalities on `loud` and `alike`. The bearing is `lander.azel(u_c, up_corrected)[0]`, recomputed from the stored `(x, y, up)`, not the release column. The column is `compass(azel)` rounded to 0.1°, and `compass` adds 90°. The grid of `bouts` steps by 4°, and 90 is not a multiple of 4, so that column sits 2° off the grid T-2038 used. Recomputing `azel` keeps the rule. The rounding of `(x, y, up)` moves it by about 0.02°, which is finer than the 0.1° of the column.

**Recordings.** The stamp in the release is the published name without the prefix: `AMAR511` for `2022`, `AMAR700` for `2023`, `AMAR370` for `2024`. Seconds and noise come from `experiments/whale-minutes/recordings/<year>.csv.gz`. Those stamps, seconds and noise match the published recording tables on every shared row. The release omits 45, 27 and 25 stamps that the tables list. Each of them has `clicks` 0 in the whale-minutes table, and none of them holds a published bout or a published case. The program keeps them as recordings with no clicks, so the recording counts stay 3,654, 3,030 and 2,695. A stamp in the release that is not in the table stops the run.

Echoes are not removed. `slow.py` does not remove them. The program prints how many admitted clicks have `echo` true. That number is not a screen. Known faults that are not a screen here: `lander-mirrored` (the reflection is already inside `M`, and stage B uses the measured arms, which are the mirrored ones), `lander-leaning` (the 6.1° on `2023` is the corrected vertical), `lander-upside-down` (none of these three), `lander-lifted-2025` (the same recordings are in the published tables and in the release; dropping the hours after 12 April 2025 would no longer be T-2038's set), `lander-slow-not-2038` (this page does not read the folder `slow`), `lander-lost-slow-clicks` (the half second is already in the sound, as T-2038 said). `lander-slow-sounder` and `lander-slow-8khz` are other deployments.

## The rules of slow.py

Taken from [`experiments/slow-listeners/slow.py`](../slow-listeners/slow.py). The program calls `bouts`, `listeners`, `pace`, `beginnings`, `exposures`, `answers`, `interval` and `score`. It does not reimplement them. Constants: `BIN = 5` seconds, `AWAY = 15` degrees, `WINDOW = 60` seconds, `QUIET = 90` seconds, `MARGIN = 0.04`. `turn(x) = (x + 180) % 360 - 180`.

**Admission**, before `bouts`. Stage A uses `v_e` and stage B uses `v_c`, as above. Fewer than 5 admitted clicks: no bout, no listener, whale count 0, as `recording` returns when `len(d) < 5`.

**Bouts**, `bouts(t, az, loud, low)`. For each grid bearing `g` in `arange(-180, 180, 4)`:

- Keep clicks with `abs(turn(az - g)) < 6`. Skip `g` if fewer than 5.
- Clicks less than 0.7 s apart are one event. The event keeps the loudest click. It has a start, an end, a loudness, a `low` and a bearing.
- An event is kept when its duration is under 0.6 s, the gap from the previous event's end is over 2.5 s (the first gap counts as 99), the gap to the next event's start is over 2.5 s, `low > 0.55`, and the event bearing is within 4° of `g`.
- The starts of the kept events, in pieces cut where two starts are more than 20 s apart. A piece needs at least 5.
- Of the gaps in the piece, those strictly between 3.5 s and 9 s, as logarithms. Need at least 4, and at least half of the gaps.
- Scatter: each logarithm minus the median of itself and up to two neighbours on either side, values clipped at 0.4 in absolute value, then the root of the mean square. The usual gap is the exponential of the median of those logarithms.
- The bearing of the piece is `turn(g + median(turn(event bearing - g)))`.
- Sort pieces by scatter above 0.12, then by more clicks first. Keep a piece when no kept piece lies within 10° and overlaps it in time, with 20 s of slack at each end (`begin < other end + 20` and `other begin < end + 20`).
- Then keep the piece only when its scatter is under 0.12 and its usual gap is strictly between 4.3 s and 8 s.

**Listeners**, `listeners(t, az, callers)`, callers being the bearings of the kept bouts.

- Drop a click unless `abs(turn(az - b)) > 15` for every caller. Equality drops the click.
- On a grid of 1° from −180 to 180, count clicks within 6°. While the maximum is at least 30, take that centre, take the click times within 6° of it, and keep the centre when at least 20 intervals are strictly between 0.25 s and 1.6 s. Then zero every grid point within 13° of the centre.

The centre is not tested against 15° a second time. A centre can sit nearer than 15° to a caller, because only the clicks were screened. That is the function as written.

The whale count of a recording, for the hours line that `score` prints and that does not decide, is `len(listeners(t, az, []))`.

**Beginnings**, `beginnings`. Bouts in order of `begin`. A bout is a beginning when its begin is more than 90 s after the previous bout's begin and at least 60 s from both ends of the recording. The previous begin is updated even when the bout was not a beginning.

**Criterion 1**, `exposures` with `who="listener"` and `interval`. For each beginning, step `i = int(round(begin / 5))` (Python 3 `round`, halves to even) and `k = 12`. A listener's bins are the histogram of its click times on `arange(0, seconds + 5, 5)`. A bin is on when it holds at least 2 clicks. The change is the mean of the 12 bins after `i` minus the mean of the 12 bins before `i`. The score is the mean of those changes. The 95% interval draws whole weeks 4,000 times with `numpy.random.default_rng(0)`. The week is `minute(name) // 10080`, and `minute` is the one in `slow.py`.

They go on hunting when the whole interval lies strictly inside −0.04 and +0.04. They react when the interval leaves out 0 and the score lies outside 95% of the random moments. Otherwise the question is open. Both can be true. The words `score` prints are the verdict: `THEY GO ON HUNTING, no change of more than 0.04`, or `A REACTION`, or `open`.

**Random moments**, as `score` makes them. One generator `default_rng(1)`. Two hundred draws. Each draw places every beginning at `uniform(60, seconds - 60)` inside its own recording and takes the mean change. The line reported is the mean of those 200 means and the 2.5 and 97.5 percentiles.

**Criterion 2**, `answers`. For every bout, not only the beginnings: does another bout of the same recording lie more than 15° away, and the same for recordings whose start minute differs by 15 to 45 minutes, inclusive. The score is the share in the same recording minus the pooled share in the nearby recordings. The interval draws weeks 4,000 times with `default_rng(0)`. The words are `ANSWERED` when the lower end is above 0, `NOT ANSWERED, at most half as often again` when the upper end is under half the nearby share, and `open` otherwise.

The published verdicts, the ones stage B is held against, are in `test.txt` for 2022 with 2024 and in `development.txt` for 2023:

- 2022 with 2024: criterion 1, −0.010, interval −0.027 to +0.005, `THEY GO ON HUNTING`, 1,047 listeners at 512 beginnings, 54 weeks. Criterion 2, −0.012, interval −0.049 to +0.026, 0.132 against 0.143, `NOT ANSWERED`, 737 bouts, 63 weeks.
- 2023: criterion 1, −0.011, interval −0.031 to +0.013, `THEY GO ON HUNTING`, 559 listeners at 229 beginnings, 25 weeks. Criterion 2, +0.000, interval −0.070 to +0.067, 0.151 against 0.150, `NOT ANSWERED`, 332 bouts, 29 weeks.

`score` also prints the caller's own clicks, the 30 s and 120 s windows, listeners that clicked a quarter of the time, the louder half, the pace, and the hours after a bout. Those lines are kept, because the program calls `score`. None of them decides.

## The same case, and the floors

A published case is one listener (`who` is `listener`) at one published beginning. The beginning is computed from the published bouts by the rule above, with the published seconds.

**Same recording** means the same stamp.

**A published bout is found** when some rebuilt bout of that recording has `|begin_rebuilt - begin_published| <= 0.5` seconds and `|turn(bearing_rebuilt - bearing_published)| <= 4` degrees. Greedy one-to-one: candidate pairs sorted by `(|dt|, |d bearing|, stamp, published begin, rebuilt begin)`, and a pair taken when neither bout is already used. Four degrees is one step of the bout grid. Listeners of one recording are zeroed 13° apart, so 4° cannot join two of them; bouts that count as beginnings are 90 s apart, so 0.5 s cannot join two beginnings. The 0.5 s is there for a bout whose first click moved by less than one slow-click gap. A bout whose first click was lost, and whose begin moved by about 6 s, is not this bout.

**A published case is found** when its beginning is found, by that match, and some rebuilt listener of that recording has `|turn(bearing_rebuilt - bearing_published)| <= 4` degrees. Each published case is counted once. The listener match does not have to be one-to-one for the count: two published listeners are at least 13° apart, and 4 + 4 is less than 13, so one rebuilt listener covers at most one published listener.

**Floors, all of them required.** These are the floors T-5538 fixed and did not reach, plus the score.

- 2022 with 2024: at least 943 of 1,047 cases.
- 2023: at least 476 of 559 cases.
- The mean change on the rebuilt cases of 2022 with 2024 lies within 0.015 of −0.010. That is 1.5 points, the distance from the published −1.0 points to the nearer end of the published interval (−2.7 to +0.5).
- The mean change on the rebuilt cases of 2023 lies within 0.020 of −0.011. That is 2.0 points, the distance from the published −1.1 points to the nearer end of (−3.1 to +1.3).

The mean is the unrounded mean that `score` prints to three decimals. The comparison is to −0.010 and −0.011, the three-decimal figures in `test.txt` and `development.txt`, which are the page's −1.0 and −1.1 points.

**Bouts are reported and are not a floor.** Of the 1,069 published bouts (439 + 332 + 298), how many are found. `clicks.txt` of T-2986 found all 1,069 from the detector files with this earlier array. The release is those delays already multiplied by the corrected matrix and rounded. The case floors are what the check has to reach.

Stage A passes only when all four floors are met. Otherwise it fails, and stages B and C are not run.

### Loss counts

Printed in the same output, under a heading that they were counted with the check and do not decide it. They do not move a gate, a tolerance or the map. If a class below is empty, the line still says 0.

For each published bout that was not found, in this order, the first class that holds:

1. **No clicks in the window.** The recording has no admitted stage-A click with `second` in the closed interval `[begin - 0.3, end + 0.3]`.
2. **None within 6°.** It has an admitted click in that window, and none with `|turn(az - published bearing)| <= 6`.
3. **The screen.** It has such a click, and `bouts` still returned no row within 0.5 s and 4°.

For each published case that was not found: **beginning not found**, or **beginning found, listener not within 4°**.

## Stage B, only if stage A passed

The same program, the same clicks, the corrected directions as defined above. `score` on 2022 with 2024, and on 2023, beside the stage-A numbers and beside the published numbers, including the random moments.

**Cases in common, and the two sides.** A stage-A case and a stage-B case are the same case when they are in the same recording, their beginnings differ by at most 0.5 s, and the listener directions are within 6° after the map. The listener direction is the median of the unit vectors of the admitted clicks within 6° of the listener's centre. Map the stage-B median by `normalize(M @ u)`. The bearings are then both `azel` in the earlier frame, and the tolerance is `|turn| <= 6`. Six degrees is half of the 13° listener spacing (6 + 6 < 13) and is about the measured lean at `2023`, so the lean can move a centre by that much and it is still the same listener. Greedy one-to-one, sorted by `(|dt|, |d bearing|, stamp, begin A, begin B)`.

The score on the common cases is computed twice, once with each extraction's own click bins. The score on the earlier-only cases uses the stage-A bins. The score on the corrected-only cases uses the stage-B bins. A common case can have two different click strings: the 6° window does not take the same clicks once the vertical has moved.

**Caller direction.** Match bouts across the two extractions by recording and `|dt| <= 0.5` s only, greedy one-to-one by `|dt|`. Do not require the bearings to agree: the frames differ. For each pair, the caller direction is the median unit vector of the admitted clicks with time from `begin` to `end` and bearing within 4° of the bout. The change is the angle between the stage-A median and `normalize(M @ u_B)`. Count the pairs whose angle is over 15°, and report the median angle.

**Listeners that cross the 15° line.** For a listener, the separation in its own frame is the smallest `|turn|` to a caller of that same extraction. By the rule it is over 15°, except for a centre that the grid placed nearer than 15° after the clicks had been screened. Crossing means the separation in its own frame and the separation of its mapped bearing to the nearest caller of the other extraction lie on opposite sides of 15°: one `> 15` and the other `<= 15`. Equality is on the near side, because the click gate is strict `>`. Count them in each direction. Also count listeners with no listener of the other extraction within 6° after the map.

### Which extraction a later page should trust

Trust the corrected directions, the stage-B extraction, when stage A has passed.

What is known without any listener outcome. T-2986 measured the arm lengths and the lean from the clicks (`place.py`), and wrote them in `recorders.csv`. The leans here are 0°, 6.1° toward 115°, and 0°. `directions.txt` then takes the nearest rotation or reflection between the two matrices and turns the verticals onto each other. After that, half of the followed clicks move by 2° in height and 1° in bearing on `2022`, by 1° and 1° on `2023`, and by 0° and 1° on `2024`. The two shapes agree once the frame is removed. The old vertical is not that measurement. It is the `up` saved with the ellipsoid fit.

The rule of 15° uses a difference of bearings. A bearing is the angle in the plane perpendicular to `up` (`lander.azel`). Adding one constant to every bearing, or replacing every bearing `b` by `c - b`, leaves every difference unchanged, so a pure rotation or a pure mirror cannot turn a caller into a listener or the reverse. A wrong vertical can. Two whales at different heights move by different amounts, and a whale near the vertical can swing by much more than the lean. The measured lean at `2023` is 6.1°, enough to carry a pair that sits a few degrees from the line across it, and not enough to carry a pair that sits tens of degrees away. `2022` and `2024` are upright in the measured table. The determinant of `M` is negative on `2023` and `2024`, so those two old frames are mirrored relative to the measured arms. That mirror does not, by itself, change who is 15° away. The vertical can. The bearings a later page should use are the ones taken with the measured vertical.

**Neither.** The answer is neither extraction when, on 2022 with 2024, the two criteria do not give one verdict on the corrected directions: one of them keeps the published verdict and the other changes. It is also neither when the median caller angle defined above is over 15°. Fifteen degrees is more than the measured lean at every one of these three deployments and more than the 1° to 2° left in `directions.txt`. A median that large would mean the two extractions are not the correction T-2986 measured, and neither listener set would be the one that measurement justifies. A failed stage A is neither as well: there is then no corrected reading from this program.

### What counts as the reading stands

On the corrected directions, on 2022 with 2024, both criteria give the same verdict they gave in `test.txt`: `THEY GO ON HUNTING, no change of more than 0.04`, and `NOT ANSWERED, at most half as often again`.

What counts against it: either verdict on 2022 with 2024 changes. A change from `THEY GO ON HUNTING` to `open` or to `A REACTION` counts, and a change from `NOT ANSWERED` to `open` or to `ANSWERED` counts.

2023 is the season the plan of T-2038 was made on. It is reported beside the test years. It decides nothing.

## Stage C, only if stage A passed

H2 of T-5134, the plane on the minute before and the last 15 s, with the p of T-5183. The program imports `Line` from [`experiments/onset-lean/lean.py`](../onset-lean/lean.py), `Table` from [`tools/onset_bench.py`](../../tools/onset_bench.py), and `p_flipped` from [`experiments/onset-flip/flip.py`](../onset-flip/flip.py). It does not reimplement them.

For one recording the listeners are the integer bin counts, one row per listener. `Table` builds the sum over listeners of the active steps. An active step has at least 2 clicks. `Line` fits, over every whole second from 60 s to `seconds - 60` s inclusive (`Table.onsets`), the change at that second against the active steps in the 12 steps before it and in the 3 steps before it. The residual of H2 is the second value of `Line.residuals` at the onset step `round(begin / 5)`. Each beginning contributes that residual and a case weight equal to the number of listeners. Weeks are summed as `by_weeks` does, in order of the week number. The score in points is `100 * sum(residuals) / sum(cases) / 12`. The p is `p_flipped` with 19,999 sets of signs from one `random.Random(0)`, set after set and week after week, the seed and the count fixed in the plan of T-5183.

Callers are not in the table. Only listeners are. Beginnings are the beginnings of that extraction.

On the stage-A cases this has to meet the published reading, which is the second check of the pipeline. The targets are the page's figures, the ones `experiments/onset-flip/output.txt` gives as −0.66 points, p = 0.2029, and −0.85 points, p = 0.1827, and which the discovery page rounds to −0.66, p = .20, and −0.85, p = .18.

- 2022 with 2024: the score within 0.10 points of −0.66, and the p within 0.02 of 0.20.
- 2023: the score within 0.10 points of −0.85, and the p within 0.02 of 0.18.

The 0.10 points is ten times the 0.01 the page prints, and it is well under the move T-5538 reported on 2023 (from −0.85 to −1.39). The 0.02 in p sits on the page's second digit and leaves p = .05 outside. If this check fails, the page says the pipeline did not reproduce H2, and a move on the stage-B cases is not attributed to the directions.

Then the same reading on the stage-B cases. The page says how much of the move from p = .18 to p = .05 on 2023 the corrected directions make, by giving the stage-A value and the stage-B value side by side. This is one reading among the four numbers of T-5538's table, on recordings whose outcome was known. Exploratory. 2023 decides nothing here either.

## What could this study detect

T-2038 planted silences (`slow.py plant`, [`experiments/slow-listeners/power.txt`](../slow-listeners/power.txt)). The discovery page states what those trials saw. One listener in ten falling silent for a minute met the rule for "they react" in 86 to 91% of trials with the cases of the test years, and in 55 to 67% with those of 2023 alone. One in twenty met it in about a third of the trials on the test years and in 13 to 25% on 2023. The same page, from the trials that start without a change already present, has one in ten called "they go on hunting" in 15 to 40% of the test-year trials and in 8 to 24% of the 2023 trials. So a study of this size speaks against a net silence of about one listener in ten or more, and it does not speak against one in twenty. Whales that stop while others begin would not show. Stage B inherits that statement only when its cases are nearly the cases those trials used. The common-case count is that comparison. A stage B that keeps only a part of the cases does not inherit the shares.

## The strongest rival explanation

A difference between the two readings, if there is one, can come from the set of moments rather than from the vertical. T-5538 found that about one published bout in seven has no row in the corrected slow tables that begins within 2 s. A different set of bouts is a different set of minutes, and the listeners in those minutes can differ even when no whale crossed the 15° line. The split into common, earlier-only and corrected-only cases is there so that a change confined to the cases that do not match is not read as the lean.

The rival that remains when the cases do match is the one the trust rule is about. A pair sitting a few degrees from 15° can cross the line because the vertical moved by up to 6.1°, while the same pair would not cross under a mirror alone. If the score moves and the crossings are few and sit near the line, the vertical is the explanation the measurement supports. If the caller angles are large, the rival is that the two programs did not hear the same clicks, and the trust rule then says neither.

A smaller rival is the rounding. The made-up directions moved by under 0.1°. That can drop a click at a gate. It cannot, by itself, rebuild the cases and still move a mean of a thousand of them by a point. The loss counts say whether the gates are where the unmatched bouts went.

## What this cannot show

- That a listener heard the slow clicks, or how far away it was. The recorder heard both.
- Anything about a whale that was silent or not hunting. The rule never includes it.
- That the corrected vertical is true up beyond what T-2986 measured, or where north is. These three deployments have no north in `recorders.csv`.
- A new test. The outcomes were published before this plan. Retesting the same recordings is a sensitivity analysis.
- Which whales stopped and which began. The score is a net over cases.
- The hours after the recorder was lifted in April 2025, as a separate question. They stay in, because they are in T-2038's tables. This page does not say they are hours on the sea floor.

## Commands

`DATA` is the folder that holds the three Parquet files. The interpreter needs numpy, pyarrow and the standard library. `slow.py` imports the array code, which imports numpy.

```sh
python3 -I -B experiments/slow-listeners-corrected/test_corrected.py
python3 -I -B experiments/slow-listeners-corrected/corrected.py check DATA experiments/slow-listeners-corrected/check.txt
python3 -I -B experiments/slow-listeners-corrected/corrected.py read DATA experiments/slow-listeners-corrected/reading.txt experiments/slow-listeners-corrected/cases.csv
python3 -I -B experiments/slow-listeners-corrected/corrected.py onset DATA experiments/slow-listeners-corrected/onset.txt
```

`check` writes `check.txt` and exits 0 whether the floors pass or fail. The file says which. `read` and `onset` exit with status 2 and write nothing when stage A has not passed. They recompute the clicks. They do not read `check.txt`.

`cases.csv` is derived. It has no click times and no source row. Columns: `recording`, `begin`, `bearing_earlier`, `bearing_corrected`, `set`. `set` is `common`, `earlier` or `corrected`. `begin` is the stage-A begin for `common` and `earlier`, and the stage-B begin for `corrected`. A bearing cell is empty when that extraction does not have the case. Both bearings are `azel` in their own frame. They are not subtracted from each other.

## Dated note, 2 January 2027

Settled while writing the program, before any bout or any listener change was computed on the release.

The program stops before it reads a click of the release unless the published tables give 591 cases at 310 beginnings from 439 bouts in 3,654 recordings on 2022, 559 cases at 229 beginnings from 332 bouts in 3,030 recordings on 2023, and 456 cases at 202 beginnings from 298 bouts in 2,695 recordings on 2024. That is 1,047 cases at 512 beginnings from 737 bouts in 6,349 recordings on 2022 with 2024. It stops if the set of stamps differs between the published recording table and `experiments/whale-minutes/recordings/<year>.csv.gz`, or if the seconds or the noise of a stamp differ. It stops if a stamp in the release is absent from that whale-minutes table. A stamp in the whale-minutes table and absent from the release is kept as a recording with no clicks.

The median of the unit vectors is the median of each component, then divided by its length. A zero length is no direction. A bout or a listener with no click in its window has no direction. It is counted apart, and it is not a change of more than 15°. The clicks in a listener's window are the clicks `listeners` keeps, `abs(turn(az - centre)) < 6`. The cross-frame match stays at `|turn| <= 6`.

The mean the floors compare is the unrounded mean from `exposures` and `interval` after the tables have been written as `slow.table` writes them and read back: begin and end to 0.01 s, bearing to 0.1°. The comparison allows an extra 1e-12 past the limit, so a mean that lands on the limit is not failed by binary rounding. The match to a published bout uses the full-precision begin and bearing from `bouts`, before that rounding. A case of an extraction, for the split and for `cases.csv`, is a listener at a beginning as `score` counts it: the begin rounded to 0.01 s, then the beginning rule on those begins. The 0.5 s comparison between the two extractions uses those begins. `cases.csv` writes that begin to four decimal places and the grid-centre bearing to one decimal place.

The caller rows passed to `score` are built as `recording` builds them. A bout with no admitted click within 6° of its bearing would make that slice raise. That caller row is left out, and the count is printed. It is not a screen.

`loud > 11.8`, `alike > 0.4` and `low > 0.55` are the comparisons `lander.directions` and `bouts` write, applied to the stored float32 values. A stored value that prints as 11.8, 0.40 or 0.55 is the float32 number just above that decimal, so the comparison admits it. The gate is not rewritten to make the printed decimal fail.

H2 uses `Line`, `Table` and `p_flipped`. It keeps recordings that have a listener, as `make_study` keeps recordings with steps, and every beginning of those recordings. The onset step is `round(begin / 5)` with `begin` read back at 0.01 s. An active step has at least 2 clicks. The listener string caps a bin at 35, and that cap does not change the active step. Weeks are `onset_bench.week`, summed by `by_weeks` in order of the week number. On the published recording names, `onset_bench.week` and `slow.minute // 10080` agree; the program stops if they do not. The program does not import `experiments/onset-single-clicks/single.py`.

## Dated note, 2 January 2027, after the runs

By the supervisor of the run. When the pull request had its number, the placeholders for the owner and the pull request near the top of this file were replaced by @lari4 and #5613. The plan as first committed is `35d379a095`.

Found afterwards, and named on the result page. The caller angle of the trust rule compares the turned-back direction of a click with its corrected direction carried through the same map. For one click those are the same vector. For a bout the median of each component is taken in each frame before one is mapped, which is not the same vector even for the same clicks, so the angle is small and not zero. It carries almost no information about the vertical, and the half of the condition for trusting neither that rests on a median angle over 15° was very unlikely ever to be met. The rule was not changed and the answer it gives was not changed. The page says what the answer rests on.

`recount.py` and `recount.txt` were added after the runs. They are a second count of the check and of the means, the H2 formula on the published tables, and a count of the bouts that only one array finds. None of it moves a floor, a band or a verdict.

## Dated note, 2 January 2027, after a review of the pull request

By the supervisor of the run. A multi-agent review (revmux: three Claude reviewers and one Codex reviewer) found one fault that touches a number, and it is named on the result page with the count under the other reading.

**A value stored on a gate.** The first dated note says that `loud > 11.8`, `alike > 0.4` and `low > 0.55` are "the comparisons `lander.directions` and `bouts` write, applied to the stored float32 values", and that a stored 11.8 is admitted for that reason. The second half does not follow from the first. The program converts the columns to float64, and the float64 of a stored float32 11.8 lies just above 11.8, so it passes. `lander.directions`, given the float32 column, compares in float32 and fails it. T-2038 compared unrounded values, which the release does not hold. So the runs of this plan are one of two readings, and neither is the gate of T-2038. 110,341 rows are stored with `loud` 11.8, 26,346 with `alike` 0.40 and 70,179 with `low` 0.55.

Nothing of the plan's runs was changed: `check.txt`, `reading.txt`, `cases.csv` and `onset.txt` are the same to the byte. Added: the command `ties` of `corrected.py`, which counts everything under both readings into `ties.txt`, and the same two readings in `recount.py`. Under the other reading the four floors still pass (977 of 1,047 and 531 of 559 cases, means −0.0088 and −0.0104), both verdicts on 2022 with 2024 are the same on either array, the corrected interval includes zero (−1.1, −2.8 to +0.3, on 1,015), and H2 on the turned-back cases is inside its band on 2022 with 2024 and outside it on 2023.

**Two rules the program copies, which the plan said it would only call.** `verdicts_of` repeats the random moments and the two verdict ladders of `slow.score`, and `beginnings_of` repeats the rule of `slow.beginnings` on beginnings rounded to 0.01 s. Both are held against the original at every run: the program stops when the recomputed verdicts differ from the words `slow.score` prints, or when its case list differs in length from `slow.exposures`.

**Changed in the program after the review, with no change of any output:** the 15° screen of a listener's clicks goes through `beyond_line`, which the tests cover; `read` and `onset` pass the real result of the check to the guard that stops them; a scorer that stops now ends the run with a message, where it used to be recorded as a failed check with a traceback. Three tests were added (17 in all).

**In the second count:** the beginning of a bout is rounded to 0.01 s before the score, as the first dated note says. Without that, one bout at 282.5008 s fell in the next 5 s step and the corrected mean of 2022 with 2024 came out as −0.015180 where the first program has −0.015336. The hashes are now checked before a row is read.

## Dated note, 2 January 2027, after the maintainer's review

By the supervisor of the run. The floor of this plan counts a published case as found when its beginning and its listener have a match in the rebuild. It does not ask that the matched bout is still a beginning of the rebuild, where the 90 s rule runs on the rebuilt bouts. The maintainer found one case where that differs: `AMAR700.20230815T124138Z`, published beginning 172.47 s, matched, and dropped in the rebuild by a bout at 112.16 s that the publication lacks. So on 2023 the check reads 547 of 559 found, and 546 of the 559 are among the 574 scored cases. On 2022 with 2024 the two counts are both 1,006. Under the other reading of a value on a gate they are 977 and 977, and 531 and 531. The floor, its result and every output of the plan's runs are unchanged. `recount.py` prints the second count, and the page gives both.
