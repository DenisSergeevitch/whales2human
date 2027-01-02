# Plan: a second program for the trial of T-5622

Written on 2 January 2027, before `second.py`, before `gaps.md` is filled from a failed count, and before any forecast total, truth, or study of this task is computed. Placeholders only: pull request `#XXXX`, track `T-XXXX`, owner `@OWNER`. **Exploratory.** The published outputs of T-5622 have been read. They are the targets. This is not a score of real whales.

## The question

T-5622 asked whether the forecast test of T-2331, on the forecasts whose companion is nearer than 1.2 km, can exclude a made-up whale that closes a fifth of the true gap in sideways speed. Its page says no second program ran that trial. This task writes one from the published text, with its own random numbers, and compares.

The behaviour is sideways speed only. No forecast skill, gain, or verdict is computed on the real speeds. The fitted coefficients and the three course variances are the literals in the plan of T-5622. They are not refit.

## What has been seen

All of it is published, and all of it is open for this task:

- `experiments/near-follower/plan.md`, `README.md`, `count.txt`, `check.txt`, `trial.txt`, `beside.txt`
- The plans, pages, and printed outputs of T-2331 and T-5544 that those files cite: `experiments/forecast/plan.md`, `experiments/true-gap/plan.md`, `discoveries/neighbour-forecast.md`, `theories/current/true-gap.md`, and the `.txt` outputs next to them (`plant.txt`, `corrected/test.txt`, `score.txt`, `world.txt`, `design.txt`, `replay.txt`)
- Two later plans that write down the bearing rule they say `forecast.py` uses: `experiments/depth-order/plan.md` ("Rebuild the corrected depth row") and `experiments/recheck-depth-hour-pooling/plan.md` (the circular median), and the note in `experiments/depth-companion-hour/plan.md` that the median is taken over the minutes of the behaviour being forecast
- The column layout of `experiments/forecast/2017-2018.csv.gz`, `2018-2019.csv.gz`, and `2019-2020.csv.gz`: `recording,site,whale,minute,bearing,range,side,error,depth,rate`. Bearings in these files run from about −180 to 180. Some rows have an empty `side`. No row has an empty `range` or `bearing`. Minute indexes have gaps inside a track.

Not seen, and not to be opened unless a gap entry says so: any program listed under Closed books.

## Closed books

Do not open, search, import, or run:

- `experiments/near-follower/near.py`, `beside.py`, `test_near.py`
- every `.py` file under `experiments/true-gap/`, `experiments/forecast/`, and `experiments/leaders/`

If a rule is still missing after the text and the two readings below have been tried, write the gap, commit it, and only then open the one function that holds that rule.

## Method, as read from the plans

Pointers are section names in `experiments/near-follower/plan.md` unless another file is named. Constants are copied, not refit.

### Forecast rows

Source: "The near subset", and the forecast plan's added note of 23 December 2026 ("What the frozen program does").

A forecast is one pair, sideways speed, bearings unrolled. Files: `2017-2018.csv.gz` and `2019-2020.csv.gz` are the test pool, `2018-2019.csv.gz` is the development season. A minute has a sideways speed when `side` is not empty. The numeric speed is not stored and is not summed.

At minute `m` of a target whale, the own past is the mean of the minutes among `m−2` and `m−1` that have a sideways speed, and the future is the mean of `m+1` and `m+2` that have one. One minute in a window is enough. The companion is another whale in the same `recording` whose own past window at that same `m` exists, and whose track median bearing is at least 15 degrees from the target's. One row is one companion.

The full sets must be 1,924 forecasts in 2017-2018, 1,429 in 2019-2020, and 1,565 in 2018-2019, hence 3,353 test and 1,565 development, before any range cut. The plan of T-5622 says a program that does not get those two pool totals has the wrong set and stops. This plan keeps that stop for the trial. The count of a reading that misses them is still reported.

