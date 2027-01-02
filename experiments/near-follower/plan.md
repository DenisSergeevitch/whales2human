# Plan: could the forecast test exclude a hunting whale that follows a companion nearer than 1.2 km?

Written on 2 January 2027, before the count program, the trial and any score of the near subset. Owner @lari4. Track T-5622. An audit of one proposed next test of [T-2331](../../discoveries/neighbour-forecast.md) by @abarsegov and of [T-5544](../../theories/current/true-gap.md) by @rashevskiivv. **Exploratory.** The near subset has never been scored, but its recordings were scored pooled in T-2331, and the subset was proposed after T-5544 saw where the error of the bearing is small. This is a planned reading of a subset of recordings used before. It is not new whales, and it can pass no check of the progress bar.

The behaviour is the **sideways speed** only. The question is whether the test of T-2331, asked only of this subset and with the error of T-5544 put in, can exclude a whale that closes a fifth of the true gap, and whether it would wrongly exclude one that is there.

## The question

T-2331 asks what the clicks of one hunting whale tell about the next two minutes of another, beside that whale's own last two minutes. Its rule 2 calls a whale that closes a fifth of the gap *excluded* when the upper end of what real companions add lies below what a planted follower would add. T-5544 found that the planted follower had followed the measured value, errors included. With the error two recorders 281 m apart give, a follower of a tenth of the gap in sideways speed could have hidden, and for a fifth the test cannot tell.

The last section of that page, "Next test", asks for whales whose companion is nearer than 1.2 km, where the same bearing error is 0.4 m/s. It says the test seasons hold 539 such forecasts on 22 days, 341 of them nearer than 1 km, and that those were counted and not scored. This plan is the trial on made-up whales that the page asks for first. The score of the real subset is stage C, and only if the gate below opens.

## Closest work, and what is shared with it

- **T-2331**, rule 2 of [its plan](../forecast/plan.md). Program [forecast.py](../forecast/forecast.py). Development season 2018-2019, test seasons 2017-2018 and 2019-2020, sideways speed, whales within 3.5 km, at least 15 degrees apart. Published planted gains for the sideways speed, from [plant.txt](../forecast/corrected/plant.txt): **9.0%** for a fifth and **4.9%** for a tenth, on 1,565 forecasts and 26 days. Published test result, from [corrected/test.txt](../forecast/corrected/test.txt) and the discovery page: what another whale adds to the whale's own past is **+1.4% (-0.8 to +3.9)** on 3,353 forecasts and 36 days. The upper end **3.9%** is F in T-5544. Coefficients printed from the development season: its own **0.452**, its own and another's **0.421** and **0.195**.
- **T-5544**, [its plan](../true-gap/plan.md), "The score" and "What the test can do". One minute of sideways speed is wrong by **0.679 m/s** at 2 km (0.573 to 0.805) in [score.txt](../true-gap/score.txt); the page rounds this to **0.68 m/s (0.57 to 0.81)**. At that error a fifth of the true gap adds **3.0%** and a tenth adds **2.5%**. The design trial in [design.txt](../true-gap/design.txt) is the source of the error's heavy tails and of the way the error differs between days and tracks. Its world check in [world.txt](../true-gap/world.txt) is the known answer for the shortcut formula: full program 5.58%, shortcut 5.55%.
- **Shared recordings.** The development season and the two test seasons of T-2331. No new recording. The twelve days of the two landers are not re-measured here. The error is taken from T-5544 as published.
- **What was opened before this commit.** The pages, plans, programs and committed outputs of T-2331 and T-5544. The published development-season coefficients, planted gains and skills. The published pooled test numbers of T-2331, including the upper end 3.9%. Counts of forecasts, days, recordings, whales and ranges, by the rules in the next section, on all three seasons. On the development season only, the weighted products of the forecast windows and the mean cosine of the turn, used to fit the course below. No score, skill, correlation, mean or product of a companion's sideways speed with a whale's later sideways speed was computed on the test seasons, for the near subset or for any other new subset. The count used a minute's sideways speed only to decide that the minute has a value, which is how `forecast.py` decides that a forecast exists.

