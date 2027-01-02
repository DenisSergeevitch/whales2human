# Plan: does the stranger reference still find a planted silence when its strangers are placed by hunt number?

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any new cell was run. The counts under "What was already examined" had been read. No study of a new cell has been built, and no count of found studies of a new cell has been computed.

**A check of methods.** No whale is tested. Nothing here can pass a check of the progress bar. Every cue comes from a stranger. No real pair of tags of the same encounter is used.

## What this asks

An analyst with a real pair of tagged whales uses the companion's buzz starts as cues. The reference strangers of `Rf` have to be placed by some rule, and the analyst does not know how many hunts the companion shares with the listener. So the analyst cannot place the strangers the way the cues are placed.

The mismatched-reference bench, [`experiments/tag-ref-mismatch/`](../tag-ref-mismatch/plan.md), planted nothing. In its made-up worlds, strangers placed by hunt number did not make `Rf` too generous in any of 14 cells. That is half of what the analyst needs. This task asks the other half: **when a silence is planted after a share of the cues, how often does `Rf` find it with the strangers placed by hunt number, beside the matched reference that an analyst cannot build and the strangers placed by the clock?**

## The distinction, the unit, the comparison

There is no caller a listener could have heard. The distinction is how the reference strangers are placed, on the same planted study.

- **W0**, from [T-5605](../../tools/tag-onset-bench.md), places a stranger's buzz by the UTC time of day (`place_clock`).
- **W1** maps a buzz in the stranger's hunt `k` to the same fraction of the listener's hunt `k` (`place_hunt`). Hunts the listener does not have are dropped.
- **Lq**, from [T-5690](../tag-world-between/plan.md), places a share `q`/100 of the stranger's hunts as W1 does and the rest as W0 does. Hunt `k` gets `u[k]` from `numpy.random.default_rng([770077, d, i, j]).random(hunts)`. `d` is 0 for draw `a` and 1 for draw `b`. `i` and `j` are the positions of the listener and the stranger in the sorted list of the 44 tag names. The hunt is locked when `u[k] < q/100`.

The **cue world** is `C`. The **reference world** is `R`. Three references are read:

- **matched**: `R` = `C`. Only a simulation can have it. It is the benchmark.
- **hunt number**: `R` = W1.
- **clock**: `R` = W0.

The **unit** is the made-up study. Inside it the unit is the encounter: one listener and one stranger from outside that encounter. Size 7 draws 7 of the 29 encounters with replacement. Size 29 uses each of the 29 once.

The **score** is the bench's buzz score: for a cue at second `c`, buzz starts in `(c, c + 120]` minus buzz starts in `[c - 120, c)`. An encounter's score is the mean over its cues. The observed score of a study is the mean over its encounters that have a cue.

The **comparison** is `Rf`. For each encounter and each of 200 chance sets it draws one stranger from that listener's list, uniformly and with the cue's own stranger allowed, and takes the score of that stranger's cue list on the listener's record. A chance set is the mean over the encounters, leaving out an encounter whose drawn stranger placed no cue.

A study is **found** when the nearer-side p is at most .05 (plus 1e-12). With `low` the chance sets at or below the observed score and `high` those at or above it (1e-12 wide, a set with no cue counts on both sides), `p = min(1, 2 * (min(low, high) + 1) / 201)`. That is `rank.rank_p`, the count of [T-5632](../tag-bench-runs/plan.md) and of #5645. The bench's other count, by distance from zero, is computed and not used.

