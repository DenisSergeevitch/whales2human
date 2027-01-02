# Plan: at an equal false-alarm rate, does the stranger reference placed by hunt number find a planted silence as often as the matched one?

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any p value of this task was computed. The counts under "What was already examined" had been read. No point of an operating curve has been computed here. The only points known are those that published counts give.

**A check of methods.** No whale is tested. Nothing here can pass a check of the progress bar. Every cue comes from a stranger. No real pair of tags of the same encounter is used.

## What this asks

An analyst with a real pair of tagged whales uses the companion's buzz starts as cues. The reference strangers of `Rf` have to be placed by some rule, and the analyst does not know how many hunts the two whales share. [T-5741](../tag-ref-power/README.md) planted a silence in made-up studies and read `Rf` at p ≤ .05 with the strangers placed three ways. At 7 encounters and a silence after one cue in five, strangers placed by hunt number found fewer planted studies than strangers placed as the cues are (the matched reference) in three of four made-up worlds.

That was read at the nominal cut. The references also had different null counts, so "fewer" there can mean "less able" or only "stricter". This task asks: **held to the same false-alarm rate, estimated on null studies of the same world and size, does the hunt-number reference find the planted silence less often than the matched reference, and does the clock reference?**

Pull request #5645 (track T-5645, open, not on this branch) held cells to an "honest cut": the largest null p that finds at most 5% of the null studies. With p on a grid of 200 chance sets, two cells cut by that rule can sit at different achieved null rates, and the found share moves with the grid. The reading below interpolates to one null rate for that reason.

## The distinction, the unit, the comparison

There is no caller a listener could have heard. The distinction is how the reference strangers are placed, on the same made-up study.

**Where the cues lie.** A cue is a buzz start inside a hunt of a stranger, a tag of another encounter. It is placed on the listener's record. All times are on a grid of whole seconds; a time is rounded to the nearest second, halves up. A cue stays only when its second `c` has `120 ≤ c ≤ length - 121` on the listener's grid.

- **W0**, from [T-5605](../../tools/tag-onset-bench.md) (`place_clock`): the same UTC time of day. Of the days that keep the cue on the grid, the second closest to the middle of the listener's record is taken, the earlier one in a tie.
- **W1** (`place_hunt`): a buzz in the stranger's hunt `k` goes to the same fraction of the listener's hunt `k`. Hunts the listener does not have are dropped.
- **Lq**, from [T-5690](../tag-world-between/plan.md): hunt `k` of a stranger gets `u[k]` from `numpy.random.default_rng([770077, d, i, j]).random(hunts)`. `d` is 0 for draw `a` and 1 for draw `b`. `i` and `j` are the positions, from 0, of the listener and the stranger in the sorted list of the 44 tag names. The hunt is locked when `u[k] < q/100`. A buzz of a locked hunt is placed as W1 places it, any other as W0 does.

