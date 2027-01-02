# Plan: an estimate of the follower's share that does not lean on the rows being free of a follower

Written on 2 January 2027, before any program of this study and before any value of this estimate was computed. Owner @OWNER. Track T-XXXX. An audit of the next step named by [T-5622](../near-follower/README.md), which itself audited the near-companion test proposed by [T-5544](../../theories/current/true-gap.md) by @rashevskiivv for the forecast of [T-2331](../../discoveries/neighbour-forecast.md) by @abarsegov. **Exploratory.** The recordings were scored pooled in T-2331. The near subset was counted and not scored. This study scores nothing real. It can pass no check of the progress bar.

The behaviour is the **sideways speed** only. The unit of comparison is the **recording day**: one recorder, one calendar day, the `day` label `near.forecasts_of` builds (`site` plus the eight date characters of the recording name). A copied day gets a new label, as in T-5622, so the bootstrap counts it as another day.

## The question

T-2331 asked whether a hunting whale follows its companion: does the companion's course over the past minute help to forecast the whale's own course over the next minutes, beyond the whale's own past? Its rule 2 calls a whale that closes a fifth of the gap excluded when the upper end of what companions add lies below what a planted follower would add. T-5544 showed that for the sideways speed the exclusion does not stand once the measurement error is counted. T-5622 tried that rule on made-up whales whose companion is nearer than 1.2 km. Two things came out. On 22 days the rule excludes a fifth in only 88 of 400 studies where nobody follows. And the rule plants its follower on the very rows it scores, so when a fifth is already in the rows, planting a second fifth still raises the gain, and the rule calls the follower "still excluded".

T-5622 names the next step: a rule whose answer does not depend on whether a follower is already in the rows, tried on made-up whales in both worlds. This plan is that step. The estimate below is built so that a follower already in the rows moves the answer by that follower's own share, and a second share is not planted on top.

## Closest work, and what has been seen

- **T-2331**, rule 2 of [its plan](../forecast/plan.md), program [forecast.py](../forecast/forecast.py). A forecast at minute `m` is the mean of the minutes among `m-2` and `m-1` that have a value (one is enough), of the mean of `m+1` and `m+2` that have one. The companion is another whale in the same recording, at least 15 degrees away in median bearing, and the companion's past sideways speed is turned by the cosine of the bearing difference, as `forecast.py` does for `kind = "side"`. Development season 2018-2019, test seasons 2017-2018 and 2019-2020. Published test result for what another whale adds to the whale's own past, sideways speed: **+1.4% (-0.8 to +3.9)** on 3,353 forecasts and 36 days. The upper end 3.9% is F in T-5544.
- **T-5544**, [its plan](../true-gap/plan.md), "The score", step 2. One minute of sideways speed is wrong by **0.68 m/s** at 2 km (0.57 to 0.81). The product adjustment used here is that step: a follower of share `s` adds `s * (xx − Vx − xo)` to `yx` and leaves `xo` and `xx` alone. With the measured gap, a fifth of the sideways speed was no longer excluded and a tenth could have hidden.
- **T-5622**, [its plan](../near-follower/plan.md), program [near.py](../near-follower/near.py). Made-up whales on the real minutes, bearings and ranges. The course is a level per whale, a level per recording, and fresh noise each minute, with variances `WHALE = 0.136914`, `SHARED = 0.239072` and `MINUTE = 0.612632`. The error on a minute is the design of T-5544 (`minute_error` in `near.py`). A follower moves the future window by the share of the true gap (`follow` in `near.py`), not the measured one. 400 studies, bootstrap of days with `default_rng(0)` and 4,000 draws. No real outcome was scored. `near.py score` refused, because the gate was shut.

Nothing below is a value of the estimate of this study. No share `s_hat` has been computed on any rows, real or made up.

The count, the checks, the trial and the later count are the committed files. They are copied here so this plan stands beside them.

### experiments/near-follower/count.txt

```text
near-follower count
rule: mean of the companion past-minute ranges, in metres, strict
file 2017-2018 forecasts 1924 matches_forecast_py yes
file 2019-2020 forecasts 1429 matches_forecast_py yes
file 2018-2019 forecasts 1565 matches_forecast_py yes
pool test forecasts 3353
pool test cut 1200 forecasts 539 days 22 recordings 51 targets 131 companions 102 whales 183 target_minutes 427
pool test cut 1000 forecasts 341 days 21 recordings 40 targets 101 companions 77 whales 140 target_minutes 301
pool development forecasts 1565
pool development cut 1200 forecasts 213 days 16 recordings 34 targets 76 companions 55 whales 106 target_minutes 181
pool development cut 1000 forecasts 129 days 14 recordings 22 targets 46 companions 34 whales 69 target_minutes 116
```