## The near subset

A forecast is one row of `forecast.py` for `kind = "side"`, bearings unrolled (`ANGLES` not set to `plain`). At minute `m` of a target whale, from the mean of the minutes among `m-2` and `m-1` that have a sideways speed (one is enough), of the mean of `m+1` and `m+2` that have one. The companion is another whale in the same recording whose median bearing over the track is at least 15 degrees from the target's, and whose own past mean at `m` exists. The companion's past is turned by the cosine of the difference between the companion's past bearing and the target's future bearing, as `forecast.py` does. One row is one companion. The files are `experiments/forecast/2017-2018.csv.gz` and `2019-2020.csv.gz` for the test, and `2018-2019.csv.gz` for the development season. The full sets are the published 3,353 test forecasts and 1,565 development forecasts. A program that does not get those two totals before the cut has the wrong forecast set and stops.

**Which range.** The companion's. The minutes are the same minutes that enter the companion's past mean. The range is the `range` column of those minutes, in metres. The forecast is nearer than 1.2 km when the arithmetic mean of those ranges is strictly under 1,200, and nearer than 1 km when the same mean is strictly under 1,000. One minute is enough, and then the mean is that minute. A minute with a sideways speed but an empty range drops the forecast from the near subset. In these three files no past minute that enters a forecast has an empty range, and no future minute of a forecast under 1.2 km has one either. If a later file has an empty range, the forecast is not near.

This is the reading that reproduces the published count. It was fixed from the counts alone, before any program of this study and before any score. The other natural readings do not:

| Reading, test seasons | Under 1.2 km | Days | Under 1 km |
| --- | ---: | ---: | ---: |
| Companion's past-minute mean, the rule above | **539** | **22** | **341** |
| Companion's range at minute m | 412 | 20 | 265 |
| Maximum of the companion's past ranges | 518 | 22 | 332 |
| Minimum of the companion's past ranges | 548 | 22 | 363 |
| Target's past-minute mean | 524 | 22 | 319 |
| Both whales' past-minute means under the cut | 191 | 14 | 95 |
| Distance between the two whales at minute m | 434 | 21 | 249 |
| Distance between the mean past positions | 565 | 27 | 350 |

The distance is the horizontal distance from the two ranges and the two bearings. It is not used. The 1 km rows of the chosen rule are a subset of the 1.2 km rows, as "341 of them" requires.

**Known answer, test seasons.** Under 1.2 km: **539 forecasts, 22 days, 51 recordings, 131 target whales, 102 companion whales, 183 whales in either role, 427 target-minutes.** Under 1 km: **341 forecasts, 21 days, 40 recordings, 101 target whales, 77 companions, 140 whales, 301 target-minutes.** Of the 539, 396 are in 2017-2018 and 143 in 2019-2020.

**Development season, same rule, not a published target.** Under 1.2 km: 213 forecasts, 16 days, 34 recordings, 76 targets, 55 companions, 106 whales, 181 target-minutes. Under 1 km: 129 forecasts, 14 days, 22 recordings, 46 targets, 34 companions, 69 whales, 116 target-minutes.

A day is a day of one recorder, `site` plus the eight date characters of the recording name, as `forecast.py`. A recording is the `recording` field. A whale is the pair (recording, whale id). The program prints all of these. If the test-season 539, 22 or 341 disagrees, stop. Do not pick another reading after that.

## What is scored

The quantity is rule 2 of T-2331: what the companion adds to the whale's own past, in percent of the squared error of naming zero. Sideways speed is not centred by the usual value at the place (`forecast.py` centres only depth and pace), so naming the usual is naming zero.

Coefficients, fixed, from the development-season fit of `forecast.py` (recording weights, no intercept), not from the three-decimal print:

- own past: `0.45247611806980753`
- own past and companion together: `0.4211574683253358` and `0.19498945890572242`

The check recomputes the fit and requires these values within `1e-12`. The trial and the score use the literals above, not a fresh fit, so a reader with this text does not have to refit.