**Which `m`, and which minutes enter the median.** The sentence "at minute `m` of a target whale" does not say whether `m` must be a stored row. Tracks have gaps in the minute index, so the choices differ. Both families are listed in `gaps.md` before either count is run. They are:

- **M-grid.** `m` is any integer for which the target has at least one side minute in `{m−2, m−1}` and at least one in `{m+1, m+2}`. `m` itself need not be stored.
- **M-row.** `m` must be a minute index stored for that whale, side empty or not.
- **M-side.** `m` must be a minute with a sideways speed.

And, crossed with those:

- **B-side.** The track median uses minutes with a sideways speed. This is the sideways analogue of the depth-companion-hour note ("over its minutes with a depth").
- **B-all.** The median uses every stored minute of the whale. Every stored minute has a bearing. "Whole track" in the forecast plan's added note can be read this way.

Six readings. The trial and the truth run only on a reading whose full-set totals are 3,353 and 1,565. If two such readings remain and their near rows differ, both are run and both are reported. If none remain, the trial is not run, and the gap is extended before any program is opened.

**Unrolled median.** One reading, from `experiments/depth-order/plan.md` and `experiments/recheck-depth-hour-pooling/plan.md`, which say they follow the corrected rule. Map bearings to `[0, 360)` by modulo. Sort them. Gaps are the steps between neighbours in that order, and the wrap gap from the last back to the first is considered last. Cut at the first largest gap. If the cut is not the wrap, add 360 to every bearing up to and including the lower end of the cut. The median is the ordinary median of those unwrapped numbers (the mean of the two central ones when the count is even), then brought back to `[0, 360)`. The separation is the shortest arc. It qualifies when that arc is at least 15 degrees.

**The turn.** "The true course" and "The near subset": the companion's past window `P` is turned by the cosine of the difference between the companion's past bearing and the target's future bearing. The past bearing is the circular mean of the bearings on the minutes that enter the companion's past window, and the future bearing is the circular mean of the bearings on the minutes that enter the target's future window. Circular mean is `atan2` of the mean sine and the mean cosine. One cosine per row, in radians. `X = cos · P`. The cosine uses the kept bearings. It does not use the speeds.

### The near cut

Source: "Which range" and the known-answer paragraph.

The range is the companion's. The minutes are the ones that enter the companion's past window. The forecast is under 1.2 km when the arithmetic mean of those ranges is strictly under 1,200, and under 1 km when the same mean is strictly under 1,000. One minute is enough, and then the mean is that minute. A past minute with a sideways speed and an empty range drops the forecast from the near subset. These three files have no empty range, so that sentence does not remove a row here.

A day is `site` plus the eight date characters in the recording name (`YYYYMMDD` in `AMAR384.20181107T114618Z`). A recording is the `recording` field. A whale is the pair (recording, whale id). A target-minute is the pair's target key `(recording, whale, m)`.

Known answers the count must meet, test pool: under 1.2 km, 539 forecasts, 22 days, 51 recordings, 131 targets, 102 companions, 183 whales, 427 target-minutes; under 1 km, 341, 21, 40, 101, 77, 140, 301. Of the 539, the plan's pre-program count puts 396 in 2017-2018 and 143 in 2019-2020. Development, same rule, also printed in `count.txt`: under 1.2 km, 213, 16, 34, 76, 55, 106, 181; under 1 km, 129, 14, 22, 46, 34, 69, 116.

### What one study scores

Source: "What is scored" and "What one study computes".

The quantity is what the companion adds to the whale's own past, in percent of the squared error of naming zero. Sideways speed is not centred. Naming the usual is naming zero.

Coefficients, literals, not a fresh fit:

- own past only: `0.45247611806980753`
- own past and companion: `0.4211574683253358` and `0.19498945890572242`

Let `a` be the own-only coefficient and `b`, `c` the pair. On weighted sums `oo, xx, yy, oy, xy, xo`:

- squared error of zero: `yy`
- squared error of the own past: `yy − 2 a oy + a² oo`
- squared error of both: `yy − 2 b oy − 2 c xy + b² oo + c² xx + 2 b c xo`
- added skill, in percent: `(own error − both error) / yy · 100`