Hunts, the 44 tags, the 29 qualifying encounters, the listener of each and the stranger lists are those of [T-5605's plan](../tag-onset-bench/plan.md): click and buzz intervals that overlap are merged, a gap over 480 s starts a new hunt, a hunt lasts at least 600 s and is numbered from 0. Tags join one encounter when their records overlap or start within 12 hours. The listener is the encounter's tag with the most buzzes, at least 50. A listener's stranger list is every tag with at least 50 buzzes outside the encounter, in sorted order. The full record is used. No gap rule thins the cues.

The **cue world** is `C`. The **reference world** is `R`:

- **matched**: `R` = `C`. Only a simulation can have it.
- **hunt number**: `R` = W1.
- **clock**: `R` = W0.

For W0 cues the clock is the matched reference. For W1 cues the hunt number is.

The **unit** is the made-up study. Inside it the unit is the encounter: one listener and one stranger. Size 7 draws 7 of the 29 encounters with replacement. Size 29 uses each once.

The **score** of a cue at second `c` is the number of buzz starts in `(c, c + 120]` minus the number in `[c - 120, c)`. An encounter's score is the mean over its cues. The observed score of a study is the mean over its encounters that have a cue.

**Rf**: for each encounter and each of 200 chance sets, one stranger is drawn from that listener's list, uniformly, with the cue's own stranger allowed. Its cue list, placed by world `R`, is scored on the listener's record. A chance set is the mean over the encounters, leaving out an encounter whose drawn stranger placed no cue.

**Random numbers.** Stream `numpy.random.Generator(numpy.random.PCG64((seed * 1000003 + branch * 9176) mod 2^32))`. Branch 0 draws the encounters (`integers(0, 29, size=7)`; none at size 29), then one stranger for each in that order, then the plant if there is one. Branch 13 draws the strangers of `Rf`: for each encounter in order, `integers(0, n, size=200)` with `n` the length of the list. The list has the same length in every world, so the references of one study draw the same strangers and differ only in where those strangers' cues lie.

**The planted silence** (`plant_counts`, `how="silence"`): in the order the encounters were drawn, and inside an encounter in time order, each cue is kept with probability `share` by one `rng.random() < share`. A kept cue deletes every buzz start of the listener in `(c, c + 120]`. Each encounter has its own copy of the record. The cue score and the scores of the reference strangers are both taken on the planted record.

A **null study** has no plant, and everything is scored on the listener's own record.

## The p value that is kept

It is the value `runs.score_study` returns as `["buzz"]["Rf"]["rank"]`: the nearer-side p of [T-5632](../tag-bench-runs/README.md), made by `rank.rank_p`. With `low` the chance sets at or below the observed score plus 1e-12, and `high` those at or above it minus 1e-12,

`p = min(1, 2 * (min(low, high) + 1) / 201)`.

A tie counts on both sides. A chance set with no cue counts on both sides. A study with no observed score has p = 1. The bench's other count, by distance from zero (`plan`), is not kept and not used.

So p lies on a grid. Each study is kept as its **step** `t`: `t = min(low, high) + 1` when that is at most 100, so p = `2t/201`, and `t` = 101 when p = 1. The program gets `t` from p as the nearest whole number to `201 p / 2`, or 101 when p is 1, and stops if `min(1, 2t/201)` is not p within 1e-9. The nominal cut p ≤ .05 (plus 1e-12) is `t ≤ 5`, p ≤ 10/201 = 0.049751. A fair study has `t ≤ 5` with a chance of about 10/201, which is 99.5 of 2,000. One step is worth about 20 null studies of 2,000.

## The groups and the seeds

200 chance sets in every study. A **null cell** is 2,000 studies. A **planted group** is 1,000 studies. No study seed is new.

| Cue world | Size | References | Null seeds | Planted, share 0.2 | Planted, share 0.5 |
| --- | ---: | --- | --- | --- | --- |
| W0 | 7 | matched (= clock), hunt number | 0 to 1,999 | 100,000 to 100,999 | 108,000 to 108,999 |
| `L50a` | 7 | matched, hunt number, clock | 308,000 to 309,999 | 764,000 to 764,999 | 766,000 to 766,999 |
| `L50b` | 7 | matched, hunt number, clock | 312,000 to 313,999 | 768,000 to 768,999 | 770,000 to 770,999 |
| `L75a` | 7 | matched, hunt number, clock | 316,000 to 317,999 | 772,000 to 772,999 | 774,000 to 774,999 |
| `L75b` | 7 | matched, hunt number, clock | 320,000 to 321,999 | 776,000 to 776,999 | 778,000 to 778,999 |
| W1 | 7 | matched (= hunt number), clock | 4,000 to 5,999 | 104,000 to 104,999 | 112,000 to 112,999 |
| W0 | 29 | matched (= clock), hunt number | 2,000 to 3,999 | 102,000 to 102,999 | not run |

That is 7 null groups (18 null cells), 13 planted groups (34 planted cells) and 21 pairs of a reference with the matched one. Size 29 is run for W0 cues at share 0.2 only, because it is the one size-29 group of T-5741 that is off the ceiling. The two shares of one cue world use the same null studies.

**How a study is read.** A null study is built once in world `C`. For each reference `mismatch.retarget` points the reference strangers at world `R` (the cue lists and their mean scores on the unplanted record), and the study is scored by `runs.score_study`. A planted study is `power.one_study` of T-5741: built and planted once, then only the strangers' cue lists change and they are scored on the planted record.

## The checks that can stop the run

They run in this order: each null group is run and then held to check B and check N; then each planted group is run and held to check B and check P. A failed check returns an error, runs no further group, writes `checks.txt`, and leaves no `roc.txt` and no `pvalues.txt`, not even older ones. Both are removed when the full command starts.

**Check B** (T-5741's, used here on null groups too). Every study is there, in seed order. For the fourteen comparisons of the bench other than `Rf`, on the buzz and the click score, the whole record is the same under every reference, and so are the observed score and the number of encounters of `Rf` itself. This shows that only the placement of the strangers changed.

**Check N.** Counting the kept null p at ≤ .05 must give the published null count of 2,000:

| Cue world | Size | Matched | Hunt number | Clock |
| --- | ---: | ---: | ---: | ---: |
| W0 | 7 | 109 | 113 | the matched cell |
| `L50a` | 7 | 93 | 87 | 110 |
| `L50b` | 7 | 109 | 97 | 124 |
| `L75a` | 7 | 86 | 100 | 129 |
| `L75b` | 7 | 85 | 83 | 101 |
| W1 | 7 | 83 | the matched cell | 144 |
| W0 | 29 | 105 | 93 | the matched cell |

Matched W0 and W1 come from [`output.txt`](../tag-bench-runs/output.txt) of T-5632 (the `rank` count, gap none), matched `Lq` from [`between.txt`](../tag-world-between/between.txt) of T-5690, and the others from [`mismatch.txt`](../tag-ref-mismatch/mismatch.txt) of T-5734.

**Check P.** Counting the kept planted p at ≤ .05 must give the published found count of 1,000 in [`power.txt`](../tag-ref-power/power.txt) of T-5741:

| Cue world | Size | Share | Matched | Hunt number | Clock |
| --- | ---: | --- | ---: | ---: | ---: |
| W0 | 7 | 0.2 | 384 | 361 | the matched cell |
| W0 | 7 | 0.5 | 839 | 865 | the matched cell |
| `L50a` | 7 | 0.2 | 573 | 508 | 532 |
| `L50a` | 7 | 0.5 | 953 | 937 | 931 |
| `L50b` | 7 | 0.2 | 561 | 550 | 577 |
| `L50b` | 7 | 0.5 | 939 | 939 | 945 |
| `L75a` | 7 | 0.2 | 621 | 591 | 649 |
| `L75a` | 7 | 0.5 | 965 | 959 | 960 |
| `L75b` | 7 | 0.2 | 671 | 603 | 648 |
| `L75b` | 7 | 0.5 | 973 | 969 | 964 |
| W1 | 7 | 0.2 | 683 | the matched cell | 699 |
| W1 | 7 | 0.5 | 994 | the matched cell | 987 |
| W0 | 29 | 0.2 | 944 | 958 | the matched cell |

The program reads both tables from the files named. A test holds these tables against the files.

## The operating curve

For a group and a reference, every step `c` from 0 to 101 is a cut. `a(c)` is the number of null studies with `t ≤ c`, of 2,000. `f(c)` is the number of planted studies with `t ≤ c`, of 1,000. At `c` = 0 both are 0: a test that never finds. At `c` = 101 they are 2,000 and 1,000. The program prints the points with `a` from 40 to 200, both included.

## Equal false-alarm rate: the reading

The target is `A` = 100 null studies of 2,000. For a reference:

1. The **lower cut** is the largest step `c` with `a(c) ≤ A`.
2. The **upper cut** is the next step, `c + 1`. Its `a` is above `A`.
3. `w = (A - a(c)) / (a(c + 1) - a(c))`.
4. `F_A = f(c) + w * (f(c + 1) - f(c))`.

`F100` is the found share, in studies of 1,000, of a test that always uses the lower cut and uses the upper cut with probability `w`. Its null rate on these null studies is 5% exactly. If `a` equals 100 at some step, `w` is 0 and `F100` is `f` there. If `a` stays at 100 for several steps, the largest is used, for every reference alike. Steps that no study has are kept in the grid. They change nothing except in such a flat stretch.

`F80` and `F120` are made the same way with `A` = 80 and 120. They are a sensitivity and decide nothing. The program prints them, `D` at each, and the two bracketing points of every `F`.

## The difference, its interval and its word

`D` = `F100` of a reference minus `F100` of the matched one, in studies of 1,000.

The interval comes from 2,000 resamples of a group. One generator, `numpy.random.default_rng([830011, g])`, serves the group. For each resample in order it draws `integers(0, 2000, size=2000)`, the null studies, and then `integers(0, 1000, size=1000)`, the planted studies. These two index lists are used for every reference of the group, because the references were read on the same studies. Both `F100` and `D` are made again from the resampled studies, with the brackets found again. `g` is:

| Group | W0 | `L50a` | `L50b` | `L75a` | `L75b` | W1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| size 7, share 0.2 | 0 | 2 | 4 | 6 | 8 | 10 |
| size 7, share 0.5 | 1 | 3 | 5 | 7 | 9 | 11 |
| size 29, share 0.2 | 12 | | | | | |

The interval runs from the 2.5th to the 97.5th percentile of the 2,000 values of `D`. Percentile `q` of the sorted values `x[0]` to `x[1999]` sits at position `1999 q / 100`, with a straight line between the two neighbours (`numpy.percentile`, method `linear`). For 2.5 that is `0.025 x[49] + 0.975 x[50]`.

**Words.** `fewer at an equal false-alarm rate` when the upper end is below 0. `more at an equal false-alarm rate` when the lower end is above 0. Otherwise `not told apart`, also when an end is exactly 0. "Not told apart" does not say that the two are equal.

Beside each `D` the program prints the nominal-cut pair of T-5741 for the same group, made from the kept p: the two found counts, the studies found under one reference only, and the word by the exact two-sided binomial p (`power.pair_word`).

**Headline.** Size 7, share 0.2, cue worlds `L50a`, `L50b`, `L75a`, `L75b`: `F100` matched, `F100` hunt number, `D` with its interval and word. Beside it: the clock reference, share 0.5, W0 and W1 cues at 7, and W0 cues at 29. **Level line:** for a level (50 or 75), a share and a reference, the word is stated only when both draws have the same word. Otherwise the draws disagree and nothing is said about the level.

There are 21 pairs. If no reference mattered, about 1 of 21 would be told apart by chance. Pairs of one cue world share studies, so they are not 21 separate tests.

## What the interval covers

It treats the 2,000 null and the 1,000 planted studies as samples of studies of one made-up world on one extract. The 5% is estimated from 2,000 null studies, whose count at a cut moves by about 10 by chance. Resampling the nulls carries that into the interval. It does **not** cover other lock draws, other extracts, other whales or real pairs. All studies draw from the same 29 encounters.

A test holds the reading to a made-up case where two references differ only in strictness: one list of steps is the other shifted by one step on every study, null and planted. The nominal counts must differ, `D` must be near 0, and the word must be `not told apart`. Other made-up cases have a reference that is less able, and nulls that differ only by noise.

## The strongest competing explanations

**Fewer at an equal rate.** The plain reading is that the reference is less able in that world. The rival is the side of the false alarms. The p is two-sided, and the plant is a fall. If the centre of a reference's chance sets lies below the cue world's own mean, more of its false alarms are rises. Then an equal two-sided rate leaves it a stricter cut on the side where the silence lies. That would be a shifted band, not a wider one. The program keeps no side, so this rival stays open. The second rival is the lock draw: one draw of which hunts lock can make a difference that another draw does not have. Two draws per level speak to that, weakly.

**More at an equal rate.** The same rival the other way: a centre above the cue world's mean puts the false alarms on the side of a fall, which helps to find a silence.

**Not told apart.** The rival is that the run is too small. From the published splits I expect intervals of about ±31 to ±39 of 1,000 at size 7, share 0.2. A loss smaller than that can pass unseen. At share 0.5 the counts are near the ceiling, and a small difference there can hide a larger one in ability.

**A word that changes from the nominal cut.** The rival is that the interval here is wider than the nominal paired test, because it also carries the noise of the nulls. A "fewer" that becomes "not told apart" is a sign of strictness only if `D` itself moves towards 0.

## What was already examined

- **The published counts of checks N and P**, all of them, and the paired words of T-5741 at the nominal cut. At the headline, hunt number: `L50a` 45 found only by hunt number and 110 only by matched (fewer), `L50b` 50 and 61 (not told apart), `L75a` 40 and 70 (fewer), `L75b` 21 and 89 (fewer). Clock: 61 and 102 (fewer), 74 and 58 (not told apart), 93 and 65 (more), 52 and 75 (not told apart). W0 cues, hunt number: 69 and 92 at size 7, share 0.2 (not told apart), 59 and 33 at share 0.5 (more), 18 and 4 at size 29 (more). W1 cues, clock: 76 and 60, and 4 and 11 at share 0.5 (neither told apart). Share 0.5, hunt number, `L50a` to `L75b`: 16 and 32 (fewer), 18 and 18, 7 and 13, 3 and 7. Clock: 13 and 35 (fewer), 16 and 10, 18 and 23, 8 and 17.
- **The same split on the null studies**, [`paired.txt`](../tag-ref-mismatch/paired.txt), size 7. Hunt number: W0 41 and 37, `L50a` 25 and 31, `L50b` 25 and 37, `L75a` 33 and 19, `L75b` 26 and 28. Clock: `L50a` 49 and 32, `L50b` 49 and 34, `L75a` 61 and 18, `L75b` 53 and 37, W1 84 and 23. W0 at 29, hunt number: 26 and 38.
- **More points of the matched null curves** (T-5632), null studies at p ≤ .10, of 2,000: W0 214 at size 7 and 224 at 29, W1 186 at size 7.
- **More points of the matched planted curves** (#5645, as quoted in T-5741's plan), planted studies at p ≤ .10, of 1,000: W0 522 and 910 (size 7, shares 0.2 and 0.5), 973 (size 29, share 0.2), W1 796 and 998 (size 7). At its honest cut: W0 345, 818 and 931, W1 683 and 994. For W0 the honest cut is below step 5, because step 5 has more than 100 null studies. For W1 it is step 5 or a later step with the same found count.
- **Mean score of a cue list with nothing planted** (T-5734): W0 −0.000155, `L50a` +0.004220, `L50b` +0.000206, `L75a` +0.003675, `L75b` +0.002966, W1 +0.002772.

**What these counts already fix.** `F100` cannot fall when more null studies are allowed. So where the null count at step 5 is at most 100, `F100` is at least the published found count, and where it is above 100, `F100` is at most that count. This fixes the sign of `D`, and a bound, in some pairs before the run:

| Pair | Bound on `D` |
| --- | --- |
| `L50a`, clock, share 0.2 | −41 or lower |
| `L75b`, clock, share 0.2 | −23 or lower |
| `L75a`, hunt number, share 0.2 | −30 or lower, if some null study sits at step 6 under hunt number (its null count at step 5 is exactly 100) |
| `L50a`, clock, share 0.5 | −22 or lower |
| `L75a`, hunt number, share 0.5 | −6 or lower, on the same condition |
| `L75a`, clock, share 0.5 | −5 or lower |
| `L75b`, clock, share 0.5 | −9 or lower |
| W1, clock, share 0.5 | −7 or lower |
| `L50b`, hunt number, share 0.5 | 0 or higher |
| W0, hunt number, size 29, share 0.2 | +14 or higher |

For these pairs the sign is no prediction. What is open there is the size and whether the interval leaves out 0.

Every study of this task has been run before by T-5632, T-5690, T-5734 or T-5741. New is only that each study's p is kept. So this is a second reading of the same made-up studies, not an independent check of T-5741.

## Predictions

Written before any program of this task, from the published counts only. The arithmetic: a found share `f` on one side is taken as normal, `f = Φ(δ − 1.96)`. Then one more null study of 2,000 is worth `s = 0.5 φ(Φ⁻¹(f)) / (2 φ(1.96))` planted studies of 1,000. That is about 1.7 at 55% found, 1.5 at 70% and 0.45 at 95%. `F100` is predicted as the published found count plus `s` times (100 minus the published null count). For W0 matched at size 7 the published points give nearly the same: a step of 39 planted studies and about 20 null ones. The predicted half width is `1.96 sqrt(s² n + m)`, with `n` the null studies and `m` the planted studies that change their answer between the two references.

**Headline, size 7, share 0.2.**

| Cue world | `F100` matched | `F100` hunt number | `D` | Word | `F100` clock | `D` | Word |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| `L50a` | 585 | 530 | −55 ± 35 | fewer | 515 | −70 ± 39 | fewer |
| `L50b` | 546 | 555 | +9 ± 33 | not told apart | 537 | −9 ± 38 | not told apart |
| `L75a` | 644 | 591 | −53 ± 31 | fewer | 603 | −41 ± 37 | fewer, barely |
| `L75b` | 694 | 631 | −63 ± 31 | fewer | 646 | −48 ± 37 | fewer |

1. **Hunt number, headline.** All three "fewer" of T-5741 survive. `D` is about −55, −53 and −63. The reason: the null counts of the two references differ by 6, 14 and 2 of 2,000, which is worth 10, 23 and 3 planted studies, and in `L75a` it goes the other way, so the loss there grows from −30 to about −53. `L50b` stays not told apart.
2. **Clock, headline.** "More" in `L75a` turns into "fewer", because its extra finds were bought with 129 null studies against 86. `L75b` turns from not told apart into fewer. `L50a` stays fewer. `L50b` stays not told apart. `L75a` is the least sure of the eight. If the clock's extra false alarms are mostly rises, removing them costs fewer planted studies than the arithmetic says, and `D` lies nearer 0.
3. **Level lines, share 0.2.** Level 50: the draws disagree, for both references. Level 75: fewer, for both.
4. **W0 cues at 29, hunt number.** It keeps "more": 961 against 942, `D` = +19 ± 11.
5. **W0 cues at 7, hunt number.** Share 0.2: 340 against 369, `D` = −29 ± 37, not told apart. Share 0.5: 853 against 830, `D` = +23 ± 25, not told apart, so the "more" of T-5741 is lost to the wider interval and not to a smaller difference.
6. **W1 cues at 7, clock.** Share 0.2: 634 against 709, `D` = −75 ± 38, fewer. Share 0.5: 981 against 995, `D` = −14 ± 8, fewer. At the nominal cut neither was told apart.
7. **Share 0.5, size 7.**

| Cue world | `D`, hunt number | Word | `D`, clock | Word |
| --- | ---: | --- | ---: | --- |
| `L50a` | −12 ± 15 | not told apart | −31 ± 16 | fewer |
| `L50b` | +6 ± 14 | not told apart | −1 ± 13 | not told apart |
| `L75a` | −11 ± 10 | not told apart (a toss-up) | −20 ± 14 | fewer |
| `L75b` | −3 ± 7 | not told apart | −13 ± 11 | fewer |

8. **Sensitivity.** In the six headline pairs predicted "fewer", `D` at `A` = 80 and at `A` = 120 is below 0 too.

**What makes them fail.** In 1, 2, 5 and 6: a word that is not the one written, or, at share 0.2, a `D` more than 25 away from the one written, or, at share 0.5, more than 10 away. In 3: a level line that is not the one written. In 4: a word other than "more", or a `D` outside +10 to +30. In 7: a word that is not the one written, or a `D` more than 10 away. In 8: one value at 0 or above. An `F100` in the headline table fails when it is more than 20 away. A half width (half the length of the interval) at the headline fails outside 25 to 45. A wrong prediction will be reported as wrong.

**What would end the plain reading of T-5741.** If `D` of the hunt-number reference is not told apart in `L50a`, `L75a` and `L75b` and lies nearer to 0 than the nominal difference, then "fewer" there was strictness. If it stays below 0, strictness does not explain it in these worlds.

## What this cannot show

One kind of response, 120 s without a buzz after a share of the cues. Made-up worlds with whole hunts locked. Two lock draws for each level. One extract of 29 encounters and 44 tags, used by many earlier pages. The matched reference is not available to an analyst. An analyst cannot interpolate to a null rate they do not know either: `F100` compares references on the bench and is not a procedure for a real pair. Nothing between 7 and 29 encounters. On which side of the chance sets a study was found is not kept. Nothing here says which placement is right for a real pair or that any whale falls silent.

## Commands and files

```sh
python3 -I experiments/tag-ref-roc/test_roc.py
python3 -I experiments/tag-ref-roc/roc.py --smoke N DIR [--jobs K]
python3 -I experiments/tag-ref-roc/roc.py --jobs K
```

The full command writes three files in this folder. None holds a time, a number of processes or a path, and all have the same bytes for any `K`.

- `checks.txt`: one line per check.
- `roc.txt`: for each planted group its curve points, its `F` lines and its `D` lines, then the headline and the level lines.
- `pvalues.txt`: the kept step `t` of every study. One line for each null cell (18 lines of 2,000 numbers) and each planted cell (34 lines of 1,000 numbers), in seed order. A null line serves both shares of its cue world. 70,000 numbers of at most three digits: about 0.2 MB, at most 0.3 MB.

`--smoke N DIR` runs the first N studies of every null and planted cell and writes only to `DIR`: `smoke.txt`, `pvalues.txt` with the N steps of each cell, and `time.txt`. It is a test that the program runs, not a count of a cell. It makes no curve. A bare call prints the usage and runs nothing.

The program imports `tools/tag_onset_bench.py`, `runs.py` (T-5632), `between.py` (T-5690), `mismatch.py` (T-5734) and `power.py` (T-5741) and calls their functions. It changes none of them. One thread is set for the numeric libraries before numpy is loaded.

In the session that writes this plan only the tests and `--smoke 10` are run.

## Notes

A rule settled while the program is written goes here, with the date, before the full command is run.

Note of 2 January 2027, written with the program, after the tests and `--smoke 10` and before the full command. No rule, seed or prediction above changed.

- The `HEADLINE` lines are the hunt-number pairs only. The clock pairs are in the `D` lines of their groups. The `LEVEL` lines cover both references and both shares at size 7.
- Each `D` line also gives the nominal pair of T-5741, made from the kept p. It is not held to `power.txt` as a pair. Check P holds the two counts in it.
- The smoke prints, for each cell, how many of its first N studies have `t ≤ 5`.
- In the test where one reference is the other shifted by one step, `D` and both ends of its interval are exactly 0, because both curves have the same points under other steps.

Note of 2 January 2027, by the supervisor, after the run. The full command was run once, on 12 processes, and ended without an error: check B passed in all 20 groups, check N gave every published null count and check P every published found count. `recount.py` was written by the supervisor from this plan alone and committed while the run was still going, before any result was read. It reads `pvalues.txt`, imports nothing from `roc.py`, and makes each `F`, `D`, interval, word and nominal pair again. It was tried once on the smoke file, which has 10 studies per cell and so reaches no target, and a word of the nominal pair was then spelled as `power.pair_word` spells it (`not-told-apart`). After the run it agreed with `roc.txt` on 21 of 21 `D` lines; its print is `recount.txt`. It does not check the studies themselves: checks N and P do that against the published counts. No rule of this plan changed.

Note of 2 January 2027, after the run. [`table.py`](table.py), its tests, [`tables.md`](tables.md) and [the result page](README.md) were written after the run, from `roc.txt`, `checks.txt` and `recount.txt`. No study was run again. No rule, prediction or count above was changed. The page labels what it reads beyond this plan.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5754 and T-5754; the header of this plan keeps its placeholders.

Note of 2 January 2027, by the supervisor, after a review of the pull request. No rule and no count changed; `roc.txt`, `pvalues.txt` and `checks.txt` are as the run wrote them. `roc.py`: only its opening description changed. It had said that no body of an earlier program is copied; `null_study`, the null branch of `run_group` and `main` are close copies of `power.py`, and it now says so. `table.py`: one column heading of the table read after the results now speaks of the sign of `D` and not of the plan's words "fewer" and "more", which need an interval; `tables.md` was printed again. The page: the key no longer says `F100` is never a whole number or gives a p above 1 for step 101; the explanations no longer offer a band that is only wider, which the equal rate removes; and one more right prediction row is named as fixed by published counts (`F100` of hunt number in `L75a`, 591).