Weights, on whatever subset is scored. The share of a row stays the share `forecast.py` gave it in the full forecast: one over the number of companions at that target minute before the range cut. `forecast.weights` is then applied to the rows that remain, so each recording that still has a row sums to 1. Days are drawn whole, 4,000 times, seed 0, the 2.5 and 97.5 percentiles, as `forecast.skill`. The upper end F is the 97.5 percentile. Days are sorted by `numpy.unique`, as there.

## Stage A — the count

`near.py count` prints the totals above for both cuts and both the test pool and the development season, plus the full forecast totals 3,353 and 1,565. No sideways-speed value is summed, multiplied or correlated. The command reads the three gzip tables and `forecast.py`.

## Stage B — the trial on made-up whales

### The true course

Fitted on the development season only, on the 1,565 sideways forecasts, with the recording weights. Let `O` be the target's past window, `Y` its future window, `P` the companion's raw past window, and `cos` the turn. The weighted second moments are `sum(w·O·Y)/sum(w) = 0.375987`, `sum(w·O·O)/sum(w) = 0.830954`, `sum(w·O·turned)/sum(w) = 0.133465`, the weighted mean of `cos` is `0.558264`, and the weighted mean of `1/n` over the target's past minutes is `0.742643`.

The true sideways speed of whale `w` in recording `r` at a minute that has a value is

```
S = A_w + B_r + ε
```

with `A_w`, `B_r` and `ε` independent and normal, means zero, variances

- whale course `A_w`: **0.136914**
- shared recording level `B_r`: **0.239072**
- minute noise `ε`: **0.612632**

`B` is `0.133465 / 0.558264`, so that after the real turn the expected product of the own past and the turned companion equals the development product. `A` is `0.375987 − B`, so the future window follows the own past with coefficient `0.375987 / 0.830954 = 0.452476`. The minute variance is the residual of `O` after that, divided by the mean of `1/n`. The program uses these three decimals-to-six literals, not a fresh division.

`A_w` is one draw per whale and `B_r` one draw per recording, both constant across minutes. That is the whole course. Companions are alike because they share `B_r`, without either following the other. The likeness that was matched is the one the forecast sees after the turn. The raw same-minute correlation implied by these variances is about 0.24, against about 0.11 measured on all development pairs. The real tables' turn is not independent of the real speeds, because both come from the same bearings. Made-up speeds are independent of the kept bearings, so the raw correlation and the turned product cannot be matched together. The turned product is the one the score multiplies. Matching it keeps the development coefficients from being far too large for the made-up world. Predicted consequences, not targets: the optimal no-intercept coefficients on this model are about 0.43 and 0.15, against the fitted 0.421 and 0.195, and the future-window second moment is a little higher than the development 0.819.

### The error on each minute

Copied from the design loop of [score.py](../true-gap/score.py) (`size` and the Student draw in `design`). One whale, not the difference of two landers. For a minute at range `R` metres, with `wrong` the error at 2 km in m/s,

```
e = (wrong / 2) * (R / 1000) * size * t / sqrt(5/3)
```

`t` is Student's t with 5 degrees of freedom, divided by `sqrt(5/3)` so its variance is 1, independent across whales and minutes. `size = exp(z_day + z_track − 0.25² − 0.35²)`, with `z_day` normal, standard deviation 0.25, one per recorder-day, and `z_track` normal, standard deviation 0.35, one per whale. The two subtractions make `E[size²] = 1`, as in that program, so the mean square stays the nominal one. Days and tracks differ in how good they are. The innovations stay independent between whales.

`wrong` is **0.68**, **0.57** or **0.81**, the page's rounding of the found error and of its two ends. The nominal variance of one minute at 1 km is `(wrong / 2)²`. It grows with the squared range. A past or future window of `n` minutes has error variance the sum of the minute variances over `n²`. The turned companion window is multiplied by `cos²` as well, which is T-5544's `rx`.