The share of a row is one over the number of companions at that target minute in the full forecast, before the range cut. On the rows that remain, each recording is scaled so that its shares sum to 1. A per-recording constant cancels in that scaling, so this is the same as starting from `1 / (companions × target-minutes in the recording)` and then scaling the remaining rows. Days drawn in a bootstrap keep these weights. A day drawn twice contributes twice. Weights are not scaled again inside the draw.

Days are the sorted unique day labels (`numpy.unique` order). Each study draws 4,000 bootstrap samples with its own `numpy.random.default_rng(0)`, independent of the study seed. One draw is `integers(0, n_days, size=n_days)`, which in NumPy 2.5 is the same sequence as `choice` with replacement. The interval is the 2.5 and 97.5 percentiles of the 4,000 added skills, NumPy's linear percentile. The upper end `F` is the 97.5 percentile. An interval holds a truth when the 2.5 percentile is at or below it and the 97.5 percentile is at or above it.

### The made-up course

Source: "The true course". Literals, not a fresh division:

- whale course `A_w`: variance `0.136914`, one draw per whale, constant across minutes
- shared recording level `B_r`: variance `0.239072`, one draw per recording
- minute noise `ε`: variance `0.612632`, one draw per minute

`S = A_w + B_r + ε` on minutes that have a sideways speed, for whales that are a target or a companion in the near subset. Means are zero. The three terms are independent and normal. Companions are alike because they share `B_r`. Nobody follows in that term.

True windows `O`, `P`, and `Y` are means of those true minutes. `X = cos · P` with the cosine of that forecast.

### The error on a minute

Source: "The error on each minute", and the dated note that the division is applied once.

For a minute at range `R` metres, with `wrong` the error at 2 km:

```
size = exp(z_day + z_track − 0.25² − 0.35²)
e = (wrong / 2) · (R / 1000) · size · t / sqrt(5/3)
```

`t` is Student's t with 5 degrees of freedom, one draw, not yet divided. `z_day` is normal with standard deviation 0.25, one per day label. `z_track` is normal with standard deviation 0.35, one per whale `(recording, whale id)`. The two subtractions make `E[size²] = 1`. The nominal variance of a minute, the one used in `Vx` and `Vo` and in the truth, ignores `size` and `t`: `(wrong / 2 · R / 1000)²`. A window of `n` minutes has variance the sum of its minute variances over `n²`. The turned companion window is that variance times `cos²`.

`wrong` drawn into the minutes is `0.68`, `0.57`, or `0.81`. The rule does not see which one was drawn. The ends it uses stay 0.81 and 0.57.

### Worlds, layouts, and the planted gain

Source: "Worlds", "Layouts", "What one study computes", and the dated note of 2 January 2027 after the review.

The real near rows of the test pool are kept: recordings, days, pairs, which minutes exist, bearings, ranges. Every sideways speed is replaced.

1. Draw the course and the minute errors.
2. A follower of share `s` changes the future window only: `Y ← Y + s (X − O)` with the true windows, not the measured ones. The shift is applied to the outcome row and is not written back onto the minutes.
3. The measured own past and the measured companion past are means of true minute plus error. The measured future is the mean of the true future minutes plus their errors, plus the shift when this world has a follower. The measured turned companion is `cos` times the measured companion past.

Shares: `0`, `0.1`, `0.2`, `0.4`. Layouts: the near rows once, then the same rows copied so the bootstrap sees two copies and four copies. A copy has its own day labels and recording labels. Courses and errors are drawn again for each copy. Ranges, bearings, pairs, and which minutes exist are copied. At 1.2 km the day counts are 22, 44, and 88. At 1 km they are 21, 42, and 84. Cuts are 1,200 then 1,000. The 1 km rows are the subset of the 1.2 km rows under the stricter mean, copied on their own.