Records, hunts (gap 480 s, at least 600 s), the 44 tags, the 29 encounters, the choice of listener and the stranger lists (tags with at least 50 buzzes, outside the encounter, in sorted order) are those of [T-5605's plan](../tag-onset-bench/plan.md). The full tag is used (`exposure` false). No gap rule.

## The silence

`tag_onset_bench.plant_counts` with `how="silence"`. The plant reads the cues of world `C`. In the order the encounters were drawn, and inside an encounter in time order, each cue is kept with probability `share` by one `rng.random() < share`. A kept cue deletes every buzz start of the listener in `(c, c + 120]`. Clicking is not touched. Each encounter has its own copy of the record, also when a listener is drawn twice.

The random numbers are `numpy.random.Generator(numpy.random.PCG64((seed * 1000003 + branch * 9176) mod 2^32))`. Branch 0 draws the encounters, then one stranger for each, then the plant. Branch 13 draws the strangers of `Rf`.

## Where the reference world enters

This was read in `tools/tag_onset_bench.py` before this plan was written. In `build_study`:

```python
cues = data["cache"][(listener, stranger, world, kind, exposure)]
alt_cues = [data["cache"][(listener, other, world, kind, exposure)] for other in pool]
if how:
    buzz, click = plant_counts(tag, cues, rng, how, share)
    alt_mean = None
else:
    buzz, click = tag.buzz, tag.click
    alt_mean = data["means"][(listener, world, kind, exposure)]
```

and in `_evaluate_score`, where `arr` is `row.buzz`, here the planted record:

```python
if row.alt_mean is not None:
    means_alt = row.alt_mean[which]
else:
    means_alt = alt_means_of(arr, row.alt_cues)
pick = rng.integers(0, len(means_alt), size=n_sets)
```

So on a planted study `alt_mean` is `None`, and `Rf` scores each reference stranger's cue list on the listener's **planted** record. `R` therefore enters at one place: `row.alt_cues`. The program builds the study once in world `C`, and for each reference replaces `row.alt_cues` by `[data["cache"][(listener, other, R, "buzz", False)] for other in pool]`, in the same pool order. `row.alt_mean` stays `None`, and the program stops if it is not.

`mismatch.retarget` of the mismatched-reference bench is not used. It also sets `row.alt_mean` to `data["means"]` of world `R`. Those are scores on the record **before** the plant. On a planted study they would make `Rf` compare a planted score with unplanted strangers, and the matched cell would no longer be the published one.

What does not change between the references of one study: the listeners, the cue strangers, the cues, the planted record (the same array objects, set read-only once built), and the integers of branch 13. The list has the same length in every world, so the three references draw the **same strangers** in every chance set and differ only in where those strangers' cues lie. That is why the comparison is paired.

The six `Lq` worlds are put into `data["cache"]` by `between.install_worlds`, under the same kind of key.

## The cells

Cue worlds W0, `L50a`, `L50b`, `L75a`, `L75b`, W1. Shares 0.2 and 0.5. Sizes 7 and 29. 1,000 studies per cell, 200 chance sets.

| Cue world | References |
| --- | --- |
| W0 | matched (which is also the clock reference), hunt number |
| `L50a`, `L50b`, `L75a`, `L75b` | matched, hunt number, clock |
| W1 | matched (which is also the hunt-number reference), clock |

That is 16 pairs of cue world and reference, and 64 cells. A **group** is one cue world, share and size: the same 1,000 studies read under its two or three references. There are 24 groups. They run in the order of the cue worlds in the table, then share 0.2 before 0.5, then size 7 before 29. Inside a group the order is matched, hunt number, clock.

## Seeds

W0 and W1 use `runs.PLANT_BASE`, so their matched cells are the published cells of #5645. An `Lq` group uses the seeds `764000 + 1000 n` through `764999 + 1000 n`. `n` counts the worlds `L50a`, `L50b`, `L75a`, `L75b`, inside a world share 0.2 then 0.5, and inside a share size 7 then 29.

| Cue world | 0.2, size 7 | 0.2, size 29 | 0.5, size 7 | 0.5, size 29 |
| --- | --- | --- | --- | --- |
| W0 | 100,000 to 100,999 | 102,000 to 102,999 | 108,000 to 108,999 | 110,000 to 110,999 |
| `L50a` | 764,000 to 764,999 | 765,000 to 765,999 | 766,000 to 766,999 | 767,000 to 767,999 |
| `L50b` | 768,000 to 768,999 | 769,000 to 769,999 | 770,000 to 770,999 | 771,000 to 771,999 |
| `L75a` | 772,000 to 772,999 | 773,000 to 773,999 | 774,000 to 774,999 | 775,000 to 775,999 |
| `L75b` | 776,000 to 776,999 | 777,000 to 777,999 | 778,000 to 778,999 | 779,000 to 779,999 |
| W1 | 104,000 to 104,999 | 106,000 to 106,999 | 112,000 to 112,999 | 114,000 to 114,999 |

The new block 764,000 to 779,999 meets none of these:

| Where | Seeds |
| --- | --- |
| T-5605 | 0 to 27,999, and 100,000 + 2,000 c through + 999 for c = 0 to 15 (the last ends at 130,999) |
| T-5632 | null and silence seeds of T-5605, and 71,007, 71,029, 72,007, 72,029 |
| T-5690 and the mismatched-reference bench | 300,000 to 323,999, and null seeds 0 to 7,999 |
| #5645 | null and silence seeds of T-5605 |
| #5655 | the kept seeds of T-5605, 200,000 to 215,999, and 220,000 to 255,999 |
| T-4217, `experiments/onset-lean/`, `experiments/onset-level/` | 0 to 1,999, 10,000 to 14,999, from 700,000 (2,000), 800,000 to 804,999, 1,000,000 to 1,000,499, and from 2,000,000, 3,000,000, 4,000,000 and 4,100,000 |
| `experiments/onset-flip/`, `experiments/onset-single-clicks/` | 9,900,000 to 9,900,999, 10,000,000 to 15,704,999, 20,000,000 to 23,301,999, from 30,000,000 |

The result page of #5655 gives only its kept seeds and refers to its tables for the rest. The two new ranges come from the seed section of that pull request's plan, read in the committed local branch. A text search of every program, page and text file on this branch for a six-digit number on a line that names a seed or a random generator found none from 762,390 to 782,930. With the stream rule above, the 240,000 stream seeds of the new block (branches 0 to 14) are all different, and none is a stream seed of a tag study of the tasks listed (ranges up to 323,999). That was checked by arithmetic on the integers, before this commit. No study was built for it.

## Check A

First part of the full run. The eight published matched groups (W0 and W1) are run with the matched reference only. The number of studies found by `Rf` must equal the `nominal05` count of the `Rf` line of the cell with `gap=none` in `experiments/tag-bench-plants/plant.txt` of #5645. That file is not on this branch. The program checks against this table:

| Cue world | Share | Size | `Rf` nominal05, of 1,000 | Line of `plant.txt` |
| --- | --- | ---: | ---: | ---: |
| W0 | 0.2 | 7 | 384 | 12 |
| W0 | 0.2 | 29 | 944 | 38 |
| W1 | 0.2 | 7 | 683 | 64 |
| W1 | 0.2 | 29 | 1000 | 90 |
| W0 | 0.5 | 7 | 839 | 116 |
| W0 | 0.5 | 29 | 1000 | 142 |
| W1 | 0.5 | 7 | 994 | 168 |
| W1 | 0.5 | 29 | 1000 | 194 |

A count that differs stops the run. No group is run after it, `checks.txt` is written with the counts, and `power.txt` is removed if it exists. The other count of the same cells, by distance from zero, is published by T-5605 as 399, 952, 687, 1000, 870, 1000, 988 and 1000 in the order of the table, so five of the eight cells tell the two counts apart.

## Check B

On every group, in every study, everything except `Rf` must be the same under each reference. Every study is scored by `runs.score_study` once per reference. For the fourteen comparisons of `runs.ORDER` other than `Rf` (Zb, Zf, Zs, Zt, Ta, Tn, S2, S20, Ck, In, Me, Mp, Oh, Mr), on the buzz score and on the click score, the whole record of the comparison (both p values, the observed score, the number of encounters or cues that entered) must be equal to that of the first reference. So must the observed score and the number of encounters of `Rf` itself. Only the two p values of `Rf` may differ. The check also asks that the group has its 1,000 studies, in seed order. One difference stops the run in the same way as check A: an error, no later group, no `power.txt`.

The other comparisons are computed for this check only. Their counts are not printed.

## What counts as power

Fixed by the brief. A found share is called **power** only where the null cell of the same cue world, reference and size is not too generous. The words are `tag_onset_bench._rate_word` at rate .05 on 2,000 studies with nothing planted: 80 or fewer `too-strict`, 81 to 119 `holds`, 120 or more `too-generous`. Where the null is too generous, the found share is printed and marked `null too generous: not power`. Each draw is its own cell. The null counts are published, nearer side, of 2,000:

| Cue world | Size | Matched | Hunt number | Clock |
| --- | ---: | --- | --- | --- |
| W0 | 7 | 109 holds | 113 holds | the matched cell |
| W0 | 29 | 105 holds | 93 holds | the matched cell |
| `L50a` | 7 | 93 holds | 87 holds | 110 holds |
| `L50a` | 29 | 94 holds | 85 holds | 125 too generous |
| `L50b` | 7 | 109 holds | 97 holds | 124 too generous |
| `L50b` | 29 | 103 holds | 93 holds | 104 holds |
| `L75a` | 7 | 86 holds | 100 holds | 129 too generous |
| `L75a` | 29 | 102 holds | 110 holds | 136 too generous |
| `L75b` | 7 | 85 holds | 83 holds | 101 holds |
| `L75b` | 29 | 96 holds | 87 holds | 101 holds |
| W1 | 7 | 83 holds | the matched cell | 144 too generous |
| W1 | 29 | 90 holds | the matched cell | 117 holds |

Matched counts come from [`output.txt`](../tag-bench-runs/output.txt) of T-5632 (W0, W1) and [`between.txt`](../tag-world-between/between.txt) of T-5690 (`Lq`). The others come from [`mismatch.txt`](../tag-ref-mismatch/mismatch.txt). The program reads those files before it runs a study and stops if a count is missing. A test holds the table above against the files. The null does not depend on the share. The null studies and the planted studies have different seeds.

A null count that holds can still sit above or below 5%. The null count is printed beside every found share.

## How it is read

For every group the program prints:

1. For each reference: the studies found of 1,000, the share with its 95% Wilson limits (z = 1.96), the null count of 2,000 with its word, and `power` or the mark above.
2. The hunt-number reference against the matched one on the same studies: `more` (found under hunt number and not under matched), `fewer` (found under matched and not under hunt number), the difference `more - fewer`, and the exact two-sided binomial p of that split at one half (`paired.split_p` of the mismatched-reference bench; no split, p = 1).
3. The same for the clock reference against the matched one.

The word of a pair is `fewer` or `more`, by the sign of the difference, when p ≤ .05, and `not-told-apart` otherwise. `not-told-apart` does not say the two are equal: the difference is printed beside it. There are 40 pairs (5 cue worlds for each of the two references, 2 shares, 2 sizes). Two of 40 would reach .05 by chance if no reference mattered, so a pair with p ≤ .05/40 is marked too. Groups with the same cue world, share and size share their studies between the two references.

The **headline** is size 7, share 0.2, cue worlds `L50a`, `L50b`, `L75a`, `L75b`: the count under the hunt-number reference beside the matched count, and the difference. Size 7 and the weaker share are the headline because the published matched counts leave room there (384 of 1,000 in W0) and are near the ceiling at 29 (944). A statement about a level (50 or 75) needs the same word in both draws. Otherwise the draws disagree and no statement about the level is made.

Beside the headline: the same at size 29 and at share 0.5, the two endpoint worlds, and the clock reference.

## The strongest competing explanations

**The hunt-number reference finds fewer.** The plain reading is that it costs power. The rival is that it is only stricter: a reference that also finds fewer studies with nothing planted has moved the cut, and an analyst pays for a lower false-alarm rate. The null counts printed beside the shares show whether that rival is open. They do not rule it out, because the null counts carry their own noise (about 10 of 2,000).

**It finds as many.** The rival is that the cell cannot show a loss. At 29 encounters the published matched counts are at 944 and 1,000 of 1,000, and a ceiling hides a difference. At size 7 the rival is noise: if 100 of 1,000 studies change their answer, a difference under about 20 is not told apart.

**It finds more.** The rival is a null that is higher under that reference, by a narrower band or by a band whose centre lies on the other side of the cue world's mean. Where the null is too generous, the found share is not called power at all.

**The reference reads the planted record too.** The silence deletes buzzes that the reference strangers' cues also meet. In the matched world the drawn strangers include the cue stranger itself, at the same places. Under another reference world that list lies partly elsewhere. This is part of what the reference does on a planted study, and it is not separated here.

A found study is two-sided. The program does not print on which side of the band it lies, so a count of found studies can hold some that were found as a rise.

## What was already examined

`Rf`, buzz score, no gap, unless it says otherwise.

- **#5645, planted silence, matched reference, nearer side, of 1,000:** the eight counts of check A. At p ≤ .10: 522, 973, 796, 1000, 910, 1000, 998, 1000 in the order of that table. The honest shares: 345, 931, 683, 1000, 818, 1000, 994, 1000. With the cues thinned at 240 s, at .05: 197, 630, 353, 870, 759, 999, 932, 1000. Its page also gives the other comparisons, which are not used here.
- **T-5605, the same plants, by distance from zero:** the eight counts under check A. The mean observed scores of those cells are −0.060481, −0.061467, −0.093964, −0.095016, −0.116640, −0.120264, −0.172260 and −0.171191, in the same order.
- **#5655, W0, one cue in five, sizes 7, 10, 14, 20, 29:** 384, 479, 662, 822, 944 of 1,000. One cue in ten, W1, the same sizes: 291, 408, 540, 686, 815. One cue in ten, W0, size 29: 452.
- **Nulls of 2,000:** the table above, and the cells of the mismatched-reference bench that are not used here: `L25a` and `L25b` under the clock (83, 97, 113, 106, sizes 7 and 29 of each draw), under hunt number (84, 77, 109, 98), and matched (95, 111, 102, 102), and the twelve cells with the other draw's locks (83, 92, 131, 127, 101, 104, 123, 126, 116, 122, 82, 81).
- **The paired split of those null cells**, [`paired.txt`](../tag-ref-mismatch/paired.txt), found under the named reference and not under the matched one, then the reverse. Hunt number at size 7: W0 41 and 37, `L50a` 25 and 31, `L50b` 25 and 37, `L75a` 33 and 19, `L75b` 26 and 28. At size 29: 26 and 38, 18 and 27, 13 and 23, 27 and 19, 15 and 24. Clock at size 7: `L50a` 49 and 32, `L50b` 49 and 34, `L75a` 61 and 18, `L75b` 53 and 37, W1 84 and 23. At size 29: 57 and 26, 28 and 27, 52 and 18, 38 and 33, 44 and 17.
- **The score of a cue list with nothing planted** (`mismatch.txt` and [`recount.txt`](../tag-ref-mismatch/recount.txt)). Mean over the 29 listeners: W0 −0.000155, `L50a` +0.004220, `L50b` +0.000206, `L75a` +0.003675, `L75b` +0.002966, W1 +0.002772. Mean spread (standard deviation) across a listener's strangers: 0.087017, 0.089378, 0.090135, 0.090815, 0.088655, 0.093493.
- **Where the worlds sit** between W0 (0) and W1 (1), median of 29 listeners, T-5690: `L50a` 0.538, `L50b` 0.547, `L75a` 0.788, `L75b` 0.776.

No planted study of an `Lq` world, and no planted study with a reference that is not matched, has been run by anyone as far as these files show.

## Predictions

Written before any program of this task. They come from one piece of arithmetic on the published means and spreads above, which draws no study. Take the observed score of a study as normal with standard deviation `1.095 * spread(C) / sqrt(size)`, and the band of a reference as `mean(R) ± 1.96 * 1.095 * spread(R) / sqrt(size)`. The effect of the plant in an `Lq` world is taken between that of W0 and that of W1, at the world's position. The factor 1.095 was chosen so that the matched counts of W0 and W1 at share 0.2, size 7 come out near the published 384 and 683 (they come out at 388 and 706). The arithmetic says nothing about the encounters one by one, and it misses one published null: it expects the hunt-number null of W0 at size 7 to be stricter than the matched one, and the published counts are 113 and 109.

Two things act. W1 strangers spread most (0.0935), so the hunt-number band is the widest, which costs power. The centre of the band also differs: a centre above the cue world's own mean helps to find a silence, and one below it hurts.

**The headline, size 7, share 0.2.** Predicted counts of 1,000:

| Cue world | Matched | Hunt number | Difference | Word | Clock | Difference | Word |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| `L50a` | 580 | 530 | −50 | fewer | 555 | −25 | not-told-apart |
| `L50b` | 575 | 575 | 0 | not-told-apart | 600 | +25 | more |
| `L75a` | 660 | 630 | −30 | fewer | 650 | −10 | not-told-apart |
| `L75b` | 675 | 635 | −40 | fewer | 660 | −15 | not-told-apart |

1. **Hunt number against matched, headline.** It finds fewer in `L50a`, `L75a` and `L75b`, by about 30 to 50 of 1,000, and as many in `L50b`. Reason: the widest band, and in `L50a` also a centre 0.0014 below the cue world's own mean; in `L50b` a centre 0.0026 above it offsets the width.
2. **Clock against matched, headline.** The clock reference does not find more, in spite of its higher nulls, except in `L50b`. Reason: its band is narrower, but its centre lies below the mean of `L50a`, `L75a` and `L75b` by 0.003 to 0.004. That puts its extra false alarms on the side of a rise, and a silence is a fall. Under the rule above, `L50b` and `L75a` are `not power` under the clock.
3. **W0 cues against the hunt-number reference, share 0.2, size 7.** A small loss, about 20 of 1,000 (365 beside 384), `not-told-apart`. At size 29, within 10 of the published 944.
4. **W1 cues against the clock reference, share 0.2, size 7.** About 20 more than the published 683, `more`, and not power (null 144 of 2,000).
5. **Size 29.** At share 0.2 every `Lq` cell is at 980 or more under every reference, and no difference from the matched count is larger than 10. At share 0.5 every cell is at 995 or more.
6. **Share 0.5, size 7.** Every `Lq` cell is between 940 and 1,000 under every reference, and no difference is larger than 15. W0 against hunt number loses about 15 (825 beside 839).
7. **Level between the ends.** At size 7, share 0.2, each matched `Lq` count lies between the published 384 (W0) and 683 (W1), and both draws of 75 are above both draws of 50.

**What makes them fail.** In 1 to 4, a word that is not the one written, or a difference more than 25 of 1,000 away from the one written. A matched count in the table fails when it is more than 50 away. In 5 to 7, any cell outside the stated range. A wrong prediction will be reported as wrong.

## What this cannot show

One kind of response, planted by the bench's own rule: a fixed 120 s without a buzz after a share of the cues. Made-up worlds with whole hunts locked. Two draws of which hunts lock. One extract of 29 encounters and 44 tags, used by many earlier pages. The matched reference is not available to an analyst. A found share under a reference whose null rate is off is not power. The share of studies found here is not the power of a field study, and nothing here says that either placement is right for a real pair. Two references that differ by less than about 20 of 1,000 at size 7 are not told apart by this run.

## Commands

```sh
python3 -I experiments/tag-ref-power/test_power.py
python3 -I experiments/tag-ref-power/power.py --smoke N DIR [--jobs K]
python3 -I experiments/tag-ref-power/power.py --jobs K
```

The full command runs check A, then the 24 groups with check B after each. It writes `experiments/tag-ref-power/checks.txt`, and `experiments/tag-ref-power/power.txt` only when every check has passed. Neither file holds a time, a number of processes or a path, and both have the same bytes for any `K`. A failed check returns an error, runs no further group and leaves no `power.txt`, not even an older one.

`--smoke N DIR` runs the first N studies of every one of the 64 cells and writes only to `DIR`: `smoke.txt` with the counts of those N studies, and `time.txt` with the seconds. It is a test that the program runs, not a count of a cell.

The program imports `tools/tag_onset_bench.py`, `experiments/tag-bench-runs/runs.py`, `experiments/tag-world-between/between.py`, `experiments/tag-ref-mismatch/mismatch.py` (its reader of `between.txt`) and `experiments/tag-ref-mismatch/paired.py` (the binomial p), and calls their functions. It changes none of them. One thread is set for the numeric libraries before numpy is loaded, as in the earlier programs.

In the session that writes this plan only the tests and `--smoke 10` are run.

## Notes

A rule settled while the program is written goes here, with the date, before the full command is run.

Note of 2 January 2027, written with the program, after the tests and `--smoke 10` and before the full command. No rule above changed.

- The full command removes an older `power.txt` when it starts, so a crash cannot leave one either.
- The eight matched cells of check A are run first with one reference. They are run again as part of the 24 groups, where they are read beside the other reference.
- Each group is also printed with the mean over its studies of the observed score. It is a description and decides nothing.
- The `HEADLINE` lines repeat the eight pair lines of size 7, share 0.2, cue worlds `L50a` to `L75b`, for both references. The `LEVEL` lines after them say whether the two draws of a level have the same word.
- The full command and the smoke need `--jobs` or `--smoke`. A bare call prints the usage and runs nothing.

- 2 January 2027, by the supervisor, before the full command was run. [`recount.py`](recount.py) is a second count of `Rf` on planted studies, written from this plan without reading `power.py` beyond the names of its cells. It takes the tags, the pools and the cue lists from the bench and does the draw of listeners and strangers, the plant, the score of the planted record, the reference sets and the nearer-side count itself. Before the run it was run on the eight published matched cells only, and it gave each count of the table under "Check A": 384, 944, 839, 1,000, 683, 1,000, 994 and 1,000 of 1,000. It will be run on every cell after the full command and compared with it cell by cell.

Note of 2 January 2027, by the supervisor, after the run. The supervisor ran `power.py --jobs 6` at `3835c69128`: exit 0. Check A passed (the eight published counts came again) and check B passed in all 24 groups. `checks.txt` and `power.txt` are that run. `recount.txt` is the output of `recount.py`, committed before the run, on `power.txt`: its own plant, score, draw of listeners and strangers, reference sets and nearer-side count give the run's `Rf` count in 64 of 64 cells. It does not recount the fourteen other comparisons; check B holds those equal between the references of a group.

Note of 2 January 2027, after the run. [`table.py`](table.py), its tests, [`tables.md`](tables.md) and [the result page](README.md) were written after the run, from `power.txt`, `checks.txt` and `recount.txt`. No study was run again. No rule, prediction or count above was changed. The page labels what it reads beyond this plan.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5741 and T-5741; the header of this plan keeps its placeholders.

Note of 2 January 2027, by the supervisor, after a review of the pull request. No rule and no count changed, and `power.py` is untouched. `test_power.py`: the check that no test touches the committed outputs now compares their bytes, not only that they exist, and a test holds the program's eight published counts against this plan's, written out in the test. `table.py`: its description now says that the `mean=` of a `GROUP` line is checked for its form only. The page's limits no longer state as a rule that a reference with a lower null count finds fewer planted studies: that is the rival this plan names, which the null counts do not rule out and, in `L75a` and with W0 cues at 29 encounters, do not follow. The ledger rows now name the cue worlds their ranges hold for.