The verdict does not re-estimate this error from made-up second landers. T-5544 already published it. The design trial's tails and day and track factors are copied onto the minutes. The three numbers the rule uses stay 0.57, 0.68 and 0.81.

### Worlds

The real recordings, days, pairs, minutes that hold a value, bearings and ranges of the near subset of the **test** seasons are kept. Every sideways speed is replaced.

1. Draw the true course on the minutes that have a value, for whales that are a target or a companion in the subset.
2. The true windows `O`, `P` and `Y` are the means of those true minutes. The turned companion is `X = cos · P`, with the cosine of that forecast.
3. A follower of share `s` changes the future window only: `Y ← Y + s (X − O)`, the true gap, not the measured one. The past windows are not moved. The same target minute can be the future of several forecasts and the past of later ones; the shift is applied to the outcome row, as `forecast.py plant` does, and is not written back onto the minutes. Otherwise one minute would be moved once per companion.
4. Add the minute errors, then take the measured windows. The measured future is the mean of the true future minutes plus their errors, plus the shift `s (X − O)` if this world has a follower.

Shares: **0** (nobody follows), **0.1** (a tenth), **0.2** (a fifth), **0.4** (two fifths). At least **400** studies in each world, at each error, at each cut, at each layout below. The program uses 400.

### What one study computes

On the measured windows, with the fixed coefficients and the weights above: the added skill, its day-bootstrap interval, and F, the upper end.

The planted gain uses the product adjustments of T-5544 step 2, on the **unfollowed** measured products of that study (keep a copy of the windows from before the shift). `Vx` and `Vo` are the weighted sums of the nominal window error variances at the `wrong` being tested, not the realised heavy-tail draws. With `s` the share and the products the weighted sums:

- `x·y` becomes `xy + s (xx − Vx − xo)`
- `o·y` becomes `oy + s (xo − oo + Vo)`
- `y·y` becomes `yy + s² (xx − Vx + oo − Vo − 2 xo) + 2 s (xy − oy)`

The planted gain is the added skill of the fixed coefficients on these adjusted products. It is not the week-by-week refit. The refit is what produces 9.0, 4.9, 3.0 and 2.5 on the development season, and check 1 uses it there. The test, and so this trial, applies one pair of coefficients. The gain the rule compares with F has to be that same skill.

The rule of T-5544 step 3, for a tenth, a fifth, and also for two fifths. Let `G(s, wrong)` be the planted gain. The upper end of the error is 0.81 and the lower end is 0.57, because the gain falls as the error grows.

- **STILL EXCLUDED** if `G(s, 0.81) > F`
- **COULD HAVE HIDDEN** if `G(s, 0.57) ≤ F`
- **CANNOT TELL** otherwise

The same three errors are used whichever `wrong` was drawn into the minutes. The drawn `wrong` is the truth of that study. The rule does not see it.

**Truth, for the coverage line.** The added skill computed from the expected products of the model on this layout, at this share and this drawn `wrong`, with the fixed coefficients. Means are zero, so for each row the expected unfollowed products are `E[O Y] = 0.136914 + 0.239072`, `E[O X] = cos · 0.239072`, `E[Y X] = cos · 0.239072`, `E[O²] = 0.136914 + 0.239072 + 0.612632 / n_own + v_own`, and the same way for `X²` and `Y²`, with `v` the nominal measurement variance of that window. Weight them, then apply the product adjustment for the share. The truth is that skill. It is fixed by the layout and the constants, before the studies are drawn. An interval holds it when the 2.5 percentile is at or below it and the 97.5 percentile is at or above it.

### Layouts

The real near subset, then the same days copied twice and four times. A copy has its own day labels and recording labels, so the bootstrap sees 22, 44 or 88 recorder-days at the 1.2 km cut (21, 42 or 84 at 1 km). Courses and errors are drawn again for each copy. Ranges, bearings, pairs and which minutes exist are the copy's, unchanged. This is more days of the same kind, not new geometry.

### Seeds and loop order