The planted gain uses the product adjustment of T-5544 step 2 (true-gap plan, "The score", item 2), on weighted sums. `Vx` and `Vo` are the weighted sums of the nominal window variances at the `wrong` being tested, not at the `wrong` that was drawn and not the realised heavy-tail draws.

- `xy` becomes `xy + s (xx − Vx − xo)`
- `oy` becomes `oy + s (xo − oo + Vo)`
- `yy` becomes `yy + s² (xx − Vx + oo − Vo − 2 xo) + 2 s (xy − oy)`

The planted gain is the added skill of the fixed coefficients on these adjusted products. It is not a week-by-week refit.

Two places to take the products from, same draws:

- **Plan.** The copy of the measured windows from before the shift. This is what `trial.txt` counts.
- **Scored.** The measured windows after the shift, which is what a score of rows that already hold a follower would use. The adjustment then plants the asked share on top. Where the world share is 0, the two copies are the same windows, so the two counts are the same numbers.

`F` is always the upper end of the added skill on the measured windows of the world, shift included. The asked shares are a tenth, a fifth, and two fifths, in every world, not only the world's own share.

Verdict, checked in this order so the three ways sum to 400. `G(s, wrong)` is the planted gain.

- **STILL EXCLUDED** if `G(s, 0.81) > F`
- else **COULD HAVE HIDDEN** if `G(s, 0.57) ≤ F`
- else **CANNOT TELL**

The gain is expected to fall as the error grows, so the first two arms should not both be true. The order above is the rule if a draw ever makes them overlap.

### Truth

Source: "Truth, for the coverage line."

The truth is the added skill of the expected products of this model on the layout, at that share and that drawn `wrong`, with the fixed coefficients. It does not use the random draws. Copying days does not change it, because each copy repeats the same geometry and each recording still sums to 1, so every weighted sum scales by the same factor.

Per row, unfollowed, with `VA = 0.136914`, `VB = 0.239072`, `VE = 0.612632`, and `v` the nominal measurement variance of that window at the drawn `wrong`:

- `E[O Y] = VA + VB`
- `E[O X] = cos · VB`
- `E[Y X] = cos · VB`
- `E[O²] = VA + VB + VE / n_own + v_own`
- `E[Y²] = VA + VB + VE / n_y + v_y`

`E[X²]` has two readings, both in `gaps.md` before either is run. `v_x` is `cos²` times the unturned window variance in both, because the error section says the turned window is multiplied by `cos²`.

- **X2-scaled.** `E[X²] = cos² · (VA + VB + VE / n_p) + v_x`. This is `X = cos · P` carried into the second moment.
- **X2-plain.** `E[X²] = VA + VB + VE / n_p + v_x`. This is the sentence "the same way for `X²`" read as the same three course terms as `O²`, plus that window's `v`.

Weight the per-row expectations, apply the product adjustment for the world's share, and take the added skill. Coverage in the trial uses the reading whose four-decimal truth matches the printed `trial.txt` on every cell. If both match, coverage uses X2-scaled and the report says both match. If neither matches, coverage is reported for both and both exact comparisons are failed.

### Seeds and loop order

One generator, `numpy.random.default_rng(20270104)`. This is this program's seed. The published trial used `20270102`. The loops, outer to inner, are the published ones: layout in `1, 2, 4`; cut in `1200, 1000`; `wrong` in `0.68, 0.57, 0.81`; share in `0, 0.1, 0.2, 0.4`; study in `0 .. 399`. Inside a study, for each copy in order `0 .. layout−1`, draws are standard normal unless said otherwise, in this order: `z_day` by sorted day label (then multiplied by 0.25), `z_track` by sorted `(recording, whale id as int)` (then multiplied by 0.35), `A_w` in that whale order (scale `sqrt(0.136914)`), `B_r` by sorted recording (scale `sqrt(0.239072)`), `ε` by sorted `(recording, whale id, minute)` (scale `sqrt(0.612632)`), then `t` in that same minute order (`standard_t(5)`). The bootstrap generator is separate and is reseeded to 0 in every study.

