# Plan: false alarms between the clock and locked hunts

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any new cell was run. The W0 and W1 counts below had already been published. The six worlds in between had not been built, and no false-alarm count of one of them has been computed.

**A check of methods.** No whale is tested. Nothing here can pass a check of the progress bar. Every cue still comes from a stranger. No real pair of tags of the same encounter is used.

## What this asks

The bench's comparisons behave very differently in W0 and in W1. A real pair of whales that hunt together sits between the two. In made-up worlds at one quarter, one half and three quarters of the way from W0 to W1, which of the usual comparisons still give about 5% false alarms when nobody responds?

## The distinction, the unit, the comparison

There is no caller a listener could have heard. The distinction is where a stranger's buzz start is laid on the listener's grid.

- **W0**, from [T-5605](../../tools/tag-onset-bench.md), places the stranger's buzz by the clock (`place_clock`).
- **W1** maps a buzz in the stranger's hunt `k` to the same fraction of the listener's hunt `k` (`place_hunt`). Extra hunts are dropped, not cycled.
- **Lq**, defined below, locks some of the stranger's hunts to the W1 rule and leaves the rest on the W0 rule.

The score is the bench's buzz score: buzzing in the 120 s after the cue minus buzzing in the 120 s before. The window, the hunt rule (gap 480 s, hunt at least 600 s), the 29 qualifying encounters and the 44 tags are those of T-5605. Nothing is planted. The exposure cut is built, so the worlds can be checked against the bench, and it is not a cell.

The **unit** is the made-up study. Inside it, the unit is the encounter: one listener and one stranger drawn from outside that encounter. Size 7 draws 7 encounters with replacement. Size 29 uses each of the 29 once. A stranger that places no cue abstains that encounter, as in T-5605.

The **comparison** is each name in `runs.ORDER` of [T-5632](../tag-bench-runs/plan.md): Zb, Zf, Zs, Zt, Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Rf, Mr. None is left out. The reason is under "Who reads the world's name". For Zb, Zf, Zs and Zt the count is that comparison's only p. For the other eleven the count is the nearer-side p, the rank column of T-5632. A study is found when p ≤ .05. The rate at .10 decides nothing.

**Holds**, **too generous** and **too strict** are the words of `tag_onset_bench._rate_word` at rate 0.05. That function calls `tag_onset_bench.wilson` with z = 1.96. The lower limit above 0.05 is `too-generous`. The upper limit below 0.05 is `too-strict`. Otherwise `holds`. On 2,000 studies this function gives `too-strict` for 80 or fewer, `holds` for 81 through 119, and `too-generous` for 120 or more. The program calls the function. It does not re-implement the interval.

## The strongest competing explanations

A high false-alarm count, in a world that locks hunts, has this competing explanation. The control no longer shares the listener's hunt phase. A locked buzz sits at the stranger's fraction of hunt `k`. A circular shift (Ta, Tn, S2, S20), a clock nudge (Ck), a turn inside the segment (In), another second of the same third (Me, Mp, Mr) or the same fraction of another hunt (Oh) can leave that fraction. The cue score is then not a typical control score, and the comparison calls a change that nobody made.

A low count has the other side of that explanation. The control still shares the phase, or it never used the phase. Rf draws another stranger placed by the same rule, so with nothing planted the cue and the reference stay exchangeable. A move of 2 to 20 minutes (Ck) can stay inside a long hunt. Zs and Zt can also sit low when the encounter mean is near zero: the sign test needs a large majority, and the t-test uses the spread of the encounters.

These are explanations of a count on made-up studies. They are not a claim about a whale.

## What was already examined

The open next step of T-5605, in `LOG.md`, asks for a world between the clock and hunts locked by number, built from how the hunts of real companions overlap. This task builds the made-up half of that step. It does not measure a real pair.