One `numpy` generator, `default_rng(20270102)`. Loops, outer to inner: layout in `1, 2, 4`; cut in `1200, 1000`; `wrong` in `0.68, 0.57, 0.81`; share in `0, 0.1, 0.2, 0.4`; study in `0 .. 399`. Inside a study, for each copy in order, draws are standard normal unless said otherwise, in this order: `z_day` by sorted day label, `z_track` by sorted `(recording, whale id as int)`, `A_w` in that whale order, `B_r` by sorted recording, `ε` by sorted `(recording, whale id, minute)`, then `t` in that same minute order. The bootstrap inside every study is a separate `default_rng(0)`, 4,000 draws, as `forecast.py`.

### Known-answer checks, before any study is counted

`near.py check` runs these. Any failure prints `FAIL` and exits non-zero. The trial is not run.

1. **Development season, no range cut.** The week-refit formula of T-5544, copied from `Gain.__call__` in `score.py` (each week scored with the coefficients of the other weeks, week label `name` plus `hour // 168`). At zero error the fifth prints **9.0** and the tenth **4.9**. At `wrong = 0.679`, the figure in `score.txt` (so `V = (0.679 / 2)²` per km², and the companion variance multiplied by the squared cosine and the squared ranges, as `score.py` does), the fifth prints **3.0** and the tenth **2.5**. Passing means those four numbers formatted to one decimal equal those strings. The same command checks that `forecast.fit` on the development season returns the three literal coefficients within `1e-12`.
2. **Made-up follower, no error, and the published world line.**
   - Copy of `world()` in `score.py` for the sideways speed only: 200 studies, `default_rng(3)`, `V` equal to half the critical squared error at which a fifth falls to 3.9, the same normal draws (`0.8`, `0.3`, `0.4`, `0.1` times the weighted root-mean-square of the companion). The mean of the refit full program and the mean of the refit shortcut, formatted to two decimals, are **5.58** and **5.55**. Tolerance: each within 0.05 of those two numbers. This is with their error, as published. It checks that the copied refit matches.
   - The gain this trial actually uses, on the same development rows, 200 studies, `default_rng(11)`, no measurement error, share 0.2. True windows are drawn as in that `world()` (the three normal lines, no error added). The mean of the fixed-coefficient skill on the followed outcomes and the mean of the fixed-coefficient formula on the unfollowed products differ by **at most 0.20** percentage points.

### What the trial prints

For every layout, cut, drawn error and world: among the 400 studies, how many call a tenth STILL EXCLUDED, how many call a fifth STILL EXCLUDED, and, in a follower world, how many call that world's own share STILL EXCLUDED. Also the three-way split of that own-share verdict (still excluded, cannot tell, could have hidden), and how many intervals hold the truth. Counts over 400, not rounded percents.

### The gate

Fixed here, before the trial. Stage C runs only if both of these hold on the **1.2 km** cut, layout **1**, drawn error **0.68**:

- where nobody follows, a fifth is STILL EXCLUDED in **at least 320 of 400** studies (80%)
- where every whale closes a fifth, a fifth is STILL EXCLUDED in **at most 40 of 400** studies (10%)

`trial.txt` ends with `GATE open yes` or `GATE open no`. The gate is not moved after the trial. The twice and four-times layouts are not a second gate. They answer how many days of this kind would meet the same two inequalities. If even 88 days do not, the page says the test needs more than that, and the alternative on the T-5544 page stands: tags with a compass on two whales that hunt together. A shut gate is a result about the test, not about whales.

## Stage C — the score, once, only if the gate opens

`near.py score` reads `trial.txt`. If the gate line is not `GATE open yes`, it prints `score refused: the gate is shut` and exits with status 2. It writes nothing.

If the gate is open, score the real near subset of the test seasons once, sideways speed only, at 1.2 km, and print the 1 km cut beside it. Coefficients, weights, days and the rule are those above. The planted gain uses the real measured products as the unfollowed products (nobody is planted on the real rows) and the nominal errors 0.57, 0.68 and 0.81. F is the upper end of what the companion adds on the real rows. The rule then says STILL EXCLUDED, CANNOT TELL or COULD HAVE HIDDEN for a tenth and for a fifth. The 1 km lines are printed and decide nothing. Keep the first output.