The block above is the committed file, copied in full. The program of this study does not re-count the development season. The test totals it does check are the ones in the next paragraph.

Known test totals, from that file and from T-2331: **3,353** test forecasts on **36** days; nearer than 1.2 km, **539** forecasts on **22** days; nearer than 1 km, **341** forecasts on **21** days. If a layout of this study does not have these totals, it stops.

### experiments/near-follower/check.txt

```text
rows development match forecast.py PASS
rows test match forecast.py PASS
coefficients 0.45247611806980753 0.42115746832533579 0.19498945890572242 PASS
check 1 zero-error fifth 8.9802 tenth 4.8741 PASS
check 1 true-gap 0.679 fifth 3.0022 tenth 2.4673 PASS
check 2 world full 5.5773 short 5.5537 PASS
check 2 no-error measured 5.4067 formula 5.4067 diff 0.0000 PASS
```

### experiments/near-follower/beside.txt

```text
1. counted again: test forecasts 3353, under 1.2 km 539 on 22 days, under 1 km 341 on 21 days
2. whole test layout, 3353 forecasts on 36 days, nobody follows, error 0.68, 400 studies; 5th, 50th and 95th percentile
   what the companion adds: -1.96, 0.66, 2.93; its upper end F: 0.97, 3.53, 6.29 (T-2331 found an upper end of 3.9 on the real whales)
   planted gain of a fifth at 0.68: 0.51, 3.32, 6.45; of a tenth: -0.76, 1.97, 4.62 (T-5544 has 3.0 and 2.5 on the development season)
   a fifth still excluded in 41 of 400, a tenth in 1
3. under 1.2 km, error 0.68: studies that call a fifth still excluded, by the rule of the plan and with the gain fixed at its expected value
   22 days, expected gain 3.7123: nobody follows 95 and 149 of 400; a fifth is there 0 and 17 of 400
   44 days, expected gain 3.7123: nobody follows 234 and 230 of 400; a fifth is there 0 and 7 of 400
   88 days, expected gain 3.7123: nobody follows 384 and 335 of 400; a fifth is there 0 and 13 of 400
4. under 1.2 km, error 0.68, the random numbers of the trial: studies that call a share still excluded
   plan: gain from the rows before the follower; scored: gain from the measured rows, as near.py score would take it
   22 days, world 0.0: a tenth plan 2 scored 2; a fifth plan 88 scored 88; two fifths plan 345 scored 345; of 400
   22 days, world 0.1: a tenth plan 0 scored 0; a fifth plan 0 scored 86; two fifths plan 223 scored 312; of 400
   22 days, world 0.2: a tenth plan 0 scored 1; a fifth plan 0 scored 39; two fifths plan 37 scored 263; of 400
   22 days, world 0.4: a tenth plan 0 scored 0; a fifth plan 0 scored 4; two fifths plan 0 scored 80; of 400
   44 days, world 0.0: a tenth plan 0 scored 0; a fifth plan 253 scored 253; two fifths plan 399 scored 399; of 400
   44 days, world 0.1: a tenth plan 0 scored 2; a fifth plan 1 scored 210; two fifths plan 366 scored 392; of 400
   44 days, world 0.2: a tenth plan 0 scored 0; a fifth plan 0 scored 152; two fifths plan 132 scored 375; of 400
   44 days, world 0.4: a tenth plan 0 scored 0; a fifth plan 0 scored 14; two fifths plan 0 scored 173; of 400
   88 days, world 0.0: a tenth plan 12 scored 12; a fifth plan 393 scored 393; two fifths plan 400 scored 400; of 400
   88 days, world 0.1: a tenth plan 0 scored 14; a fifth plan 12 scored 375; two fifths plan 398 scored 400; of 400
   88 days, world 0.2: a tenth plan 0 scored 5; a fifth plan 0 scored 354; two fifths plan 324 scored 400; of 400
   88 days, world 0.4: a tenth plan 0 scored 0; a fifth plan 0 scored 100; two fifths plan 0 scored 361; of 400
```

The line that matters for this plan: from the rows a score has, a fifth that is there is called still excluded in **39** of 400 studies on 22 days, **152** on 44 and **354** on 88. Where nobody follows, the same count is 88, 253 and 393. The old rule is a statement about what a further follower would add. It is not a test of whether a follower is already there.

### experiments/near-follower/trial.txt

The trial has 72 cells. Order: copies in `1, 2, 4`, cut in `1200, 1000`, drawn error in `0.68, 0.57, 0.81`, share in `0, 0.1, 0.2, 0.4`, 400 studies, seed `20270102`. The first cell, which check 2 of this plan must reproduce, is:

```text
cut 1200 layout 1 days 22 error 0.68 world 0.0 truth 0.4875 cover 359/400
share 0.1 still 2/400 cannot 2/400 hidden 396/400
share 0.2 still 88/400 cannot 45/400 hidden 267/400
share 0.4 still 345/400 cannot 24/400 hidden 31/400
```