400 studies per cell. 4,000 redraws of days. One process. The result does not depend on a worker count because there is one worker.

### The gate

Source: "The gate." Fixed there, not moved here. On cut 1,200, layout 1, drawn error 0.68, using the plan's gain (the copy from before the shift):

- where nobody follows, a fifth is STILL EXCLUDED in at least 320 of 400 studies
- where every whale closes a fifth, a fifth is STILL EXCLUDED in at most 40 of 400 studies

Both are required. The line is `GATE open yes` or `GATE open no`. The copied layouts are not a second gate. For layout 2 and layout 4 the same two inequalities are `meets yes` or `meets no`. This program recomputes those yes/no lines from its own counts. It does not score real rows. There is no `score` command.

### What is left out

`check 2` of `experiments/near-follower/check.txt` (`world full 5.5773 short 5.5537`, and `no-error ... formula 5.4067`) is not a target of the run. The plan of T-5622 names `world()` in `score.py` and gives 200 studies, seeds 3 and 11, the scales `0.8, 0.3, 0.4, 0.1`, and a tolerance of 0.05 around 5.58 and 5.55. It does not write the three normal lines, the refit, or the shortcut. The true-gap plan says the shortcut matched the full program at 5.55 against 5.58 and does not give the draws either. That hole is an entry in `gaps.md`. It is not a reason to open a program. `check 1` is a real-data line and is not a target of this task.

## Targets

**Exact, to the printed digit. Not the band.**

1. Every numeric field of `experiments/near-follower/count.txt`: per-file forecast totals, both pool totals, and at both cuts the forecasts, days, recordings, targets, companions, whales, and target-minutes, for the test pool and the development season. The words `matches_forecast_py yes` are not a target. The 396 and 143 split is the known answer in the plan of T-5622; it is checked as well.
2. The `truth` value on every cell line of `experiments/near-follower/trial.txt`, four decimal places, for each reading of `E[X²]` that is run.

**Statistical. Own seed. The band below.**

3. For every cell of `trial.txt` (3 layouts × 2 cuts × 3 drawn errors × 4 shares = 72 cells): the cover count, and for an asked tenth, fifth, and two fifths the three counts STILL EXCLUDED, CANNOT TELL, and COULD HAVE HIDDEN. That is 72 × 10 = 720 counts.
4. Every count printed in section 4 of `experiments/near-follower/beside.txt`. The plan-way counts there repeat the STILL EXCLUDED counts of the 1.2 km, error 0.68 cells, and the scored counts in the world where nobody follows repeat those same counts. Those 45 repeats are checked and are not a second pair. The 27 scored counts in the follower worlds are new pairs. Unique statistical pairs: 720 + 27 = 747.

**Yes or no, from our counts, not from the published integers.**

5. `GATE open` and the two `DAYS ... meets` lines. Report whether our counts give the same word.

## The band

For a published count `k` and our count `k2`, both of 400:

```
se = sqrt( (k · (400 − k) + k2 · (400 − k2)) / 400 )
```

The pair agrees when `|k2 − k| ≤ max(4, 3.3 · se)`. Compare prints the two counts, the difference, the band, and `AGREES` or `DIFFERS`.

**Chance allowance, fixed here: 2 of the 747.** One-line calculation: a normal two-sided tail past 3.3 standard errors is `2 · (1 − Φ(3.3)) = 0.0009668`, and `747 · 0.0009668 = 0.72` expected disagreements if the pairs were independent and every band were exactly 3.3 standard errors; `P(Poisson(0.72) ≥ 3) ≈ 0.04`, so two is still chance and three is not put down to chance. The floor of 4 counts, and the dependence among counts that sum to 400, both make chance disagreements rarer than 0.72. Three or more differing unique pairs are a disagreement between the programs.

The allowance is not widened after a count is seen. A comparison that fails is reported as failed.

## What a disagreement would mean