**Expected direction.** On the full test, T-2331's upper end is 3.9%, and T-5544's true-gap fifth at 0.68 m/s adds 3.0%, which cannot tell, while a tenth at 2.5% could have hidden. At 1.2 km the minute error is about 0.4 m/s. On the full development layout the design trial of T-5544, at an error of 0.4 m/s, called a fifth still excluded in 82% of studies and a tenth in 10%. This subset is 539 forecasts on 22 days, a thin piece of the 3,353. The interval should be wide. If the gate has opened, a fifth is expected to be STILL EXCLUDED or CANNOT TELL, and a tenth CANNOT TELL or COULD HAVE HIDDEN. A large added skill is not expected.

**What would count against that.** A fifth called COULD HAVE HIDDEN: the upper end would then lie above the planted gain even at the small error 0.57, so near companions would add more than a whale that closes a fifth of the true gap. Or an upper end below zero, which the full test did not show.

## Strongest rival

Shared prey, water or a current makes two near whales' sideways speeds alike, and the forecast reads the likeness as following. The made-up world in which nobody follows already shares a recording-level course of variance 0.239072, fitted to the development turned product. The trial's wrong-exclusion count is how often the rule says STILL EXCLUDED when the follower is real. The other rival that would make the trial too kind to the test is an error larger, on these near whales, than the 0.81 m/s end. The trial is reported at 0.81 as well as at 0.68. The two landers stood 281 m apart and heard whales at a mix of ranges. Their error, scaled by range, is the one used here. It is not re-measured on the near subset.

## What could this study detect

From the design alone. On 539 forecasts and 22 recorder-days, with a minute wrong by 0.68 m/s at 2 km and by about 0.4 m/s at 1.2 km, the trial asks whether the rule can exclude a whale that closes a fifth of the true gap in sideways speed, and whether a tenth is already out of reach. "Excluded" means an average tendency, over these forecasts, for the next two minutes of sideways speed to move toward the companion's last two, seen from one recorder, beside the whale's own last two. It is not a turn in one minute and not a claim that one whale heard the other. Two whales each 1.2 km from the recorder are not known to be near each other: the cut is the companion's range, and the distance between the whales is a different number, counted above and not used. Shared prey or water can make companions alike without following; the world with share 0 draws a shared level on the recording so that likeness is present, at the size of the development turned product. A shut gate says the test on this many days cannot separate those worlds. It does not say whether whales follow.

## Commands

From the repository root, with the project's Python 3.13. No network, no package install, one process.

```sh
python3 -I -B experiments/near-follower/near.py count
python3 -I -B experiments/near-follower/near.py check
python3 -I -B experiments/near-follower/near.py trial
python3 -I -B experiments/near-follower/near.py score
python3 -I -B experiments/near-follower/test_near.py
```

`count` writes `experiments/near-follower/count.txt`. `check` writes `check.txt`. `trial` writes `trial.txt`. `score` writes `score.txt` only when the gate is open. Tests use made-up numbers and do not read the gzip tables.

Sources: SADEON, the ADEON bottom-lander archive, University of New Hampshire, JASCO Applied Sciences and NOAA, as used by T-2331 and T-5544. Click lists and minute tables by @lemonleks. Forecasts by @abarsegov. This study reads only the committed forecast tables and the programs next to them.

## Dated note, 2 January 2027, after the trial

By the supervisor of the run. When the pull request had its number, the placeholders for the owner, the pull request and the track in this file were replaced by @lari4, #5622 and T-5622. Nothing else above this note was changed after the first commit, `224d833a5b`.

Before the program was committed, one cell of the trial (22 days, 1.2 km, error 0.68, nobody follows) was run once with seed 1 to time it, and it printed its count for a fifth. The gate was already committed and no line of the program changed after it. The committed trial uses the seed of this plan.