The gate lines at the end of the file are:

```text
GATE cut 1200 layout 1 error 0.68 null fifth still 88/400
GATE cut 1200 layout 1 error 0.68 follower fifth still 0/400
GATE open no
DAYS layout 2 days 44 null fifth still 253/400 follower fifth still 0/400 meets no
DAYS layout 4 days 88 null fifth still 393/400 follower fifth still 0/400 meets yes
```

Every other cell is in the committed file. The "still excluded" count for a fifth where nobody follows, at cut 1.2 km and drawn error 0.68, is 88, 253 and 393 on 22, 44 and 88 days. Where a fifth follows, that count as the plan of T-5622 took it (from the rows before the follower) is 0, 0 and 0. The file's other cells are the same rule at the other cuts, errors and shares. This study does not rerun that rule except for the one known-answer check below.

## The estimate

Use the weighted sums of products over the rows of a layout, exactly as `near.parts_of` forms them. The last axis is `yy, yo, yx, oo, xx, xo`: the whale's future with itself, with its own past, and with the turned companion; the own past with itself; the turned companion with itself; the own past with the turned companion. Weights are `layout["w"]`, the recording weights `make_layout` stores: each remaining recording sums to 1.

Let `vx(e)` be the nominal error variance of the turned companion's past, `near.nominal_variance(layout, e)[0]`, for a nominal error `e` in m/s at 2 km. The share estimate is

```text
s_hat(e) = (yx - xo) / (xx - vx(e) - xo)
```

A denominator that is zero or negative means the estimate is undefined.

**Why this is the share.** In `near.adjust`, a follower of share `s` changes the sums from the unfollowed rows to

```text
yx(s) = yx(0) + s * (xx - vx - xo)
```

and leaves `xo` and `xx` alone. The added term does not contain the outcome. Rearranged,

```text
s = (yx(s) - yx(0)) / (xx - vx - xo)
```

when the denominator is positive. **Assumption A**, stated in full in the next section, says that with nobody following the expected `yx` equals the expected `xo`. Then `yx(0)` can be replaced by `xo`, and the same formula reads the share off the rows whether or not the follower has already been added. One share `s` that is in the rows gives `s_hat` near `s`. It does not give `s_hat` near `0`, and it does not invite the rule to plant a further share on top.

In words: the companion's recent course is already tied to the whale's recent course by whatever the two share. Following is the extra tie to the whale's next minutes. Take the tie to the next minutes, subtract the tie to the past minutes, and divide by how much of the companion's past is real course rather than measurement error and rather than a copy of the whale's own past. That quotient is the share.

The fixed coefficients of T-2331 (`OWN`, `BOTH_OWN`, `BOTH_OTHER` in `near.py`) are not used. The estimate is not a skill in percent. It is a share of the gap.

## Assumption A and the strongest rival

**Assumption A.** In a world where nobody follows, and a whale's course and the shared course are as steady over the next minutes as over the past minute, the companion's past is tied to the whale's future exactly as it is tied to the whale's past. The expected `yx` equals the expected `xo`.

It holds in the made-up world of T-5622: one level per whale, one level per recording, fresh noise each minute, and the future window is the same kind of average as the past window. It is an assumption about real whales. If the shared course fades from one minute to the next, `yx` falls below `xo` with nobody following, and the estimate is pushed down. If something else makes the next minutes agree with the companion more than the past minutes do, the estimate is pushed up.

**Strongest rival we can build.** The shared course fades. World 3 below is that rival, on purpose. It breaks assumption A and nothing else in the drawing.

**Strongest rival a passive record cannot separate from following.** A shared cue reaches the companion first. The water, the prey or a sound changes, the companion's course shows it in this minute, and the whale's course shows it in the next minutes. Then the companion's past matches the whale's future better than it matches the whale's past, and `s_hat` rises with nobody following. Two recorded courses do not say who answered whom. This study does not build that world. An open gate would not rule it out, and neither would a later score of the real rows.

## The interval and the verdicts

A bootstrap over days, as `near._intervals` does it. For each study, form the six weighted sums on each day: `yy, yo, yx, oo, xx, xo`, by `numpy.bincount` on `layout["g"]` with `minlength` equal to the number of days, the same packing as `_intervals`. Draw days with replacement, 4,000 draws, `numpy.random.default_rng(0)`, anew inside each interval call so every cell with the same number of days uses the same day indices. `numpy.percentile` at 2.5 and 97.5, the default linear percentile, the same call `_intervals` makes.

