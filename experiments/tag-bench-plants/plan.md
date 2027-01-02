# Plan: planted silence on tag records, under the nearer-side count

Written on 2 January 2027, before any program of this task existed and before any planted cell of this task was computed. Owner @OWNER, track T-XXXX, pull request #XXXX. The plan and the program are written from a brief. The full run is not part of this session. Nobody has recounted a planted cell under the nearer-side count.

**A check of methods.** No whale is tested, no published result is rescored, and nothing here can pass a check of the progress bar. The cues are taken from a tag the listener never met. The same 29 encounters and 44 tags as [T-5605](../../tools/tag-onset-bench.md) are used again. The real pairs of simultaneous tags are not scored.

## Why

[T-5605](../../tools/tag-onset-bench.md) planted a silence on these records and held each comparison to a cut that really is 5%. That cut was taken under the plan's count only: a chance set counts as far when it is farther from zero than the cue. [T-5632](../tag-bench-runs/plan.md) was to take the same silence under the other count, the nearer side, on the cues as they are and thinned to one cue per run. Its check on a fresh stranger failed for one rate that this task does not use, and the plants were never run.

The question here is the one that run left open. Held to a false-alarm rate of at most 5% in the world it is run in, how often does each comparison find a planted silence, at 7 and at 29 encounters? Does thinning the cues to run starts change that?

## What was already seen

All of T-5605 and all of T-5632. The plans are `experiments/tag-onset-bench/plan.md` and `experiments/tag-bench-runs/plan.md`. The programs are `tools/tag_onset_bench.py`, `experiments/tag-onset-bench/rank.py` and `experiments/tag-bench-runs/runs.py`. The tables are `experiments/tag-onset-bench/output.txt`, `experiments/tag-onset-bench/rank.txt` and `experiments/tag-bench-runs/output.txt`.

The null cells this task cuts against are already printed. They are the eight buzz cells of T-5632 with the same world, size and cue list as the plants: W0 and W1, sizes 7 and 29, cues as they are and thinned at 240 s. Each cell is 2,000 studies. No false-alarm rate of those cells is new.

The eight nearer-side rates of `Rf` at p ≤ .05 in those cells, as printed in `experiments/tag-bench-runs/output.txt`, are:

| Cue list | W0, 7 | W0, 29 | W1, 7 | W1, 29 |
| --- | ---: | ---: | ---: | ---: |
| As they are | 109/2000 | 105/2000 | 83/2000 | 90/2000 |
| Thinned at 240 s | 98/2000 | 94/2000 | 109/2000 | 88/2000 |

Each of those eight printed lines already holds 5% at the bench's z = 1.96. The Wilson interval at z = 2.734, the gate below, also contains 5% for each of them. That arithmetic was done on the printed counts before this plan. It is not a new cell.

The planted cells of T-5605, under the plan's count only, are in `experiments/tag-onset-bench/output.txt`. For the headline cell (W0, 29 encounters, silence on one cue in five, buzz score) the honest shares on that count are 930/1000 for `Zb`, 938/1000 for `Zf`, 930/1000 for `Zs`, 941/1000 for `Ta`, 939/1000 for `Tn`, 938/1000 for `S2`, 941/1000 for `S20`, 936/1000 for `Ck`, 938/1000 for `In`, 937/1000 for `Me`, 996/1000 for `Mp`, 652/1000 for `Oh` and 951/1000 for `Rf`. At 7 encounters the same silence is found at the honest cut in 339, 352, 245, 449, 417, 451, 443, 453, 495, 453, 630, 285 and 378 of 1,000 studies, in that same order. `Mp` at 7 encounters is the only one of these whose honest share (630/1000) sits above its share at p ≤ .05 (572/1000), because its null there was too strict and the cut was looser than .05.