`beside.py` and `beside.txt` were added after the trial: the count made again by separate code, the machinery on the whole test layout beside the published numbers, and the trial with the planted gain fixed at its expected value. None of it moves the gate.

## Dated note, 2 January 2027, after a review of the pull request

By the supervisor of the run. Nothing above is changed and the gate is not moved. Four things the review found, and what was done.

**The second half of the gate cannot be asked of real rows.** "What one study computes" takes the planted gain from the unfollowed measured products, the copy from before the shift. Stage C takes it from the real measured rows, which hold whatever following there is. So the count "a fifth is there, still excluded" of the trial is not the count a real score would give. `beside.py` runs the trial again on its own random numbers (`default_rng(20270102)`, every cell drawn in the order above) and takes the gain both ways. The plan's way gives `trial.txt` again. From the rows a score has, at 1.2 km and 0.68 m/s, a fifth that is there is called still excluded in 39 of 400 studies on 22 days, 152 on 44 and 354 on 88. The gate is shut under both counts, because its first half fails. The sentence that the copied layouts "answer how many days of this kind would meet the same two inequalities" holds for the plan's count only.

**Stage A says too much.** "No sideways-speed value is summed, multiplied or correlated" is not what `count` does. It builds the forecast rows with the windows of `forecast.py`, which are means of the real speeds, multiplies the companion's value by the cosine, and compares the rows one by one with `forecast.cases`. `check`, `trial` and `beside.py` build the same rows. No product of a companion's value with a whale's later value, no skill, no correlation and no mean over forecasts is computed or printed by any command but `score`.

**The error formula reads twice divided.** In "The error on each minute" the formula divides `t` by `sqrt(5/3)` and the next sentence calls `t` already divided. The program divides once: the draw is Student's t with 5 degrees of freedom and `minute_error` divides it by `sqrt(5/3)`, as `score.py` does.

**Stops the plan asked for.** `trial` and `score` now make the count and the checks again before anything else and refuse to run if one fails; before, only `count` and `check` did. `score` opens only on a file with exactly one gate line, `GATE open yes`. `expected_parts` can subtract another error than the one drawn, for `beside.py`. Three names that nothing read were removed. Two tests were added, one of them that the made-up follower closes the true gap and not the measured one. `count.txt`, `check.txt` and `trial.txt` come out the same to the byte.

Two fifths is not in the gate. Where nobody follows it is called still excluded in 345 of 400 studies on the 22 days. From the rows a score has, two fifths that are there are called excluded in 80 of 400.

## Dated note, 2 January 2027, rules the text left open

By the supervisor, after a second program was written from this plan with `near.py` closed ([T-5641](../near-follower-second/README.md), [#5641](https://github.com/DenisSergeevitch/whales2human/pull/5641)). It reached the counts of forecasts and every truth of this trial to the printed digit. Its verdict and coverage counts come from its own random numbers and agree within a band fixed in advance, max(4, 3.3 standard errors); about half of them are not the same integer. It had to try more than one reading of the passages behind items 1, 2 and 4 below, and item 3 made no difference to the rows. What the program of this plan does, so that the next reader need not try:

1. **Which minute is a forecast.** A forecast is made at every minute `m` of the 30 for which the whale has at least one minute with a sideways speed among `m−2` and `m−1` and at least one among `m+1` and `m+2`. Minute `m` itself need not be a stored row and need not have a sideways speed.
2. **The track median for the 15 degree screen** is taken over the minutes of the sideways table, not over every stored minute of the whale.
3. **When a track is unrolled.** Only when its bearings span more than 180 degrees; the circle is then cut at the track's largest gap. On these tables always unrolling gives the same forecast rows.
4. **The expected square of the turned companion**, in the truth of the coverage line, is `cos² · (0.136914 + 0.239072 + 0.612632 / n) + v`, where `v` is the nominal variance of the window and already carries `cos²`.

Still not written out in any plan: how the two lines of check 2 are formed (the draws of `world()` of T-5544, its refit and its shortcut). The second program left them out.