An exact mismatch means this text was not read the way the published program behaved, or one of the two programs has a bug in that rule. A statistical difference beyond the allowance means the same thing about a rule that the random studies touch: the forecast rows, the course, the error, the weights, the skill, the planted gain, the verdict, or the bootstrap. It does not mean the made-up world is a true picture of whales, and it does not mean the opposite. Agreement means the published text was enough to carry the rule out again. Both programs use the same tables and the same printed constants. Neither agreement nor a difference is a statement about real whales.

## Commands

From the repository root, standard library and NumPy, one process:

```sh
python3 -I -B experiments/near-follower-second/second.py count
python3 -I -B experiments/near-follower-second/second.py truth
python3 -I -B experiments/near-follower-second/second.py trial
python3 -I -B experiments/near-follower-second/second.py compare
python3 -I -B experiments/near-follower-second/test_second.py
```

`count` writes `count.txt`. `truth` writes `truth.txt`. `trial` writes `trial.txt` and includes the scored counts of section 4. `compare` reads the published files and these and writes `compare.txt`. Tests use made-up numbers and do not read the gzip tables.

## Dated notes

### 2027-01-02 — median, before any count

The body above says the unrolled median is one reading. The two source paragraphs it cites also carry a condition this restatement dropped. `experiments/depth-order/plan.md` ("Rebuild the corrected depth row") unrolls only "If the span exceeds 180°". `experiments/recheck-depth-hour-pooling/plan.md` unrolls only "Where the range of bearings is greater than 180°". Neither paragraph defines span with a formula. Read as the ordinary range of the stored degrees, `max − min > 180`, the median is the unrolled one when that holds and the ordinary median of the stored degrees otherwise. Read as this plan's restatement, the unrolled cut is used on every track.

Both readings are run, crossed with the six minute-and-median-set readings, so the count tries twelve geometries. Names: `C-always` for the unrolled cut on every track, `C-range` for the ordinary median unless `max − min > 180`. The trial still runs only on a geometry whose full totals are 3,353 and 1,565 and whose near counts match the known answers. If two such geometries remain and their near rows differ, both trials are run. If their near rows are the same rows, one trial is run and the output says so. This note is written before any forecast total of this task.

No closed program has been opened.

Note of 2 January 2027, after the run, by the supervisor. The targets, the band, the seed and the closed-book rule of this plan were fixed by the brief the plan was written from; the restated method, the chance allowance and the order of cells are the plan's own. The log of the run shows no reading of a closed program. Every command was run again with the same outputs to the byte. `pairs.py` and `pairs.txt` were added after the comparison was read. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5641 and T-5641; the header of this plan keeps its placeholders.

### 2027-01-02 — after a review of the pull request

By the supervisor. No count of the study changed: `count.txt`, `truth.txt`, `trial.txt` and `pairs.txt` are the same to the byte. What a review by four agents found in the program and what was done:

- `compare` read the published truth once per cut, error and share (24 values) and not on each of the 72 cell lines this plan names. It now also compares the truth of every cell line by its full key; `compare.txt` gained 72 lines, all MATCH.
- If neither reading of the expected square had matched, `trial` would have run the scaled one and exited as a success. It now runs both and fails, as "Truth" above says. The committed run does not reach that branch.
- `compare` and `count` always exited as a success. They now fail on an exact mismatch, on more differing pairs than the allowance, on a number of pairs other than 747, and on no matching reading.
- The program also drops a forecast from the near subset when a minute of the target's past or future has an empty range; this plan names only the companion's past minutes. The comment in the program said the plan's rule and now says what the code does. These tables have no empty range, so no count depends on it.
- The added skill was written out twice; there is one function now. The follower's shift is one function, `followed`, and a test fails if the trial passes it the measured gap. Dead code was removed, and the program finds its files from its own place and not from the working directory.
- The sentence under "Chance allowance" that gives the dependence between counts as a reason to expect fewer differing pairs is not right: dependence changes the spread of that number and not its mean. The allowance of 2 was not used, since no pair differs.
