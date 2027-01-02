# Plan: a stranger reference when the cues and the reference are placed differently

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any new cell was run. The matched counts below had already been published. No false-alarm count of a mismatched cell has been computed, and the mean buzz score of a world's cue lists (the `SCORE` lines of the full run) has not been computed.

**A check of methods.** No whale is tested. Nothing here can pass a check of the progress bar. Every cue still comes from a stranger. No real pair of tags of the same encounter is used, and nothing is planted.

## What this asks

An analyst with a real pair of tagged whales has the companion's buzz starts as cues and must place the reference strangers by some rule. The analyst does not know how many hunts the companion shares with the listener. The two rules at hand are the bench's: by the clock (W0) and by hunt number (W1). In made-up studies where the cues come from a world that shares some hunts with the listener and the reference strangers are placed another way, how often does `Rf` call a response when nobody responds?

## The distinction, the unit, the comparison

There is no caller a listener could have heard. The distinction is where the cue list is laid, against where the reference strangers are laid.

- **W0**, from [T-5605](../../tools/tag-onset-bench.md), places a stranger's buzz by the clock (`place_clock`).
- **W1** maps a buzz in the stranger's hunt `k` to the same fraction of the listener's hunt `k` (`place_hunt`). Extra hunts are dropped, not cycled.
- **Lq**, from [T-5690](../tag-world-between/plan.md), locks a share `q`/100 of the stranger's hunts to the W1 rule and leaves the rest on the W0 rule. Draw `a` and draw `b` are two draws of which hunts lock. A hunt locked at 25 stays locked at 50 and at 75.

The cue world is `C`. The reference world is `R`. They are named on every cell.

The score is the bench's buzz score: buzz starts in the 120 s after the cue minus buzz starts in the 120 s before. The window, the hunt rule (a new hunt when the next interval begins more than 480 s after the previous one ends, a hunt when its length is at least 600 s), the 29 qualifying encounters and the 44 tags are those of T-5605. A tag qualifies with at least 50 buzzes. The listener of an encounter is the qualifying tag with the most buzzes, ties by `ind` ascending. The stranger is drawn from the qualifying tags outside that encounter. Nothing is planted. The exposure cut is the full tag (`exposure` false). The prefix grid is built by the bench and is not a cell. It is printed only in the `SCORE` block, as the second setting the means store.

The **unit** is the made-up study. Inside it, the unit is the encounter: one listener and one stranger drawn from outside that encounter. Size 7 draws 7 encounters with replacement. Size 29 uses each of the 29 once. A stranger that places no cue abstains that encounter, as in T-5605.

The **comparison** that answers the question is `Rf`: for each listener, each of 200 chance sets draws a new stranger from that listener's own list, which may be the stranger the study drew. A study is found when p ≤ .05. The count of a band is the nearer-side count of [T-5632](../tag-bench-runs/plan.md), not the bench's far-from-zero count. The other fourteen names in `runs.ORDER` (Zb, Zf, Zs, Zt, Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Mr) are computed because a change in one of them would mean the cues or the record moved. They are a check, not a result. For Zb, Zf, Zs and Zt the count is that comparison's only p. For the other eleven the count is the nearer-side p. The rate at .10 decides nothing.

**Holds**, **too generous** and **too strict** are the words of `tag_onset_bench._rate_word` at rate 0.05. That function calls `tag_onset_bench.wilson` with z = 1.96. The lower limit above 0.05 is `too-generous`. The upper limit below 0.05 is `too-strict`. Otherwise `holds`. On 2,000 studies this function gives `too-strict` for 80 or fewer, `holds` for 81 through 119, and `too-generous` for 120 or more. The program calls the function. It does not re-implement the interval.

## The strongest competing explanations

A high false-alarm count of `Rf` has this competing explanation. The cues sit at a hunt phase the reference strangers do not sit at, so the observed buzz score is off the reference sets before anybody responds. Locking a hunt puts the stranger's buzzes at that stranger's fractions of the listener's same-numbered hunts. A clock placement does not. If the listener's buzzing rises or falls through a hunt, a locked cue list and a clock cue list do not have the same mean, and the band calls a change that nobody made.