`vx(e)` is not one of the six speed products. It is a sum over rows of `w * cos² * r2_comp / n_comp²`, times `(e / 2)²`, which is what `nominal_variance` multiplies. Those row contributions are totaled per day the same way, once, from the ranges and the weights, and summed over the drawn days. A day drawn twice brings its ranges twice. The full-layout `vx` subtracted from a resampled `xx` would subtract the measurement of days that were not drawn. On the draw of every day once, the sum equals `nominal_variance(layout, e)[0]`.

For each nominal error `e` in `0.57, 0.81`:

```text
s_hat(e) = (yx_draw - xo_draw) / (xx_draw - vx_draw(e) - xo_draw)
```

If any of the 4,000 draws has a denominator that is zero or negative, that nominal error's interval is undefined for the study. Both ends are missing together. The point estimate, used only for the means and for check 3, is the same formula on the sum of every day once. A point whose denominator is not positive is missing. The verdict does not use the point.

**Verdicts**, for an asked share `a` of `0.1`, `0.2` and `0.4`. Let the two upper limits be the 97.5 percentiles at `0.57` and at `0.81`.

- **STILL EXCLUDED** when both intervals are defined and both upper limits are below `a`.
- **COULD HAVE HIDDEN** when both intervals are defined and both upper limits are at or above `a`.
- **CANNOT TELL** otherwise: one upper limit below `a` and the other not, or either interval undefined.

An upper limit equal to `a` is not below `a`, so it is not STILL EXCLUDED. If the other upper limit is below `a`, the study is CANNOT TELL.

**FOUND**, separately, not instead of the three words above. The study is FOUND when both intervals are defined and both lower limits are above zero. A lower limit equal to zero is not above zero, so the study is not FOUND. An undefined interval is not FOUND. A study can be FOUND and also STILL EXCLUDED for a fifth: the interval can sit entirely between zero and a fifth.

The three verdict counts for one asked share sum to 400. FOUND is a fourth count on the study, not a share of those three.

## The worlds

400 studies in each cell. The made-up speeds use the layouts and the draws of `near.py`: `make_layout`, `_fill_course`, `_measured`. The real outcome arrays are not read. After `make_layout` returns, the program deletes `y`, `own` and `another` from the layout and the same three keys from each stored row, before any study is drawn and before check 1. `load_seasons`, `select` and `make_layout` do build those fields, because that is how `near.py` builds a layout. They are dropped before this study uses the layout. No call to `near.cmd_score`, `near._real_block`, or any function in `experiments/near-follower/beside.py`.

**World 1.** Nobody follows. Share `0`. `_fill_course` then `_measured` with that share.

**World 2.** A follower of a tenth, a fifth and two fifths: shares `0.1`, `0.2` and `0.4`. The same two functions. `_measured` moves the future window by the share of the true gap and leaves the past windows as measured. That is the planting this estimate is scored on. The estimate does not call `adjust` on the study's rows. `adjust` is used only in check 1, on the expected sums.

**World 3.** The shared course fades. The same as world 1, and the same as world 2 with a fifth only. The level per recording is not one draw. It is a stationary Gaussian series over the 30 minute slots of `forecast.py` (indices `0` through `29`), variance `SHARED`, correlation `phi` between minute `m` and minute `m+1`. `phi` is `0.99`, `0.95` and `0.90`.

The series replaces the one shared draw inside the loop of `_fill_course`. Every other draw stays the same kind, in the same order, from the same generator. For each study, for each copy in the layout, the generator is asked for:

1. `z_day`, normal, scale `DAY_SD` (`0.25`), one per sorted day;
2. `z_track`, normal, scale `TRACK_SD` (`0.35`), one per sorted whale;
3. the whale course `A_w`, normal, scale `sqrt(WHALE)`, one per sorted whale;
4. the series innovations, where `_fill_course` would draw one normal per recording;
5. the minute noise `ε`, normal, scale `sqrt(MINUTE)`, one per catalogue minute, in the catalogue's sorted order;
6. the raw Student-t draws with 5 degrees of freedom, in that same minute order, passed to `near.minute_error` with the same `size` factor `_fill_course` uses (`exp(z_day + z_track − SIZE_SHIFT)`).

The innovations are standard normal, one recording at a time in `b["recs"]` order (sorted), and within a recording minutes `0` through `29`. In a NumPy array of shape `(n_recordings, 30)` filled in C order, the minute index is the fast one, which is that order. The series is

```text
u[r, 0] = z[r, 0]
u[r, m] = phi * u[r, m-1] + sqrt(1 - phi²) * z[r, m]
B[r, m] = sqrt(SHARED) * u[r, m]
```

`u[r, 0]` is a standard normal, so `B` is stationary: variance `SHARED` at every minute, correlation `phi` to the power of the lag. The speed written for a catalogue minute is `A_w + B[r, minute] + ε`, the same sum `_fill_course` writes, with `B[r, minute]` in place of the constant shared level. Minutes the catalogue does not hold are not written. The correlation uses the minute index, so a gap of one missing minute is a lag of two.