No planted cell under the nearer-side count has been computed. `Mr` and `Zt` have null rates in T-5632 and have never been scored on a plant. Nothing in this file states a nearer-side found share except as a prediction in [Predictions](#predictions).

## Method

The program imports `tools/tag_onset_bench.py`, `experiments/tag-onset-bench/rank.py` and `experiments/tag-bench-runs/runs.py` by path. It calls their functions. It does not copy their bodies. Where `runs.py` already does what this plan says, the new program calls it.

### Records, window, score, worlds, studies

Copied from [T-5605](../tag-onset-bench/plan.md). Nothing here is redefined.

The extract, the hashes, the 29 encounters, the listener, the stranger pool and the hunt rule are those of T-5605. A hunt is merged `RC` and `BUZZ` intervals. A new hunt starts when the next interval begins more than 480 s after the previous one ends. A run of intervals is a hunt when its length is at least 600 s. A cue is a buzz start inside a hunt. The 19 buzz starts outside a hunt are dropped in every world.

The window is 120 s. For a cue at integer second `c`, **before** is `[c − 120, c)` and **after** is `(c, c + 120]`. A cue whose window leaves the record is already absent from the cue list the bench stores. The **buzz score** of a cue is buzz starts after minus buzz starts before. The **click score** is the same on seconds of regular clicking, with overlapping trains united first. The click score is computed, because check B compares it. It is not a result of this task.

The encounter mean is the mean of that encounter's cues. An encounter with no cue left abstains. The study score is the unweighted mean of the encounter means that remain, except `Mp`, which weights every cue of the study equally. If none remain, p = 1 and the study is not found.

**W0** keeps the stranger's time of day, UTC, as T-5605 places it. **W1** maps the stranger's hunt k onto the listener's hunt k and keeps the fraction along the hunt. Extra hunts are dropped, not cycled. Size 7 draws 7 encounters with replacement. Size 29 uses each qualifying encounter once. The stranger is one qualifying tag from outside the encounter. No study pairs two tags from one encounter.

### Seeds and streams

Copied from T-5605 and from the "Seeds, stream mixing" section of [T-5632](../tag-bench-runs/plan.md).

`numpy.random.Generator(numpy.random.PCG64(seed))`. The stream seed is `(seed * 1000003 + branch * 9176) mod 2^32`. Branch 0 is the encounter draw, the stranger draw and the plant. Branches 1 to 13 are Zb, Zf, Zs, Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Rf. Branch 11 is reserved and unused, as in the bench. Branch 14 is `Mr`. `Zt` draws no random numbers. Zb's position lists come from `random.Random(0)` and Zf's sign patterns from `random.Random(1)`, fixed for each encounter count, as in the bench.

One study is a function of its seed, its world, its size, its cue list and its plant. The number of workers does not change a p. Results are reduced in seed order. The program tries a process pool and, if the pool cannot start, uses threads. Workers set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1 through the imported bench.

### The two counts of a band

A band has 200 chance sets. The program imports both counts. It does not reimplement them.

The **plan's count** is `tag_onset_bench.band_p`. `p = (k + 1) / 201`, with k the sets at least as far from zero as the observed score. A tie, and a set with no cue left, count as far.

The **nearer-side count** is `rank.rank_p`, which is `band_one` of T-4217 with the score as one more set. With `low` the sets at or below the observed score and `high` those at or above it, `p = min(1, 2 * (min(low, high) + 1) / 201)`. A tie, and a set with no cue left, count on both sides.

Zb, Zf, Zs and Zt use no band. Each has one p. That p is the one check B compares for Zb, Zf and Zs, and the one the result uses for Zt.

### Thinning

Copied from [T-5632](../tag-bench-runs/plan.md#where-the-thinning-sits). The gap is **G = 240** only. Gap 120 is not a cell of this task.

A run is read on the cue list of one listener as the comparisons see it: after the mapping, and after a cue whose window leaves the record has been dropped. Sort by grid index. The gap is the difference of the integer indices, in seconds. A cue belongs to the run of the cue before it when the gap is at most 240. A gap of exactly 240 still belongs to the run. **Thinned** means only the first cue of that run is kept. The function is `runs.thin`.

The order inside one study is the order in `runs.build_rows`, which is the order T-5632 fixed:

1. Draw the encounters and the strangers on branch 0, exactly as T-5605.
2. Take each listener's placed cue list from the bench's cache.
3. If the cell thins, replace that list by its first-of-run cues. This step uses no random numbers. The strangers in the pool, including the one the study drew, are thinned the same way, so `Rf` compares like with like.
4. If the cell plants a silence, plant on the list from step 3, still on branch 0.
5. Score the comparisons on that list.

An unthinned cell uses the bench's `build_study`. Thinning does not change the seed. It changes which cues are planted, because the plant happens after the thinning. Chance sets that move the study's own cues are not thinned again after the move.

### The silence

Copied from [T-5605](../tag-onset-bench/plan.md#responses-put-in). The function is `tag_onset_bench.plant_counts` with `how="silence"`.

Each cue is kept with probability `share`, independently, encounters in draw order and cues in time order. A kept cue deletes every buzz start in `(c, c + 120]`. Clicking is left as it was. Cues that thinning removed are not planted, and they delete nothing. Share 0.2 is one cue in five. Share 0.5 is one cue in two. Chance sets read the planted record.

A plant of share 0 deletes nothing: `rng.random() >= 0` for every cue, so the copied counts are unchanged, and the score arrays are the arrays the null study has. Branches 1 to 14 are not touched by the plant. Check C tests that on a made-up record.

### Comparisons

The thirteen comparisons of T-5605 are unchanged. Their definitions are in [T-5605's plan](../tag-onset-bench/plan.md#the-comparisons). In short: Zb, Zf and Zs read the encounter means against zero. Ta turns the cue series by every shift. Tn refuses a shift whose shorter circular distance to 0 is under 60 s. S2 and S20 slide the record and refuse a shift under 120 s and under 1,200 s. Ck adds one clock error, uniform on the integers 120 through 1,200, with a fair sign. In turns the cues inside each hunt or gap. Me draws a control second in the same third of the same segment, at least 120 s from the cue. Mp pools those cues. Oh takes the same fraction of the listener's other hunts. Rf draws a fresh stranger from the same pool.

`Mr` and `Zt` are copied from [T-5632](../tag-bench-runs/plan.md). `Mr` is Me with one control draw per run of gap 240, on branch 14, moving the whole run rigidly so every image stays on the grid. A run with no such second is dropped on both sides. The study score is the mean of the encounter means. `Zt` is a two-sided one-sample Student t-test of the encounter means against zero, the tail from `scipy.stats.t` and from nowhere else. If fewer than two encounters have a cue, p = 1. If the sample variance is 0, p = 1 when the mean is 0 and p = 0 otherwise. p is capped at 1.

The result uses the nearer-side p for Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Rf and Mr, and the t-test p for Zt. Zb, Zf and Zs are computed because check B compares them. They are not given an honest cut in the result file.

### The honest cut

The function is `tag_onset_bench.honest_cut`. It is not reimplemented.

Sort the distinct null p-values. Keep those at which the share of null studies with p at or below the value, plus a tolerance of 1e-12, is at most 5%. The cut is the largest such p. The honest share is the share of planted studies with p at or below that cut. A tie at the cut is all in or all out: the rule cuts on the p-value, and every study with that p falls on the same side. If no such p exists, the honest share is missing. That is the case T-5605 prints as `honest=missing`.

The null studies are the cell with the same world, the same size, the same cue list and the same comparison: 2,000 studies, seeds in the null table below. The planted studies are the 1,000 of that cell. The p-values are the ones the result uses for that comparison. Check B repeats the cut on the plan's count, against the null of the same world and size on the cues as they are, which is the cut T-5605 printed.

### Cells

**Null cells.** Eight. Buzz score is the one the cut uses. Click is stored for W0 because T-5632 printed it, and the program computes it for W1 as well and does not print it. 2,000 studies, 200 chance sets, both counts of every band.

| Cell | Seeds |
| --- | --- |
| W0, size 7 | 0 to 1,999 |
| W0, size 29 | 2,000 to 3,999 |
| W1, size 7 | 4,000 to 5,999 |
| W1, size 29 | 6,000 to 7,999 |

The same seeds for both cue lists. The cue list does not change the draw of encounters or strangers.

**Planted cells.** Sixteen. Silence, buzz score, 1,000 studies, 200 chance sets. Both worlds, both sizes, one cue in five and one cue in two, cues as they are and thinned at 240 s. Not thinned at 120 s. Not an early end of a hunt. The seeds are T-5605's silence seeds. Thinning does not change the seed.

| Silence | World | Size | Seeds |
| --- | ---: | ---: | --- |
| one in five | W0 | 7 | 100,000 to 100,999 |
| one in five | W0 | 29 | 102,000 to 102,999 |
| one in five | W1 | 7 | 104,000 to 104,999 |
| one in five | W1 | 29 | 106,000 to 106,999 |
| one in two | W0 | 7 | 108,000 to 108,999 |
| one in two | W0 | 29 | 110,000 to 110,999 |
| one in two | W1 | 7 | 112,000 to 112,999 |
| one in two | W1 | 29 | 114,000 to 114,999 |

`runs.plant_cells` builds these sixteen cells. The new program uses that list.

### Wilson limits

The bench's `wilson(k, n, z)`. With `p = k / n`,

```
mid = p + z^2 / (2n)
half = z * sqrt(p(1-p)/n + (z / (2n))^2)
den = 1 + z^2 / n
limits = (mid - half) / den, (mid + half) / den
```

z = 1.96 is the bench's 95% interval. z = 3.29 is the interval T-5632 used when one sample in twenty was already known to be a poor draw. z = 2.734 is the gate below, fixed by the brief.

## Fixed by this brief

These rules are the brief's. They are not moved. The gate is the one rule that was chosen after numbers were seen. Those numbers are the eight `Rf` rates in the table above, which T-5632 had already printed. No planted share was seen when the gate was chosen, and none has been seen since.

**Cells.** The sixteen planted cells above, unchanged from T-5632's plan. The null cells they are cut against are the eight cells above.

**Comparisons in the result.** Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Rf and Mr with the nearer-side p. Zt with its t-test p. Zb, Zf and Zs are printed with their own p for check B only and get no honest cut in the result.

**The honest cut** is the bench's `honest_cut`, as defined above. Beside it the program prints the share found at p ≤ .05, the share at p ≤ .10, and the null rate at .05 of that comparison in that cell, each with its count. A nominal share at .05 whose null rate has its lower 95% Wilson limit (z = 1.96) above 5% is printed and marked `not-a-power`. That is the bench's word "too generous" applied to the null of the same cell. The honest share is still printed. A nominal share whose null holds, or whose null is too strict, is not marked.

**The reference gate. Chosen after its numbers were seen.** Each of the eight `Rf` rates in the table above, as this program recomputes it, has 5% inside a Wilson interval with z = 2.734. The figure 2.734 is the brief's. It is the two-sided normal quantile for 0.05 split across eight rates, printed to three decimals. The program uses 2.734 and does not recompute the quantile. The supervisor has already seen that the printed counts pass this rule. It is a stated condition on those eight rates, not a test that could surprise. The rate that failed T-5632's check is W1, 29 encounters, gap 120 s, the plan's count, 79 of 2,000. Gap 120 belongs to no cell of this task.

## Checks

Run by the full command in this order. A failed check is written with the counts. No threshold, gap, window or comparison is changed after it.

**A, before any plant.** Each of the eight null cells, recomputed, prints the same found counts as `experiments/tag-bench-runs/output.txt` for every comparison that file prints in that cell, at .05 and at .10, under both counts. For a band the two counts are the plan's count and the nearer side. For Zb, Zf, Zs and Zt there is one count, and that count is what has to match. W0 cells include the click score, because the file prints it. W1 cells in that file are buzz only. The `Zb-read` lines are not found counts and are not compared. A mismatch stops the run before any planted cell. `plant.txt` is not written.

**The gate, after A and before any plant.** The eight recomputed `Rf` nearer-side counts at .05 are tested at z = 2.734. If A has passed, these counts are the eight printed counts, which already pass. A failure here stops the run before any planted cell. It is recorded because the brief names it, not because it can surprise once A has passed.

**B, the plant against a published one.** On the cues as they are, under the plan's count, the planted cells must print the same found counts at .05 and at .10, the same honest share and the same cut, as the planted cells in `experiments/tag-onset-bench/output.txt`, for every comparison that file prints. That is both scores and all thirteen comparisons. The honest share is compared as the file prints it, `100 * share` to two decimal places, and the cut to six decimal places. `honest=missing` matches only `honest=missing`.

All eight unthinned silence cells are in that file. Their seeds are the table above. The file also prints the early-hunt-end plants. Those are not cells of this task, and B does not recompute them. The eight thinned cells are not in that file. B does not ask for them.

If B fails, the new numbers are still written. `plant.txt` opens with the line `CHECK B FAIL`. Nothing in that file is read as a result.

**C, tests on made-up numbers, no extract.** `test_plants.py` prints `ok <name>` for each of these. It does not load the extract.

- The honest cut with a tie. On 100 null p-values, four at 0.01, two at 0.02 and 94 at 0.20, the cut is 0.01, because 4/100 is 0.04 and 6/100 is 0.06. The two studies at 0.02 stay out. Fifty planted p-values at 0.01 and fifty at 0.02 give an honest share of 50/100. A second tie, three at 0.01 and two at 0.02 with the rest at 0.50, has its cut at 0.02, because 5/100 is 0.05 and the whole tie fits.
- No admissible p. Six of 100 null p-values at 0.01, and the rest at 0.50, give no cut. The function returns missing.
- A plant of share 0. A made-up grid of 1,000 seconds, buzz counts of 1 at seconds 200, 400 and 600, click counts of 1 on seconds 200 through 209, one hunt from 100 to 900, cues at 300 and 500, and one other cue list at 320 and 520. Share 0 against no plant: the buzz and click score arrays match, and all thirteen comparison p-values from `evaluate` match, at 20 chance sets and seed 17.
- The gate. 70 of 2,000 fails at z = 2.734. 83 of 2,000 passes. The limits are the bench's `wilson`.
- The Wilson limits at z = 1.96 and at z = 3.29, on made-up counts, asserted against the decimals written in the test. The gate's z = 2.734 is the third figure the same test checks, on 70 and on 83 of 2,000.

## What will be read

Fixed now, before the run.

1. A comparison **finds** the silence in a cell when its honest share is at least 800 of the 1,000 planted studies. A missing honest share does not find it.
2. The headline cell is W0, 29 encounters, one cue in five, cues as they are. The page will list the honest share of all twelve comparisons there, then the same twelve for 7 encounters.
3. Thinning **changes** a comparison's honest share when the Wilson intervals at z = 3.29 of the two shares do not overlap. There are 96 pairs: twelve comparisons, two worlds, two sizes, two silences, each pair the cues as they are against the cues thinned at 240 s. The intervals overlap when they share any point, an endpoint included. They do not overlap when one lies strictly above the other. The direction is **thinned-lower** when the thinned interval lies below the other, and **thinned-higher** when it lies above. A pair with a missing honest share on either side is **missing**. It is not a change. The program prints how many pairs fall in each class, and one line per pair with the two counts.
4. The honest cut is taken from the null studies of the same world. An analyst of real tags does not know which world the tags are in, and cannot pick that cut. An honest share is an upper bound on what that comparison can find there, not a power an analyst has. The silence is one form of response. An early end of a hunt is another, and it is not run here.

A nominal share marked `not-a-power` is not read as a power. The honest share of that same line is what rule 1 reads.

## Predictions

Written before any program of this task, from the published null cells and from T-5605's plants under the plan's count. A wrong one is reported as wrong. No nearer-side planted share has been seen.

**Headline cell.** W0, 29 encounters, one cue in five, cues as they are. I expect Ta, Tn, S2, S20, Ck, In, Rf, Zt, Me, Mp and Mr to find the silence, and Oh not to.

The whole-record moves and Rf have nearer-side nulls of 121, 117, 129, 123, 114 and 105 of 2,000 (Ta, Tn, S2, S20, In, Rf). Those sit within about 1 point of the plan-count nulls, whose honest shares on this cell were 938 to 951 of 1,000. A cut that moves by that much does not take a share that high under 800. Ck's nearer-side null is 149 of 2,000, against 118 of 2,000 on the plan's count, whose honest share was 936 of 1,000. I expect the same for Ck. Zt's null holds, 86 of 2,000, so its cut is at least .05. Zf, which also holds on this cell (98 of 2,000), was found in 938 of 1,000 at its honest cut. The planted mean there is −0.061 against a null mean of about 0. A t-test on 29 encounter means of that shift should land with Zf.

Me, Mp and Mr have nearer-side nulls of 270, 171 and 222 of 2,000. They do not hold. I still expect them to find the silence at this size. At 29 encounters the plan-count bootstrap, null 150 of 2,000, cut at 0.03, still found 930 of 1,000. The planted means sit far enough out that a cut near the floor of a band of 200 still catches them. A matched control is a tighter band than a turn of the whole record, which puts the planted score further out and works against the stricter cut. Oh is the exception already on the published plants: 652 of 1,000 at the honest cut, under 800, with a null of 145 of 2,000. The nearer side is stricter (213 of 2,000). I expect Oh to stay under 800.

**Its 7-encounter twin.** Same world, same silence, cues as they are. I expect none of the twelve to find it. Under the plan's count the highest honest share was Mp at 630 of 1,000, and that cut was looser than .05 because the null was too strict (65 of 2,000). The nearer side makes that null too generous (167 of 2,000), so the 630 is not available. The whole-record honest shares were 417 to 495 of 1,000, and their nearer-side nulls are within about 1 point of the plan's count. Rf was 378 of 1,000. Zt's null holds (81 of 2,000), as Zf's does (79 of 2,000, honest share 352 of 1,000). Zt should sit near Zf, not near 800.

**Thinning.** On the headline cell and on the twin, I expect the honest share to fall for Ta, Tn, S2, S20, Ck, In, Rf, Zt, Me, Mp and Mr. A study of 29 keeps 812.9 cues of 5,091.1 at 240 s, and a study of 7 keeps 196.9 of 1,226.0. T-5632's plan expected that loss of cues to cost Rf power, and to cost more at 7 encounters than at 29. The comparisons whose null stays near 5% after thinning by the clock have the same reason. At z = 3.29 two shares near 90% on 1,000 studies have intervals several points wide, so a small drop at 29 encounters can still overlap. I expect more of the twelve size-7 pairs to separate, thinned-lower, than of the twelve size-29 pairs. I do not name a count out of 96.

Oh is not given a direction. Thinning lowers its null, from 213 of 2,000 to 130 of 2,000 at 29 encounters and from 189 of 2,000 to 118 of 2,000 at 7. A less strict cut raises the honest share, and fewer cues lower it. I do not know which one wins.

**The honest cut and the matched controls.** I expect Me, Mp and Mr to lose more between the nominal share at .05 and the honest share than Ta, Tn, S2, S20 and Rf do, in the headline cell and in the twin. Lose more means a larger drop, nominal minus honest, in studies out of 1,000. The whole-record nulls and Rf sit near 5% to 6.5%, and on the published plants those comparisons dropped by about 10 to 20 studies at 29 encounters (Ta from 950 to 941) and by about 30 to 60 at 7. The matched nulls sit at 8.5% to 13.5%. The published picture of a null that far above 5% is the bootstrap at 7 encounters, which dropped from 621 to 339. Mp is the sharp case: under the plan's count its honest share was above its nominal share (996 against 992 at 29 encounters, 630 against 572 at 7), because the null was too strict. Under the nearer side that null is too generous, and I expect Mp's honest share to lie below its nominal share.

## What this can and cannot show

These are the same 29 encounters and 44 tags as T-5605, used by many earlier pages. Nothing here is new whales. The shares say how often a comparison calls a silence that was put into these records, at a cut that holds 5% in the same made-up world. A comparison that finds the silence is not shown to find a silence on another species, site or tag. A comparison that misses it is not shown to be useless at another window or another hunt gap.

The strongest limit is the one in "What will be read". The cut is chosen inside the world the study was made in. W0 and W1 are made-up. An analyst with two real tags does not know which of those worlds, or what world between them, the pair sits in. The honest share is an upper bound on a power, not a power the analyst has. The silence deletes buzzes in the two minutes after the cue and leaves clicking as it was. A response that is not that silence is not tested. The early end of a hunt was tested under the plan's count in T-5605 and is not run again here.

`Rf` cannot see a pattern every stranger shares. That limit is T-5605's, and thinning does not remove it. The gate says the thinned reference still holds on these eight cells. It does not say a fresh stranger is a good control for a real pair.

No published finding is rescored. A comparison that is too generous on the null does not make a finding wrong, and one that holds does not make it right. Gap 120 s is outside this task. The click score is not a result.

## Commands

`experiments/tag-bench-plants/plants.py` and `experiments/tag-bench-plants/test_plants.py`. Numpy builds the arrays through the imported bench. The standard library does the counts, the Wilson limits and the file handles. `scipy.stats.t` supplies the tail of `Zt` only, through `runs.student_p`.

```sh
python3 -I experiments/tag-bench-plants/test_plants.py
python3 -I experiments/tag-bench-plants/plants.py --smoke 10 DIR
python3 -I experiments/tag-bench-plants/plants.py --jobs 4
```

`--smoke N DIR` runs the first N studies of each of the eight null cells and each of the sixteen planted cells. The first N studies are the seeds `base` through `base + N - 1` of that cell. It writes the p-values and the seconds each study took into DIR. It does not write `checks.txt` or `plant.txt`. Smoke output is never a result. The seconds are the study's own time when one worker runs it. The smoke command uses one worker unless `--jobs` is also given.

`--jobs K` is the full run. It writes:

- `experiments/tag-bench-plants/checks.txt` — check A, the gate and check B, each line with PASS or FAIL and the counts.
- `experiments/tag-bench-plants/plant.txt` — one header per planted cell, then one line per comparison with the null rate at .05 and its count, the nominal shares at .05 and at .10, the honest share, the cut, and the Wilson limits of the honest share at z = 1.96 and at z = 3.29. The 96 pair lines follow the cells.

The two files do not contain a clock time, a worker count, or a path outside the repository. The same bytes come out for any K. Progress goes to stderr. If A or the gate fails, the command stops before any planted cell and does not write `plant.txt`. If B fails, `plant.txt` is still written and its first line is `CHECK B FAIL`.

## Notes

A rule settled while the program is being written goes here, with the date, before the cell it affects is run.

On 2 January 2027 the supervisor ran the committed full command at commit `fbc3e3be80`, once with `--jobs 12` and once with `--jobs 7`. The two runs wrote the same bytes of `checks.txt` and `plant.txt`. `table.py`, `tables.md` and the result page were written afterwards from those two files. No cell was run again.

Note of 2 January 2027, by the supervisor. `reread.py` and `reread.txt` were added after the page was written: other code that reads `plant.txt` and counts the finds and the thinning classes again. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5645 and T-5645; the header of this plan keeps its placeholders.

Note of 2 January 2027, after a review of the pull request, by the supervisor. No cell changed: the full command was run again after the edits below and wrote the same `checks.txt` and `plant.txt` to the byte, and `table.py` the same `tables.md`. What a review by four agents found and what was done:

- The gate in `check_gate` and the mark in `comparison_line` repeated the rules of `holds_rate` and `not_a_power` inline, so the tests of check C reached only the helpers. Both now call the helpers, and a test calls `check_gate` on made-up cells: eight rates of 83 of 2,000 pass, one rate of 70 fails, and the nearer-side list is the one read.
- A guard in `comparison_line` compared a count with itself and could not fire; it is removed. `_index` was defined and not used; `plant_lines` uses it now.
- `table.py` carried a value nobody read and a check that could not fire; both are removed. Its verdicts on the predictions had no test; `test_table.py` now asserts them on made-up rows.
- Under "Predictions" this plan calls the nearer-side null of `Oh` (213 of 2,000) "stricter" than the plan-count null (145 of 2,000). The word is wrong: it is the more generous null, and it forces the smaller cut. The prediction that rested on it is reported as wrong on the page in any case.
- The supervisor's summaries said that thinning "never raises" the honest share. The output supports less: no pair is classed thinned-higher at z = 3.29; one pair is higher inside the overlap (`Oh`, 993 to 999 of 1,000); and in four pairs with hunts aligned the full list has no honest cut and the thinned one has. The page, the ledgers and the note under the bench now say that.

Note of 2 January 2027, by the supervisor, after a review by the maintainer in #5655. Rule 4 of "What will be read" and the section on limits call an honest share "an upper bound". That is wrong. The honest cut is the largest null p that finds at most 5% of the null studies; a cut just under the next null p finds the same null studies and can find more planted ones. `edge.py` counts it: 5 of the 178 lines with an honest cut find more, by 1 to 4 of 1,000, all of them `Zt`. The rules above are unchanged and no count moved; the page now calls the share a simulation estimate.