[#5677](https://github.com/DenisSergeevitch/whales2human/pull/5677) (track T-5677, open, not on `main`) measured, on the seven encounters of this extract that hold two different whales tagged at the same time, the share of one whale's buzz starts that fall inside a hunt of the other. The scale sets 0 at the listener's mean share over the bench's strangers in W0 and 1 at its share in W1. Five encounters sit between −0.35 and 0.27. Two sit over the middle: `sw19_241a` at 0.57 and `sw19_259b` at 0.84. The median of the seven is −0.01. That pull request built no world. The figures are a description on used dates. They choose which made-up levels to read. They are not a result of this task.

The published null cells that this plan uses are the four cells of T-5632 with no gap between cues, nothing planted, buzz score, 2,000 studies. T-5632 printed them from the same seeds as T-5605, and its check said the thirteen bench comparisons match `experiments/tag-onset-bench/output.txt` and `experiments/tag-onset-bench/rank.txt`. Mr and Zt belong to T-5632. The numbers below are the nearer-side count where T-5632 prints one, and the only count for Zb, Zf, Zs and Zt. They are buzz, gap none.

W0, size 7, seeds 0 to 1,999, of 2,000:

| | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Rf | Mr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Found | 288 | 79 | 48 | 81 | 123 | 123 | 125 | 119 | 148 | 120 | 268 | 167 | 189 | 109 | 256 |
| Word | too generous | too strict | too strict | holds | too generous | too generous | too generous | holds | too generous | too generous | too generous | too generous | too generous | holds | too generous |

W0, size 29, seeds 2,000 to 3,999, of 2,000:

| | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Rf | Mr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Found | 150 | 98 | 57 | 86 | 121 | 117 | 129 | 123 | 149 | 114 | 270 | 171 | 213 | 105 | 222 |
| Word | too generous | holds | too strict | holds | too generous | holds | too generous | too generous | too generous | holds | too generous | too generous | too generous | holds | too generous |

W1, size 7, seeds 4,000 to 5,999, of 2,000:

| | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Rf | Mr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Found | 274 | 83 | 36 | 75 | 182 | 184 | 188 | 194 | 103 | 170 | 284 | 247 | 152 | 83 | 293 |
| Word | too generous | holds | too strict | too strict | too generous | too generous | too generous | too generous | holds | too generous | too generous | too generous | too generous | holds | too generous |

W1, size 29, seeds 6,000 to 7,999, of 2,000:

| | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Rf | Mr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Found | 123 | 82 | 47 | 77 | 156 | 163 | 165 | 158 | 81 | 335 | 261 | 236 | 135 | 90 | 247 |
| Word | too generous | holds | too strict | too strict | too generous | too generous | too generous | too generous | holds | too generous | too generous | too generous | too generous | holds | too generous |

The same file also prints the click score for the two W0 cells, and it prints thinned cells at 240 s and at 120 s. Those counts were read. They are not cells of this task. T-5605's other null cells (W0s, the exposure cut, hunt ends, the busy minute) were not used to choose a word below. Their seeds are in the seed table so the new seeds miss them.

## The worlds

Six new worlds: `L25a`, `L25b`, `L50a`, `L50b`, `L75a`, `L75b`. The check also builds `L0a`, `L0b`, `L100a`, `L100b` and does not score them.

For a listener and a stranger, every hunt `k` of the stranger gets one uniform number `u[k]`. It is drawn once from `numpy.random.default_rng([770077, d, i, j]).random(n)`, where `n` is the number of hunts of the stranger, `d` is 0 for draw `a` and 1 for draw `b`, and `i`, `j` are the positions of the listener and the stranger in the sorted list of all 44 tag names (`ind`, ascending). The same `u` serves every level. A hunt locked at 25 is locked at 50 and at 75.

Hunt `k` is locked in `Lq` when `u[k] < q / 100`. `numpy` draws from the half-open interval `[0, 1)`, so at `q = 0` no hunt is locked and at `q = 100` every hunt is locked.

A buzz is taken from `stranger.events`, in that order, which is the order `cue_indices` uses. Kind is `buzz`.

- A buzz whose hunt index is below 0 is dropped, as `cue_indices` drops it.
- A buzz of a locked hunt is placed by `place_hunt(raw, hunt, stranger, listener)`.
- A buzz of any other hunt is placed by `place_clock(second, listener)`.
- A placement that returns `None` is dropped. That is the bench's window, and it is also `place_hunt` refusing a hunt the listener does not have, a hunt of zero length, or a bad index.
- The kept indices are sorted with a stable argsort, as `cue_indices` sorts them, and stored as `int32`.

At `q = 0` the list equals the bench's W0 list, cue for cue. At `q = 100` it equals the bench's W1 list. Both draws, because the endpoint does not depend on `u`.

The listener for `exposure` false is the full tag. The listener for `exposure` true is the prefix tag when T-5605 built one, and the full tag otherwise. Hunts keep their numbers on the prefix, and a cue whose window does not fit the shorter grid is dropped. That is `prepare` in `tools/tag_onset_bench.py`.

The cache key is `(listener, stranger, world, "buzz", exposure)`, the key `build_study` reads. The means are built as `prepare` builds them: for each listener, each world, kind `buzz` and both exposure settings, the mean of `tag.buzz` and of `tag.click` at the placed cues, strangers in pool order, and `nan` when a stranger places no cue. The new arrays are marked not writeable, as `prepare` marks the bench's arrays.

## Who reads the world's name

No comparison reads the world's name to place a control. Three places read a name, and none of them is a reason to drop a comparison.

1. `tag_onset_bench._place`, the branch on `W0`, `W0s` and `W1`. Only `cue_indices` calls it. A new world does not call it. The world calls `place_clock` or `place_hunt` for that buzz's own hunt. An unknown name would raise there, and that line does not run.

2. `tag_onset_bench.build_study`, where `spec["world"]` is the key into `data["cache"]` and `data["means"]`. There is no branch on the string. Filling those keys the way `prepare` fills W0 and W1 is the reading. Rf then draws one stranger mean from that world's means. The drawn stranger and the rest of the pool were placed by the same locks, so with nothing planted they stay exchangeable. That is the right reading of Rf. The shifts, the turn, the matched third, the other hunt, Mr and the four readings against zero never see the name. They see the cue indices and the listener tag.

3. `runs._null_scores`, the branch `if cell["world"] == "W0"`. It chooses whether T-5632 prints the click score. It does not place a control. This task prints the buzz score for every comparison in every world. The click score is still computed, because the bench scores both from one call, and check A reads it where the published file prints it. It is not a result for a new world.

## Check W

`worlds` builds the four endpoint worlds and the six new worlds. It runs no study. It stops unless every cue array equals the bench's own array: `L0a` and `L0b` against W0, `L100a` and `L100b` against W1, for every listener, every stranger, kind `buzz`, and both exposure settings. A mismatch is written and the command exits before the positions.

It then prints, for each of the ten worlds, the position of each of the 29 listeners, and the median, the minimum and the maximum over the listeners that have a position.

The share `s(world)` is the mean over the listener's strangers of the share of placed buzz cues that fall on a hunt of the listener. The cue list is the full tag, exposure false. A cue falls on a hunt when `listener.hunt_index[cue] >= 0`. A stranger that places no cue is left out of the mean. The bench's own W0 and W1 lists supply `s(W0)` and `s(W1)`. The position is `(s(world) − s(W0)) / (s(W1) − s(W0))`. If `s(W1) = s(W0)`, that listener is `undefined` and is left out of the median, the minimum and the maximum. The median is the middle of the sorted values (29 is odd, so it is one listener).

This is the scale of #5677. It says how far each made-up world sits from W0. It is not a result about whales. After a passing check W, `L0` is at 0 and `L100` is at 1 for every listener whose denominator is not zero, because the cue lists are the same lists.

## Cells

Null studies only. Nothing planted. Cue `buzz`. Buzz score. No gap rule. Cues as they are. 200 chance sets. The nearer-side count for the bands, and the only count for Zb, Zf, Zs and Zt. Sizes 7 and 29. 2,000 studies per cell.

Twelve new cells. `n` counts the worlds in the order `L25a`, `L25b`, `L50a`, `L50b`, `L75a`, `L75b`, and inside a world the size 7 then the size 29. The seeds of cell `n` are `300000 + 2000 * n` through `301999 + 2000 * n`.

| n | World | Size | Seeds |
| ---: | --- | ---: | --- |
| 0 | L25a | 7 | 300,000 to 301,999 |
| 1 | L25a | 29 | 302,000 to 303,999 |
| 2 | L25b | 7 | 304,000 to 305,999 |
| 3 | L25b | 29 | 306,000 to 307,999 |
| 4 | L50a | 7 | 308,000 to 309,999 |
| 5 | L50a | 29 | 310,000 to 311,999 |
| 6 | L50b | 7 | 312,000 to 313,999 |
| 7 | L50b | 29 | 314,000 to 315,999 |
| 8 | L75a | 7 | 316,000 to 317,999 |
| 9 | L75a | 29 | 318,000 to 319,999 |
| 10 | L75b | 7 | 320,000 to 321,999 |
| 11 | L75b | 29 | 322,000 to 323,999 |

The block 300,000 to 323,999 meets none of these seeds, which are the ones found on `main`.

| Where | Seeds | What they are |
| --- | --- | --- |
| T-5605 | 0 to 27,999 | Fourteen blocks of 2,000: the four null cells, W0s, the exposure cut, hunt ends, the busy minute |
| T-5605 | 100,000 + 2,000 c through + 999, c = 0 to 15 | Planted cells, 1,000 studies. The last block is 130,000 to 130,999 |
| T-5632 | 0 to 1,999, 2,000 to 3,999, 4,000 to 5,999, 6,000 to 7,999 | The same null seeds, reused for every cue list |
| T-5632 | 100,000 to 100,999, 102,000 to 102,999, 104,000 to 104,999, 106,000 to 106,999, 108,000 to 108,999, 110,000 to 110,999, 112,000 to 112,999, 114,000 to 114,999 | Silence plants |
| T-5632 | 71,007, 71,029, 72,007, 72,029 | Normal samples for the t-test and the bootstrap reference, not study seeds |
| T-4217 | 0 to 1,999, and 10,000 to 10,499 | Onset bench, null and planted |
| `tools/onset_bench.py` | from 10,000 | Redrawn studies in the tool's own check |
| `experiments/onset-level/` | 10,000 to 14,999, 800,000 to 804,999, 2,000,000 to 2,003,999, 3,000,000 to 3,003,999 | A second program's seeds |
| onset-flip, as named in `experiments/onset-single-clicks/single.py` | through 15,704,999 | Earlier single-click seeds |
| onset-single-clicks | 20,000,000 to 23,301,999, and 30,000,000 upward | Version 1 and version 2 |
| `experiments/echo-chain/` | `Random(30000000 + ...)` | A different generator, and a different integer |

300,000 to 323,999 sits after T-5605's last plant seed (130,999) and before the onset-level block at 800,000. 3,000,000 and 30,000,000 are not in this block.

## Check A

The four published null cells of T-5632, W0 and W1 at sizes 7 and 29, gap none, are run again through this task's runner on their own seeds. The runner is `experiments/tag-bench-runs/runs.py`: `one_study` and `run_list`, with `install_band` so the bands keep the nearer-side count. For each comparison, the count at .05 must equal `experiments/tag-bench-runs/output.txt`. For a band that file has a plan count and a rank count; both must match. For Zb, Zf, Zs and Zt there is one count. The click score is included where that file prints it, which is the two W0 cells. A mismatch stops the run before any new cell. The file `checks.txt` is written. `between.txt` is not.

## How a level is read

For each comparison and each size, the levels are 0, 25, 50, 75 and 100. Level 0 is the published W0 cell above. Level 100 is the published W1 cell. Levels 25, 50 and 75 are the two draws.

A level with two draws is too generous if either draw is. It is marked "the draws disagree" if the two draws have different words. If they disagree and neither word is too generous, the level is not too generous, and both words are printed.

The count used to judge a rise is the published count at 0 and at 100, and the mean of the two draws' counts at 25, 50 and 75. The counts **rise** with the level when each step is greater than or equal to the step before it and the count at 100 is greater than the count at 0. They **fall** when each step is less than or equal and the count at 100 is less than the count at 0. Otherwise they **do not rise**.

The **headline** is size 29. It names the comparisons that are not too generous at 50, and those that are not too generous at 75. Those two levels are the ones nearest the two encounters of #5677 that sit over the middle (0.57 and 0.84). Beside it: the first level at which each comparison turns too generous, or `none`, and whether the counts rise, fall, or do not rise.

## Predictions

Written from the published size-29 cells only. The path from W0 to W1 is taken as a mixture: a locked hunt contributes the W1 behaviour and an unlocked hunt the W0 behaviour, in proportion to `q`. That is the claim a mixed cue list can break. Each prediction is for made-up studies of size 29, buzz, no gap, 2,000 studies. The word is the level word. The two draws are predicted to share it.

| Comparison | At 0, of 2,000 | At 100, of 2,000 | Word at 50 | Word at 75 | Counts | First too generous |
| --- | --- | --- | ---: | --- | --- | --- |
| Zb | 150, too generous | 123, too generous | too generous | too generous | fall | 0 |
| Zf | 98, holds | 82, holds | holds | holds | fall | none |
| Zs | 57, too strict | 47, too strict | too strict | too strict | fall | none |
| Zt | 86, holds | 77, too strict | holds | too strict | fall | none |
| Ta | 121, too generous | 156, too generous | too generous | too generous | rise | 0 |
| Tn | 117, holds | 163, too generous | too generous | too generous | rise | 25 |
| S2 | 129, too generous | 165, too generous | too generous | too generous | rise | 0 |
| S20 | 123, too generous | 158, too generous | too generous | too generous | rise | 0 |
| Ck | 149, too generous | 81, holds | holds | holds | fall | 0 |
| In | 114, holds | 335, too generous | too generous | too generous | rise | 25 |
| Me | 270, too generous | 261, too generous | too generous | too generous | fall | 0 |
| Mp | 171, too generous | 236, too generous | too generous | too generous | rise | 0 |
| Oh | 213, too generous | 135, too generous | too generous | too generous | fall | 0 |
| Rf | 105, holds | 90, holds | holds | holds | fall | none |
| Mr | 222, too generous | 247, too generous | too generous | too generous | rise | 0 |

Reasons.

- **Ta, S2, S20, Mp, Mr** are too generous at both published ends, and the W1 count is the higher one. A mixture stays too generous, and the count rises. Ta at W0 is 121 of 2,000, three studies over the line, so this is the rise that can fail first.
- **Tn and In** hold at W0 (117 and 114 of 2,000) and are too generous at W1 (163 and 335). The W1 excess is the hunt fraction: a shift or a turn leaves it. A quarter of that excess is already more than the three or six studies those two need to cross 120 of 2,000. They are too generous at 50 and at 75, and the first level is 25. This fails if a mixed list keeps the W0 count until half the hunts are locked.
- **Zb, Me, Oh** are too generous at both ends, and the W1 count is the lower one, still at or above 123 of 2,000. A monotone path stays too generous. Zb's W1 count (123 of 2,000) is the one that can fall into `holds` if the path is not monotone. Me barely moves (270 to 261). Its excess is the runs of cues, and this task does not thin, so the excess is predicted at every level.
- **Ck** is too generous at W0 (149 of 2,000) and holds at W1 (81 of 2,000). A nudge of 2 to 20 minutes leaves a clock-placed cue inside whatever diel pattern made W0 high, and it stays inside a locked hunt. Half way, the linear mixture is 115 of 2,000, which holds. At 75 it is 98 of 2,000, which holds. The count falls. The first level is 0, because the clock end is already too generous.
- **Zf and Rf** hold at both ends (98 and 82; 105 and 90). Rf stays exchangeable because the reference uses the same locks. Zf's sign flips hold while the mean is near zero. Both are predicted to hold at 50 and at 75. The counts fall. Neither turns too generous.
- **Zs** is too strict at both ends (57 and 47 of 2,000). The sign test stays too strict on a mean near zero. It does not turn too generous.
- **Zt** holds at W0 (86 of 2,000) and is too strict at W1 (77). The linear mixture at 50 is about 81 or 82 of 2,000, which holds, and at 75 is about 79, which is too strict. The count falls. Zt does not turn too generous. The call at 50 is the edge: 81 holds and 80 is too strict.

**Positions.** The median over the 29 listeners, for each draw of `L25`, `L50` and `L75`, is within 0.05 of 0.25, 0.50 and 0.75. A hunt is locked with chance `q`, and the position is the cue-weighted mixture of the clock share and the hunt share. Equal buzzes per hunt would put the median on `q`. This fails if the median of either draw sits more than 0.05 away from the level, which is what a strong hunt-size bias or the dropped extra hunts would do.

**Headline, if these words are right.** At size 29 the comparisons that are not too generous at 50 are Zf, Zs, Zt, Ck and Rf. The same five are not too generous at 75, with Zt too strict rather than holding. Every other comparison is too generous at both of those levels.

## What would make a prediction fail

A word at 50 or at 75 that is not the word in the table. A first level that is not the level in the table. A rise, a fall, or a failure to rise that is not the one in the table. Two draws with different words, where a single word was predicted. A median position more than 0.05 from the level, on either draw.

The mixture can fail in a named way. Cues from locked and unlocked hunts share one encounter mean, and a control is drawn on that mixed list. The p of the mixture is not the mixture of the p's. A comparison can jump at a low `q`, or stay at its W0 count until `q` is high.

## What this cannot show

Locking whole hunts is one way of many to sit between the two worlds. Real companions may share parts of every hunt instead. Two real encounters set the target, and #5677 is a description on used dates. The worlds are made-up, and the strangers never shared a sea hour with the listener. A comparison that holds here is not shown to be safe on real pairs. One that fails here at a level real pairs reach has a named reason to be distrusted there.

## Commands

The program is `experiments/tag-world-between/between.py`. It imports the bench and `experiments/tag-bench-runs/runs.py` and calls their functions. The tests are `experiments/tag-world-between/test_between.py`, on made-up records, with no extract.

```sh
python3 -I experiments/tag-world-between/test_between.py
python3 -I experiments/tag-world-between/between.py worlds
python3 -I experiments/tag-world-between/between.py --smoke N DIR --jobs K
python3 -I experiments/tag-world-between/between.py --jobs K
```

`worlds` writes `experiments/tag-world-between/worlds.txt` and runs no study. `--smoke N` runs the first N studies of each of the 16 cells (the four published cells and the twelve new ones) and writes only under `DIR`. `--jobs K` runs check A and then the twelve cells. It writes `checks.txt` and `between.txt`. Those two files contain no timing and no job count, and they are the same bytes for any K. Studies are ordered by seed. One thread is set for the numeric libraries before they are loaded, as in T-5632.

The full command is not part of the session that writes this plan. Check A can fail. If it fails, the twelve cells are not run.

## Note, 2 January 2027

The supervisor ran `python3 -I experiments/tag-world-between/between.py --jobs 12` and the same command with `--jobs 7` at commit `9143fab3e9`. Both exited 0. `checks.txt` and `between.txt` were the same bytes either way. Check A passed, 90 of 90. The supervisor also ran `worlds` and `recount.py`. The recount matched all 2,296 cue lists of each of the six worlds, all 174 positions were the printed ones, and the locks are nested. `table.py` and the result page were written afterwards from those outputs. No study was run again.

Note of 2 January 2027, by the supervisor, after the results were seen. `draws.py` and the section "Are two draws enough?" of the page are not in this plan. They compare the two draws of each level with the spread two samples of one rate would have. The reading rule above is unchanged, and the page keeps the words it gives.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5690 and T-5690; the header of this plan keeps its placeholders.

Note of 2 January 2027, by the supervisor, after a review. Two functions that nothing in `between.py` called were removed (`level_too_generous`, `_world_name`), and the full command was run again: the same bytes of `checks.txt` and `between.txt`. The tests now call the functions the run uses: the reading with its headline, check A with a count that does not come back, and check W with one list that differs. `draws.py` no longer writes its own output file; it prints three decimals and the two draws added together. No rule above changed.

Note of 2 January 2027, by the supervisor, after a second review. `draws.py` now divides by the spread of one common rate, sqrt(2 n p (1 − p)) with p = (ka + kb) / (2 n), which is what its text said; it had used each draw's own rate. No mark changed, and the ratios moved in the third decimal. `between.py` did not change. The tests now give the plan's count and the nearer-side count different values, and call the full command with a failing check A to see that no new cell runs and no `between.txt` is left.