This consumes `30` standard normals per recording where `_fill_course` consumes one. The minute noise and the measurement errors of a world-3 study are later draws from the trial generator. They are not the draws of the world-1 study with the same index. World 3 is not a paired copy of world 1.

World 3 is only the primary layout and the primary drawn error: nearer than 1.2 km, error `0.68`, on 22 days (one copy) and on 88 days (four copies), shares `0` and `0.2`, the three values of `phi`.

## Layouts, seeds and order

Layouts, built by `near.make_layout` from the test-season rows of `near.load_seasons` (the development file is loaded by that function and not used):

| Layout | How the rows are chosen | Copies | Days |
| --- | --- | ---: | ---: |
| Primary | `near.select` at 1,200 m | 1 | 22 |
| Primary, repeated | the same rows | 2 and 4 | 44 and 88 |
| Nearer than 1 km | `near.select` at 1,000 m | 1, 2 and 4 | 21, 42 and 84 |
| Whole test | every test-season forecast, no range cut | 1 | 36 |

`select` keeps a row when the mean range of the companion's past minutes is strictly under the cut (`past_mean_near`). The whole-test layout is every test row `load_seasons` returns, with no call to `past_mean_near`. Its forecast count must be 3,353 and its day count 36. The cut layouts must have 539 and 341 forecasts, and 22 and 21 days, before copying. A copy is a new day label and a new recording label, as `make_layout` already does. Courses and errors are drawn again for each copy. Ranges, bearings, pairs and which minutes exist are the copy's.

Drawn error on the minutes: `0.68` (primary), `0.57` and `0.81`. The verdict does not see the drawn error. It always uses the intervals at `0.57` and `0.81`.

One generator for the whole trial, `numpy.random.default_rng(20270102)`. One loop, no process pool. The order of cells, outer to inner:

1. Worlds 1 and 2 on the cuts. Copies in `1, 2, 4`. Cut in `1200, 1000`. Drawn error in `0.68, 0.57, 0.81`. Share in `0, 0.1, 0.2, 0.4`. Study in `0 .. 399`, inside `_fill_course`.
2. Worlds 1 and 2 on the whole test layout. Copies `1` only. The same errors and the same shares.
3. World 3. Copies in `1, 4` (22 days, then 88). `phi` in `0.99, 0.95, 0.90`. Share in `0, 0.2`. Drawn error `0.68` only. Cut `1200` only.

The first cell is therefore copies 1, cut 1200, error 0.68, share 0. Its `_fill_course` call is the first consumer of this generator. Check 2 calls `near.run_cell` with a fresh `default_rng(20270102)` on that same layout, so it draws the same first cell. The bootstrap inside every interval uses its own `default_rng(0)` and does not move the trial generator.

## The gate

Fixed here, and not to be moved after a count is seen. The primary cell is nearer than 1.2 km, 22 days, drawn error 0.68, worlds 1 and 2.

The gate is open when all three hold:

- a fifth (`a = 0.2`) is STILL EXCLUDED in at least **320** of the 400 studies where nobody follows;
- a fifth is STILL EXCLUDED in at most **40** of the 400 studies where a fifth follows;
- a follower is FOUND in at most **20** of the 400 studies where nobody follows.

The trial prints one line, `GATE open yes` or `GATE open no`. The same three counts on 44 days, on 88 days, and on the whole test layout (36 days, no range cut), each at drawn error 0.68, are printed beside it and decide nothing. World 3 decides nothing. It is the measure of what assumption A costs.

An open gate does not license a score of the real rows in this study. There is no score command. An open gate says a later plan could score the 539 near forecasts with this estimate. That later plan's claim would have to say what world 3 did. An exclusion leans on assumption A: a fade pushes `s_hat` down, so a fifth that is there can be called excluded. The page says, from the world-3 counts, whether FOUND leans on assumption A as well. The prediction below is that a fade makes FOUND rarer, not more common, because the estimate moves down. A cue that reaches the companion first would push the other way, and world 3 does not measure that.

## Predictions

Made before any cell is run. The standard-error figure is a guess from the constants, not a count.

**Guess of the standard error of `s_hat` on 22 days, at the drawn error 0.68.** Take the development mean cosine `0.558264` as if it were constant, so its square is `0.311659`. Give every window two minutes, and put the companion at 1 km, a round distance inside the 1.2 km cut. Then the minute's nominal variance at 1 km is `(0.68 / 2)² = 0.1156`, and a two-minute window has `0.0578`. The future-minus-past difference does not contain the whale level or the shared level, so its variance is `2 * (MINUTE / 2 + 0.0578) = 0.728232`. The turned companion's second moment is `0.311659 * (WHALE + SHARED + MINUTE / 2 + 0.0578) = 0.230659`. If the difference is independent of the companion, one row has variance `0.728232 * 0.230659 = 0.167973`. The denominator per row is `0.311659 * (WHALE + SHARED + MINUTE / 2) − 0.558264 * SHARED = 0.079180`. There are 539 forecasts and 51 recordings, about `10.57` rows in a recording. If those rows are independent and the 51 recordings are independent, the standard deviation of the numerator is `0.9003` and the denominator sums to `4.038`, so the standard error of the ratio is about **0.22**.