A count that stays near 5% has the other explanation. The buzz score does not depend on the hunt phase enough to matter at this size. The published study means of the buzz score, in the matched cells, sit between about −0.001 and about +0.002. A reference band has the spread of other strangers' lists. A shift of a few thousandths of a buzz stays inside that band.

These are explanations of a count on made-up studies. They are not a claim about a whale.

## What was already examined

[#5677](https://github.com/DenisSergeevitch/whales2human/pull/5677) (track T-5677, open, not on this branch) measured seven encounters of this extract in which two different whales were tagged at the same time. On the scale from W0 to W1, five sit between −0.35 and 0.27. Two sit over the middle: one at 0.57 and one at 0.84. The median of the seven is −0.01. That pull request built no world and no reference. The figures choose which made-up levels to read. They are not a result of this task. This plan does not open that pull request's files.

T-5605, buzz score, nothing planted, the bench's own far-from-zero count, `Rf` of 2,000. W0 at size 7 is 105, which holds. W0 at size 29 is 106, which holds. W1 at size 7 is 83, which holds. W1 at size 29 is 89, which holds. The page rounds the same four cells to 5.2%, 5.3%, 4.2% and 4.5%.

T-5632 printed the same seeds again and added the nearer-side count. For a band, that count is the one this task uses. Buzz, no gap, `Rf`, of 2,000: W0 at size 7 is 109, which holds. W0 at size 29 is 105, which holds. W1 at size 7 is 83, which holds. W1 at size 29 is 90, which holds. The same file's click rows and its thinned rows were read and are not cells here. The plan's far-from-zero count of the same four `Rf` cells is 105, 106, 83 and 89 of 2,000. The two counts are not the same number, and check A asks for both.

T-5690 ran the six `Lq` worlds with the reference placed by the same world as the cues. Buzz, no gap, the nearer-side count, `Rf`, of 2,000. At size 29: L25a 111, L25b 102, L50a 94, L50b 103, L75a 102, L75b 96, all hold, and the level word is holds at 0, 25, 50, 75 and 100. The move is does-not-rise. At size 7: L25a 95, L25b 102, L50a 93, L50b 109, L75a 86, L75b 85, all hold, and the level word is holds at every level. The move is does-not-rise. Its page says this is weaker than it looks, because the reference strangers carried the same locks as the cues. That mismatch is this task.

The positions of those worlds, 29 listeners, exposure false, from T-5690. The scale is 0 at the listener's W0 share of cues that fall on a hunt and 1 at its W1 share. L0a and L0b sit at 0 for all 29. L100a and L100b sit at 1 for all 29. L25a median 0.297510, minimum 0.025940, maximum 0.430721. L25b median 0.294061, minimum 0.157695, maximum 0.419780. L50a median 0.538367, minimum 0.237477, maximum 0.670797. L50b median 0.546567, minimum 0.397718, maximum 0.673551. L75a median 0.787792, minimum 0.505001, maximum 0.881916. L75b median 0.776360, minimum 0.694736, maximum 0.875378. On the levels 0, 25, 50, 75 and 100, 0.57 is nearest 50 and 0.84 is nearest 75.

The published study means of the buzz score, gap none, from T-5632's `output.txt`, are the mean of the encounter means across the 2,000 studies. They are not the `SCORE` lines of this task. W0 at size 7 is −0.000356. W0 at size 29 is −0.000696. W1 at size 7 is +0.000723. W1 at size 29 is +0.002241. T-5605's page says the mean buzz score is about zero in both worlds, between −0.001 and +0.002. The click score is not used for a prediction. In W1 it leans by about 3.6 seconds, and a matched `Rf` still holds because the reference has the same lean.

## Where the reference enters

A cell is built exactly as the T-5690 cell of world `C` and that size, on the same seeds, with one change. T-5690 calls `runs._execute`, and `runs.one_study` calls `tag_onset_bench.build_study` when the gap is none. `build_study` fills a row from one world. The lines this task relies on are these, in `tools/tag_onset_bench.py`:

```python
cues = data["cache"][(listener, stranger, world, kind, exposure)]
alt_cues = [data["cache"][(listener, other, world, kind, exposure)] for other in pool]
...
alt_mean = data["means"][(listener, world, kind, exposure)]
```

`world` there is `C`. The program keeps that for the cues, the listener's record, the stranger draw and every comparison other than `Rf`. It then replaces, on each row, the two fields `Rf` can read:

- `alt_cues` becomes the same list of strangers, in the same pool order, read from `data["cache"]` at world `R`, kind `buzz`, the cell's exposure.
- `alt_mean` becomes `data["means"]` at the same listener, world `R`, kind `buzz`, the same exposure.

`R` enters nowhere else. `between.install_worlds` has already stored the six `Lq` worlds, and the four endpoint names, in those same keys. W0 and W1 are the keys `prepare` stores. The program does not edit `tools/`, `experiments/tag-bench-runs/` or `experiments/tag-world-between/`. It imports them and calls their functions.

`Rf` is the only comparison that reads the reference strangers. In `_evaluate_score` the block is:

```python
if row.alt_mean is not None:
    means_alt = row.alt_mean[which]
else:
    means_alt = alt_means_of(arr, row.alt_cues)
pick = rng.integers(0, len(means_alt), size=n_sets)
rf_cols.append(np.asarray(means_alt, dtype=np.float64)[pick])
out["Rf"] = _pack(band_p(obs, _combine(rf_cols)), obs, entered)
```

On a null cell `how` is none, so `build_study` sets `alt_mean` and does not leave it as `None`. `Rf` therefore uses `alt_mean[which]` and does not call `alt_means_of`. The program still fills `alt_cues` from `R`, so the row names one reference world, and so the fallback would be `R` if `alt_mean` were absent. `which` is `buzz` for the result and `click` for the score the bench computes beside it. Both arrays sit in the one `alt_mean` dict, strangers in pool order, `nan` where a stranger placed no cue. The pool length does not depend on the world, so the integers drawn on stream branch 13 are the same sequence the matched cell drew. Only the values change. A `nan` counts as far from zero, as `band_p` already counts it.

No other line in the bench or in `runs.py` reads `alt_cues` or `alt_mean`. Zb, Zf, Zs and Zt read the encounter means of `row.cues`. Ta, Tn, S2, S20 and Ck move `row.cues`. In, Me, Mp and Oh draw controls from `row.cues` and the listener tag. Mr, added by T-5632 on stream branch 14, does the same. Those streams are restarted from the seed and do not read branch 13. The listener arrays `row.buzz` and `row.click` are the tag's own arrays. They are not replaced.

So in a new cell every comparison except `Rf` is expected to print the same count as the published matched cell of cue world `C` and the same size. `Rf` is the only comparison allowed to differ. That is check C. It is also why the other comparisons of a mismatched cell are not a new result: they are the matched cell again.

## The cells

Null studies only. Cue `buzz`. Buzz is the score that is read. No gap rule. Nothing planted. 200 chance sets. The nearer-side count for the eleven bands, and the only count for Zb, Zf, Zs and Zt. Sizes 7 and 29. 2,000 studies per cell. `exposure` false. `busy` false.

40 new cells, in three groups. The matched cells, where `R` equals `C`, are not run as new cells. They are the comparison: W0 and W1 in `experiments/tag-bench-runs/output.txt`, and the six `Lq` worlds in `experiments/tag-world-between/between.txt`.

| Group | Cue world `C` | Reference world `R` | Cells |
| --- | --- | --- | ---: |
| clock reference | L25a, L25b, L50a, L50b, L75a, L75b, W1 | W0 | 14 |
| hunt-number reference | W0, L25a, L25b, L50a, L50b, L75a, L75b | W1 | 14 |
| same level, other locks | L25a, L25b, L50a, L50b, L75a, L75b | the other draw of the same level | 12 |

The other draw of L25a is L25b, and the reverse. The same for 50 and for 75.

A cell uses the seeds of the published cell of its cue world and size. No new seed is used. W0 and W1 take `runs.NULL_BASE`: W0 at size 7 is 0 to 1,999, W0 at size 29 is 2,000 to 3,999, W1 at size 7 is 4,000 to 5,999, W1 at size 29 is 6,000 to 7,999. An `Lq` world takes T-5690's base `300000 + 2000 n`, with `n` counting L25a, L25b, L50a, L50b, L75a, L75b and, inside a world, size 7 then size 29.

| Cue world | Size 7 | Size 29 |
| --- | --- | --- |
| W0 | 0 to 1,999 | 2,000 to 3,999 |
| W1 | 4,000 to 5,999 | 6,000 to 7,999 |
| L25a | 300,000 to 301,999 | 302,000 to 303,999 |
| L25b | 304,000 to 305,999 | 306,000 to 307,999 |
| L50a | 308,000 to 309,999 | 310,000 to 311,999 |
| L50b | 312,000 to 313,999 | 314,000 to 315,999 |
| L75a | 316,000 to 317,999 | 318,000 to 319,999 |
| L75b | 320,000 to 321,999 | 322,000 to 323,999 |

This pairing is deliberate. The mismatched cell and the matched cell of the same cue world and size are the same 2,000 studies, with the same listeners, the same strangers and the same cues. Only the reference differs. The other comparisons must therefore repeat exactly, and a change in `Rf` is the reference alone.

The cost is that a cell and its matched cell are not independent samples. The three reference choices of one cue world share their studies as well: L25a at size 29 is seeds 302,000 to 303,999 in the clock group, in the hunt-number group and in the other-locks group. A high count in all three is one set of studies seen three times. Size 7 and size 29 of one world do not share seeds.

The order of the 40 cells is the group order above, then the cue worlds in the order written in that table, then size 7 before size 29. Inside the other-locks group the cue order is L25a, L25b, L50a, L50b, L75a, L75b, so L25a against L25b comes before L25b against L25a.

## Check A

Before any new cell, the four published cells of T-5632 (W0 and W1, sizes 7 and 29, gap none) are run through this task's own builder with `R` = `C`. Every comparison's counts must equal `experiments/tag-bench-runs/output.txt`. For a band that file has a plan count and a rank count, and both must match. For Zb, Zf, Zs and Zt there is one count. The click score is included where that file prints it, which is the two W0 cells. W1 is buzz only in that file. A `Zb-read` line is not a comparison. A mismatch stops the run before any new cell and before the `SCORE` lines. `checks.txt` is written. `mismatch.txt` is removed if it exists.

The runner is `runs.one_study` and `runs.score_study`, with `runs.install_band` so the bands keep the nearer-side count. The rows are the bench's rows when `R` = `C`, because the replacement reads the same cache entry `build_study` read.

## Check C

On every new cell, every comparison in `runs.ORDER` other than `Rf` must print the same deciding count as the published matched cell of the same cue world and size. The deciding count is the one T-5690 uses: the nearer-side count for a band and for Mr, and the only count for Zb, Zf, Zs and Zt. The matched file is `between.txt` for an `Lq` cue world and `output.txt` for W0 and W1. For W0 the matched file also prints the click score, and check C includes it. For W1 and for `Lq` the matched file prints buzz only. `Rf` may differ, on buzz and on click. If any other comparison differs, the run writes the check, writes no `mismatch.txt` (an older one is removed) and exits with an error. It does not run a later cell.

The comparisons expected to match, and why, are the ones named under "Where the reference enters". They read `row.cues` and the listener tag. They do not read `alt_cues` or `alt_mean`.

## The SCORE lines

Full run only, after check A has passed and before any new cell. No study is run for them. For each of the eight worlds W0, L25a, L25b, L50a, L50b, L75a, L75b and W1, and for each of the two exposure settings stored in `data["means"]`: over the 29 listeners, the mean of the listener's mean buzz score over its strangers' cue lists in that world. A stranger that places no cue is left out, as `_mean_or_nan` leaves it out (`nan`, and the listener mean skips `nan`). The line also gives the smallest and the largest listener value, and the number of listeners that had at least one stranger with a cue.

The cells themselves use exposure false only. Exposure true is the prefix grid T-5605 builds for the exposure cut. It is not a cell. The brief asks for the two settings the means store, so both are printed. The sign prediction below is the exposure-false pair. A listener mean is what `data["means"][(listener, world, "buzz", exposure)]["buzz"]` holds. This is the average score a cue list of that world gets when nobody responds. The gap between the line of `C` and the line of `R` is the reading's named reason for a false alarm. It is a description. It is not a false-alarm count.

## How a group is read

For each group and each size, over the cue levels 0, 25, 50, 75 and 100 that the group has. Level 0 is W0. Level 100 is W1. The clock group has 25, 50, 75 and 100. The hunt-number group has 0, 25, 50 and 75. The other-locks group has 25, 50 and 75.

A level with two draws is too generous if either draw is. It is marked "the draws disagree" if the two draws have different words. If the words differ and neither is too generous, the level word is `disagree`. One draw (level 0 or level 100) has that draw's word, and the draws do not disagree. The same rule, `between.combine_level`, is applied to the new cells and to the matched cells.

Beside each level word, the line prints the matched word at the same cue level: the published `Rf` deciding counts of those cue worlds, combined by the same rule. At size 29 every published `Rf` cell named above holds, so the matched word at every level is holds. The program recomputes that word from the files. It does not hard-code it.

The count used to judge a rise is the new cell's `Rf` count at a one-draw level, and the mean of the two draws at 25, 50 and 75. The series is ordered by distance between the cue level and the reference level, low distance first. For the clock group the reference level is 0, so the order is 25, 50, 75, 100. For the hunt-number group the reference level is 100, so the order is 75, 50, 25, 0. The counts **rise** with that distance when each step is greater than or equal to the step before it and the last count is greater than the first. They **fall** when each step is less than or equal and the last is less than the first. Otherwise they **do not rise**. The other-locks group has no level distance: the reference is the other draw of the same level. Its line is `same-level`, and it is not called a rise or a fall.

The first level at which a group turns too generous walks the group's levels in numeric order, not in distance order. If none is too generous, the line is `none`.

The **headline** is size 29, the clock reference, cue levels 50 and 75. Those are the two levels nearest the two encounters of #5677 that sit over the middle. The question is whether `Rf` is too generous there. Beside it: the same two levels for the hunt-number reference and for the other locks; the first level at which each group turns too generous; and the same reading at size 7.

## What this cannot show

Locking whole hunts is one way of many for two whales to share hunts. The worlds are made-up, and the strangers never shared a sea hour with the listener. Two real encounters set the target levels. A reference that holds here is not shown to be safe on a real pair. One that fails here at a level real pairs reach has a named reason to be distrusted there. The cells are null cells: nothing here says how often any reference finds a real response. The three reference choices are read on the same studies.

## Predictions

Written from the published cells above, before any run of this task. Each line is made-up studies, buzz score, no gap, 2,000 studies, the nearer-side count of `Rf`. The two draws of a level are predicted to share the word, so the level is not marked as disagreeing.

**Clock reference, size 29, `R` = W0.** At cue level 25, `Rf` holds. At 50, `Rf` holds. At 75, `Rf` holds. At 100, cue world W1, `Rf` holds. The count does not rise with the distance from W0. The first too-generous level is none.

**Hunt-number reference, size 29, `R` = W1.** At cue level 0, cue world W0, `Rf` holds. At 25, `Rf` holds. At 50, `Rf` holds. At 75, `Rf` holds. The count does not rise with the distance from W1. The first too-generous level is none.

**Other locks, size 29.** At 25, `Rf` holds. At 50, `Rf` holds. At 75, `Rf` holds. There is no level distance to rise along.

**Size 7, one line each.** Clock reference: `Rf` holds at 25, 50, 75 and 100, the count does not rise with distance from W0, and the first too-generous level is none. Hunt-number reference: `Rf` holds at 0, 25, 50 and 75, the count does not rise with distance from W1, and the first too-generous level is none. Other locks: `Rf` holds at 25, 50 and 75.

**At 50 and at 75, all three references hold,** at size 29 and at size 7. The headline answer is that `Rf` is not too generous at size 29, clock reference, levels 50 and 75.

**The sign of the gap.** On the exposure-false `SCORE` lines, the line of W1 minus the line of W0 is positive. W1 sits above W0.

Reasons.

- The published buzz-score study means of W0 are negative and those of W1 are positive, at size 7 and at size 29, and all four are within 0.003 of zero. The `SCORE` line is the mean, over the same 29 listeners, of the mean over strangers of that same per-list score. A study mean is one stranger drawn uniformly from that list. Four samples with the same sign are the reason for a positive gap. This fails if the all-stranger means average the other way.
- Matched `Rf` already holds in every published cell used here, from 83 to 111 of 2,000. The reference sets are themselves means of stranger lists, so they have spread. A shift of a few thousandths of a buzz, which is the whole published gap between W0 and W1, does not by itself push a count that sits near 100 of 2,000 across 120. The phase effect that makes `In` too generous in W1 (335 of 2,000 at size 29) moves a cue inside one record. It does not, on the published means, move a whole stranger list off another stranger list. The same reason covers the intermediate levels, both sizes, and the other locks, where the two draws lock the same share and the expected scores should be closer still.
- The count is predicted not to rise, rather than to fall, because T-5690's monotone prediction for matched `Rf` was wrong: the size-29 series 105, 106.5, 98.5, 99, 90 does not fall under this plan's rule. Sampling noise of a 5% count of 2,000 is about 10 studies. A real slope of that size will not be monotone either. This prediction fails if the distance-ordered series is a rise under the rule above. The word `holds` fails if either draw at that level is 120 or more of 2,000, or 80 or fewer.

## Commands

```sh
python3 -I experiments/tag-ref-mismatch/test_mismatch.py
python3 -I experiments/tag-ref-mismatch/mismatch.py --smoke N DIR [--jobs K]
python3 -I experiments/tag-ref-mismatch/mismatch.py --jobs K
```

The full command runs check A, then the `SCORE` lines, then the 40 cells with check C. It writes `experiments/tag-ref-mismatch/checks.txt` and, only when every check has passed, `experiments/tag-ref-mismatch/mismatch.txt`. The bytes do not depend on `K`: a study is a function of its seed, and the studies of a cell are counted in seed order. On a failed check the result file is removed, including an older one, and the process exits with an error. `--smoke N` runs the first N studies of the four matched cells and of the 40 new cells, writes `DIR/smoke.txt` only, and does not write a false-alarm count of a cell.

One study is one seed. The encounter draw and the stranger draw are stream 0 of `tag_onset_bench.generator`, the same draw `build_study` uses. The chance sets restart their own streams from that seed, as `evaluate` does.

Note of 2 January 2027, by the supervisor, before the full command was run. [`recount.py`](recount.py) is a second count of `Rf` written from this plan without reading `mismatch.py`: it takes the records and the cue lists from the bench and does the score of a list, the draw of listeners and strangers, the 200 reference sets and the nearer-side count itself. Before the run it was checked only on the sixteen published matched cells, and it gave each published count (W0 109 and 105, L25a 95 and 111, L25b 102 and 102, L50a 93 and 94, L50b 109 and 103, L75a 86 and 102, L75b 85 and 96, W1 83 and 90, sizes 7 and 29). It will be run on the 40 new cells after the full command and compared with it cell by cell. One addition to what is printed: for each world, the spread of the list score across a listener's strangers (`SPREAD` lines), beside the mean the `SCORE` lines give. The plan names a gap in the mean as the reason for a false alarm. A reference whose strangers spread less than the cue world's strangers would do the same with no gap in the mean, so the spread is printed too. It is a description, decides nothing, and no prediction above depends on it.


Note of 2 January 2027, after the outputs were read. The supervisor ran the full command at `ddb76edc48`, on 12 processes and on 7. The two runs wrote the same bytes of `checks.txt` and `mismatch.txt`. Check A passed, 90 of 90. Check C passed, 588 of 588. The recount agrees on 40 of 40 cells. `paired.py` was written after the results were seen. It is not in the plan above. `table.py` and the result page were written afterwards from the outputs. No study was run again.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5734 and T-5734; the header of this plan keeps its placeholders. `test_mismatch.py` was corrected after the run: its check that no test writes into the task folder removed `checks.txt` and `mismatch.txt` when they were there, which they were not when it was written; it now compares their bytes before and after. No rule and no count changed.

Note of 2 January 2027, by the supervisor, after a review of the pull request. No rule and no count changed. `mismatch.py`: the function that prints the reading lines lost a discarded first draft and its comments; from the committed counts it prints the same 46 reading lines. Its two small helpers for writing a file and trimming cells are now `between.py`'s own. `test_mismatch.py` gained a test of the real run path (`execute`, `specs_of`): it fails if the builder is not installed or if a study's reference world is its cue world. `table.py`: the explanation column of the gap table gave the gap a sign. The count is two-sided, so a gap of either sign suggests more; the column, its summary and the page are corrected, and the count for the spread ratio alone is added. That column is explanation added after the results and is no part of this plan's reading. With the program as it now stands the supervisor ran the full command once more, on 10 processes: `checks.txt` and `mismatch.txt` came out with the same bytes.