Overlapping windows would make this larger. A spread of cosines would make it smaller: the constant cosine is the one that maximises the standard error for this mean cosine, and a split into cosines near `+1` and `−1` could bring the guess near `0.06`. The published mean cosine is well above zero, so the steady-cosine figure is the one used here. Reaching 320 of 400, for a normal interval centred at zero, needs a standard error of about `0.07` or smaller (`0.2 / (1.96 + 0.84)`). The guess is three times that.

| Count of the gate | Predicted side | Why |
| --- | --- | --- |
| A fifth is STILL EXCLUDED in at least 320 of 400 studies where nobody follows | fails | The guess of the standard error, 0.22, puts the upper end near 0.4, and 0.2 is inside that. Only a much smaller error would clear 320. |
| A fifth is STILL EXCLUDED in at most 40 of 400 studies where a fifth follows | passes | The estimate sits on the planted fifth, so the upper end falls under that fifth only in the far tail, on the order of 10 of 400. Judging at 0.81, which subtracts more error than was drawn, pushes a positive estimate up and makes this tail smaller. |
| A follower is FOUND in at most 20 of 400 studies where nobody follows | passes | The lower end of an interval centred at zero clears zero only in the far tail, on the order of 10 of 400. This is the prediction a right-hand skew could threaten, because a small denominator stretches large positive values. |

The predicted gate line is `GATE open no`.

**World 3, direction of the bias.** At share 0, `s_hat` is negative. At a fifth, `s_hat` is below the planted fifth, by about the same shift. A fade makes `yx` smaller than `xo` and does not change the denominator's expectation by nearly as much.

The size is a guess, for two-minute windows and the steady-cosine denominator above. The past window is minutes `m−2` and `m−1`, the future is `m+1` and `m+2`. For a stationary series the ratio of the expected future-past product to the expected past-past product is `phi² * (1 + phi) / 2`. The shift in the share is that ratio minus one, times `0.133465 / 0.079180`:

| phi | Ratio of the products | Shift in the share, a guess |
| ---: | ---: | ---: |
| 0.99 | 0.975 | −0.04 |
| 0.95 | 0.880 | −0.20 |
| 0.90 | 0.770 | −0.39 |

So a mild fade should move the mean a little below zero, and below a fifth by a little. A correlation of 0.90 from one minute to the next should push a planted fifth down through zero. FOUND where nobody follows should not become more common as `phi` falls. STILL EXCLUDED where a fifth follows should become more common as `phi` falls. Those two directions are what the page will use to say whether FOUND leans on assumption A.

## Checks

`share.py check` runs these and writes `check.txt`. Each line ends with `PASS` or `FAIL`. `share.py trial` runs them again first. If any line of check 1, check 2 or the row totals fails, the trial prints `trial refused: a check fails`, writes no `trial.txt`, and exits with status 1. Check 3 runs after the cells. It is printed in `trial.txt` with `PASS` or `FAIL` and does not stop the page. A failed check is not replaced and not relaxed.

**Row totals**, before check 1. Primary cut 539 forecasts and 22 days. The 1 km cut 341 forecasts and 21 days. The whole test layout 3,353 forecasts and 36 days. After copying, the day counts are 44, 88, 42 and 84. A mismatch is `FAIL`.

**Check 1. Expected products.** On the primary layout only, at each drawn error `0.68`, `0.57` and `0.81`, and at each share `0`, `0.1`, `0.2` and `0.4`. Form the six expected sums as `near.expected_parts` does. That function returns only the skill, so the lines are copied, with this origin: `experiments/near-follower/near.py`, `expected_parts`. Names `sa`, `sb`, `se` are `WHALE`, `SHARED`, `MINUTE`.

```python
scale = (wrong / 2.0) ** 2
cos = layout["cos"]
v_own = scale * layout["r2_own"] / layout["n_own"] ** 2
v_comp = scale * layout["r2_comp"] / layout["n_comp"] ** 2
v_y = scale * layout["r2_fut"] / layout["n_fut"] ** 2
w = layout["w"]
yy = np.sum(w * (sa + sb + se / layout["n_fut"] + v_y))
yo = np.sum(w * (sa + sb))
yx = np.sum(w * (cos * sb))
oo = np.sum(w * (sa + sb + se / layout["n_own"] + v_own))
xx = np.sum(w * (cos ** 2 * (sa + sb + se / layout["n_comp"]) + cos ** 2 * v_comp))
xo = np.sum(w * (cos * sb))
vx, vo = near.nominal_variance(layout, wrong)
```

Apply `near.adjust` to `[yy, yo, yx, oo, xx, xo]` with the share and with this `vx` and `vo` (the nominal error equals the drawn one). Compute `s_hat` from the adjusted sums and the same `vx`. It must equal the share within `1e-9`. A denominator that is not positive is `FAIL`. These sums are the model's expected products. They are not a mean over drawn studies, and they are not the real speeds.

**Check 2. The import is right.** `near.run_cell(layout, 0.68, 0.0, numpy.random.default_rng(20270102))` on the primary layout. This draws made-up speeds. It does not read the real outcomes. The returned counts, the truth and the cover must be the first cell of `experiments/near-follower/trial.txt`:

| Asked share | STILL EXCLUDED | CANNOT TELL | COULD HAVE HIDDEN |
| ---: | ---: | ---: | ---: |
| 0.1 | 2 | 2 | 396 |
| 0.2 | 88 | 45 | 267 |
| 0.4 | 345 | 24 | 31 |

The truth formatted to four decimals is `0.4875`. The cover is `359` of 400. Any one of these differing is `FAIL`, and there is no trial.

**Check 3. Centred.** After the cells, on the primary cell only (1.2 km, 22 days, drawn error 0.68), for worlds 1 and 2 (shares `0`, `0.1`, `0.2`, `0.4`). The mean of the point `s_hat` at nominal error `0.68`, over the 400 studies. The standard error is the sample standard deviation (divisor `399`) divided by `sqrt(400)`. `PASS` when every study has a positive denominator and the absolute difference between the mean and the planted share is at most three of those standard errors. A missing point is `FAIL`. The line is kept either way.

**Tests in `test_share.py`**, on tiny made-up arrays, with no forecast table read. The estimate returns the planted share when the measurement error is zero and the future equals the past before the follower is added. A non-positive denominator makes the interval undefined and the verdict CANNOT TELL, and the study is not FOUND. The verdict words obey the borders above: an upper limit equal to the asked share is COULD HAVE HIDDEN, not STILL EXCLUDED; a lower limit equal to zero is not FOUND; one nominal error below the share and the other not is CANNOT TELL. The fading series, on a fixed vector of innovations, matches the recursion above, and on 8,000 series of 30 minutes its sample variance is within 5 percent of `SHARED` and its lag-1 correlation is within 0.02 of `phi`, for `phi` of 0.99, 0.95 and 0.90. The trial command refuses to run when a check line says `FAIL`, and it does not write `trial.txt`.

## What the trial prints

`check.txt`, from `share.py check` and again from `share.py trial`:

```text
rows cut 1200 forecasts 539 days 22 PASS
rows cut 1000 forecasts 341 days 21 PASS
rows cut 0 forecasts 3353 days 36 PASS
rows copies 2 cut 1200 days 44 PASS
rows copies 4 cut 1200 days 88 PASS
rows copies 2 cut 1000 days 42 PASS
rows copies 4 cut 1000 days 84 PASS
check 1 error 0.68 share 0.0 s_hat 0.000000000000 PASS
check 1 error 0.68 share 0.1 s_hat ... PASS
```

Check 1 continues through errors `0.68`, `0.57`, `0.81` and shares `0`, `0.1`, `0.2`, `0.4`, twelve lines, each with `s_hat` to twelve decimals. Then:

```text
check 2 share 0.1 still 2/400 cannot 2/400 hidden 396/400 PASS
check 2 share 0.2 still 88/400 cannot 45/400 hidden 267/400 PASS
check 2 share 0.4 still 345/400 cannot 24/400 hidden 31/400 PASS
check 2 truth 0.4875 cover 359/400 PASS
```

`trial.txt`, only if those lines all pass. One header, then one block per cell, in the loop order:

```text
follower-share trial
studies 400
seed 20270102
bootstrap seed 0 reps 4000
order copies cut wrong share, then cut 0, then fade phi copies share
cut 1200 copies 1 days 22 error 0.68 world 0.0 undefined 0/400 points_missing 0/400 found 0/400 mean_drawn +0.0000 mean_0.57 +0.0000 mean_0.81 +0.0000
share 0.1 still 0/400 cannot 0/400 hidden 0/400
share 0.2 still 0/400 cannot 0/400 hidden 0/400
share 0.4 still 0/400 cannot 0/400 hidden 0/400
```

`undefined` is the number of studies with either nominal interval missing. `points_missing` is the number whose point denominator at that nominal error is not positive; the mean on that error skips them. `mean_drawn` uses the nominal error equal to the drawn one. `found` is the FOUND count. The three `share` lines are the verdicts. A world-3 block starts with `fade phi 0.99` in place of `cut`, and still carries `cut 1200`.

After the cells:

```text
check 3 world 0.0 mean +0.000000 sd 0.000000 se 0.000000 off 0.000000 PASS
check 3 world 0.1 ...
check 3 world 0.2 ...
check 3 world 0.4 ...
GATE cut 1200 copies 1 error 0.68 null fifth still 0/400 follower fifth still 0/400 null found 0/400
GATE open no
DAYS copies 2 days 44 error 0.68 null fifth still 0/400 follower fifth still 0/400 null found 0/400 decides nothing
DAYS copies 4 days 88 error 0.68 null fifth still 0/400 follower fifth still 0/400 null found 0/400 decides nothing
DAYS cut 0 days 36 error 0.68 null fifth still 0/400 follower fifth still 0/400 null found 0/400 decides nothing
FADE phi 0.99 days 22 null fifth still 0/400 follower fifth still 0/400 null found 0/400 mean_null +0.0000 mean_fifth +0.0000
```

The `FADE` lines cover `phi` in `0.99, 0.95, 0.90` and days 22 then 88. `mean_null` and `mean_fifth` are `mean_drawn` from those cells. The zeros in the templates above are the shape, not a prediction of the printed counts. The gate uses the three primary counts only.

## What the trial cannot show

It cannot show what real whales do. Every speed in the trial is made up. The real rows are used only to say which minutes, ranges, bearings and days exist.

It cannot separate following from a cue that reaches the companion first. World 3 is the opposite failure, a course that fades, not a cue that leads.

It cannot say how fast a real shared course fades. The three values of `phi` are a ruler for assumption A, not a measurement.

A shut gate says these 22 days cannot support the three inequalities. It does not say whether whales follow. An open gate would say only that a later plan to score the 539 forecasts could be written, and that the claim in that plan leans on assumption A for an exclusion.

Copied days are the same geometry again, not new days. The 1 km cut decides nothing. The whole test layout decides nothing. "Excluded" would mean an average share, over these forecasts, for the next two minutes of sideways speed. It would not be a turn in one minute, and it would not mean one whale heard the other. Two whales each 1.2 km from the recorder are not known to be near each other: the cut is the companion's range from the recorder.

The made-up speeds are independent of the kept bearings, as in T-5622. The course variances were fitted there to the development season's turned product, not to the near subset.

## Commands

From the repository root. One process. No network and no package install. The program reads the committed forecast tables through `near.py`, which reads `forecast.py`. It reads no sound and no click list.

```sh
python3 -I -B experiments/follower-share/share.py check
python3 -I -B experiments/follower-share/share.py trial
python3 -I -B experiments/follower-share/test_share.py
```

`check` writes `experiments/follower-share/check.txt`. `trial` writes `check.txt` again and, only if every check line passes, `trial.txt`. The tests use made-up arrays and do not read the gzip tables.

## Dated notes

Nothing in the method above is changed. Two output details, settled on 2 January 2027 while coding, before any cell of the trial was run.

The cell line has one `points_missing`. It is the number of studies whose point denominator is not positive at the drawn error, the error of `mean_drawn` and of check 3. `mean_0.57` and `mean_0.81` each leave out studies that are missing at that error. A study missing only at 0.57 or at 0.81 is not counted in `points_missing`.

The `FADE` lines follow the cell order. Copies are outer, so the three values of `phi` on 22 days come first, then the three on 88 days.

The copy lines in `check.txt` pass only when the day count matches and the number of forecast rows is the one-copy count times the number of copies. The printed words name the days, as above.

Note of 2 January 2027, after the run, by the supervisor. The estimate, the interval, the verdicts, the worlds and the gate of this plan were fixed by the brief the plan was written from; the predictions and the check details are the plan's own. Every command was run again with the same `check.txt` and `trial.txt` to the byte. `recount.py` and `recount.txt` were added after the trial was read. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5636 and T-5636; the header of this plan keeps its placeholders.

Note of 2 January 2027, after a review of the pull request, by the supervisor. Nothing in the method or the program changed, and `check.txt` and `trial.txt` are as they were. Three tests were added to `test_share.py`, because the old ones did not reach the code the trial runs: `summarize`, which counts the verdicts of the trial, is now tested at the borders and against `verdict_of` and `is_found` study by study; a study with one redraw of days without a positive gap, and a point of its own, must have no interval; and the interval is compared with a plain loop on a layout where the error variance is not zero. A version of the program with any of four planted faults (any redraw in place of every redraw, the error variance left out of the interval, one nominal error in place of both, a lower limit of zero counted as found) fails these tests. On the page four sentences were corrected where they said more than the outputs: the lean of the estimate on 44 days, the whole-test means at a nominal error of 0.81, what was counted again, and what assumption A gives.

