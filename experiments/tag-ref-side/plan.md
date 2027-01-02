# Plan: does the side of the false alarms explain why a mismatched stranger reference finds fewer planted silences at an equal false-alarm rate?

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any side of any study was read. The counts under "What was already examined" had been read.

**A check of methods.** No whale is tested. Nothing here can pass a check of the progress bar. Every cue comes from a stranger. No real pair of tags of the same encounter is used.

## What this asks

`Rf` compares a listener's score after a companion's buzz starts with its scores after the buzz starts of strangers. [T-5754](../tag-ref-roc/README.md) planted a silence in made-up studies and placed the strangers three ways. Each reference was held to 100 finds in 2,000 null studies. In 12 of 21 pairs the mismatched reference then found fewer planted silences than the matched one.

That p is two-sided, and a planted silence lies on one side. T-5754 named a rival it could not read: a reference whose chance scores are centred too low finds rises among the null studies. Held to 100 null studies on both sides together, it is left with a stricter cut on the side of a fall, where the silence lies. T-5754 kept no side.

This task keeps the side. **Are the false alarms of a mismatched reference lopsided, and does its deficit go away when each reference is held to an equal false-alarm rate on the silence side alone?**

## The distinction, the unit, the comparison

There is no caller a listener could have heard. The distinction is how the reference strangers are placed, on the same made-up study.

**Where the cues lie.** A cue is a buzz start inside a hunt of a stranger, a tag of another encounter. It is placed on the listener's record. All times are on a grid of whole seconds; a time is rounded to the nearest second, halves up. A cue stays only when its second `c` has `120 ≤ c ≤ length - 121` on the listener's grid.

- **W0**, from [T-5605](../../tools/tag-onset-bench.md) (`place_clock`): the same UTC time of day. Of the days that keep the cue on the grid, the second closest to the middle of the listener's record is taken, the earlier one in a tie.
- **W1** (`place_hunt`): a buzz in the stranger's hunt `k` goes to the same fraction of the listener's hunt `k`. Hunts the listener does not have are dropped.
- **Lq**, from [T-5690](../tag-world-between/plan.md): hunt `k` of a stranger gets `u[k]` from `numpy.random.default_rng([770077, d, i, j]).random(hunts)`. `d` is 0 for draw `a` and 1 for draw `b`. `i` and `j` are the positions, from 0, of the listener and the stranger in the sorted list of the 44 tag names. The hunt is locked when `u[k] < q/100`. A buzz of a locked hunt is placed as W1 places it, any other as W0 does.

Hunts, the 44 tags, the 29 qualifying encounters, the listener of each and the stranger lists are those of [T-5605's plan](../tag-onset-bench/plan.md): click and buzz intervals that overlap are merged, a gap over 480 s starts a new hunt, a hunt lasts at least 600 s and is numbered from 0. Tags join one encounter when their records overlap or start within 12 hours. The listener is the encounter's tag with the most buzzes, at least 50. A listener's stranger list is every tag with at least 50 buzzes outside the encounter, in sorted order. The full record is used. No gap rule thins the cues.

The **cue world** is `C`, the **reference world** is `R`. **Matched**: `R` = `C`. **Hunt number**: `R` = W1. **Clock**: `R` = W0. For W0 cues the clock is the matched reference, for W1 cues the hunt number is. A reference that is not matched is **mismatched**.

The **unit** is the made-up study. Inside it the unit is the encounter: one listener and one stranger. Size 7 draws 7 of the 29 encounters with replacement. Size 29 uses each once.

The **score** of a cue at second `c` is the number of buzz starts in `(c, c + 120]` minus the number in `[c - 120, c)`. An encounter's score is the mean over its cues. The observed score of a study is the mean over its encounters that have a cue.

**Rf**: for each encounter and each of 200 chance sets, one stranger is drawn from that listener's list, uniformly, with the cue's own stranger allowed. Its cue list, placed by world `R`, is scored on the listener's record. A chance set is the mean over the encounters, leaving out an encounter whose drawn stranger placed no cue.

**Random numbers.** Stream `numpy.random.Generator(numpy.random.PCG64((seed * 1000003 + branch * 9176) mod 2^32))`. Branch 0 draws the encounters (`integers(0, 29, size=7)`; none at size 29), then one stranger for each in that order (`integers(0, n)`), then the plant if there is one. Branch 13 draws the strangers of `Rf`: for each encounter in order, `integers(0, n, size=200)` with `n` the length of the list. The references of one study draw the same strangers and differ only in where those strangers' cues lie.

**The planted silence** (`plant_counts`, `how="silence"`): in the order the encounters were drawn, and inside an encounter in time order, each cue is kept with probability `share` by one `rng.random() < share`. A kept cue deletes every buzz start of the listener in `(c, c + 120]`. Each encounter has its own copy of the record. The cue score and the scores of the reference strangers are both taken on the planted record. A **null study** has no plant.

## The groups and the seeds

Exactly those of T-5754. 200 chance sets in every study. A null cell is 2,000 studies, a planted group 1,000. No study seed is new.

| Cue world | Size | References | Null seeds | Planted, share 0.2 | Planted, share 0.5 |
| --- | ---: | --- | --- | --- | --- |
| W0 | 7 | matched (= clock), hunt number | 0 to 1,999 | 100,000 to 100,999 | 108,000 to 108,999 |
| `L50a` | 7 | matched, hunt number, clock | 308,000 to 309,999 | 764,000 to 764,999 | 766,000 to 766,999 |
| `L50b` | 7 | matched, hunt number, clock | 312,000 to 313,999 | 768,000 to 768,999 | 770,000 to 770,999 |
| `L75a` | 7 | matched, hunt number, clock | 316,000 to 317,999 | 772,000 to 772,999 | 774,000 to 774,999 |
| `L75b` | 7 | matched, hunt number, clock | 320,000 to 321,999 | 776,000 to 776,999 | 778,000 to 778,999 |
| W1 | 7 | matched (= hunt number), clock | 4,000 to 5,999 | 104,000 to 104,999 | 112,000 to 112,999 |
| W0 | 29 | matched (= clock), hunt number | 2,000 to 3,999 | 102,000 to 102,999 | not run |

That is 7 null groups (18 null cells), 13 planted groups (34 planted cells) and 21 pairs of a mismatched reference with the matched one. The two shares of one cue world use the same null studies. A study is built once, as in T-5754, and scored once for each reference.

## What is kept

The p of T-5754 is the nearer-side p of [T-5632](../tag-bench-runs/README.md), made by `rank_p` in `experiments/tag-onset-bench/rank.py`. For each study and reference, of the 200 chance sets:

- `low` = the number at or below the observed score plus 1e-12;
- `high` = the number at or above the observed score minus 1e-12.

A tie counts in both. A chance set with no cue counts in both. So `low + high` is at least 200. A study with no observed score gets `low = high = 200`; `rank_p` gives it p = 1. The bench adds 1 for the observed score itself:

- two-sided p = `min(1, 2 (min(low, high) + 1) / 201)`, two-sided step `t = min(101, min(low, high) + 1)`;
- one-sided p on the fall side = `(low + 1) / 201`, **fall step** `low + 1`;
- one-sided p on the rise side = `(high + 1) / 201`, **rise step** `high + 1`.

Both steps are capped at 101 before they are counted. No cut that is read lies near 101.

**The side of a study** is `fall` when `low < high`, `rise` when `high < low`, and none when they are equal. Equal counts are at least 100 each, so `t` is 101. At `t ≤ 5` every study has a side, and then the step of that side is `t`.

The bench returns only p. The program wraps `rank_p` during a run: the wrapper calls `rank_p`, counts `low` and `high` on the same chance sets by the two lines above, and stops if `min(1, 2 (min(low, high) + 1) / 201)` is not the p that `rank_p` gave. The call that belongs to `Rf` on the buzz score is the last of the buzz bands: the tenth call of a scoring, or the ninth when the comparison `Mp` has no cue and makes no call. The program stops if the p of that call is not the p that the scoring reports for `Rf`.

`low` and `high` of every study are written to `sides.txt`.

## Which side is the silence side

**From the code.** A kept cue deletes the buzz starts in `(c, c + 120]`. Those are exactly the starts counted with a plus in the score of that cue, so its own score falls by their number or stays. The same deletion also reaches other cues: one whose "after" window holds a deleted start loses it, and one whose "before" window holds it gains it. So a single study need not fall. But every kept cue has the whole window after it emptied, and nothing empties the window before a cue in the same systematic way. The reference strangers are scored on the same planted record, and the plant does not aim at their cues: a deleted start is about as likely in the window before such a cue as in the one after. So the observed score goes down against its reference. A silence makes `low` small. **The silence side is `fall`. The other side is `rise`.**

**From published numbers.** Mean observed score of the planted groups in [`power.txt`](../tag-ref-power/power.txt), beside the mean score of a cue list of the same world with nothing planted ([`mismatch.txt`](../tag-ref-mismatch/mismatch.txt), `SCORE` lines, exposure no):

| Cue world | Nothing planted | Share 0.2, size 7 | Share 0.5, size 7 | Share 0.2, size 29 |
| --- | ---: | ---: | ---: | ---: |
| W0 | -0.000155 | -0.060481 | -0.116640 | -0.061467 |
| `L50a` | +0.004220 | -0.075925 | -0.139330 | |
| `L50b` | +0.000206 | -0.078874 | -0.144494 | |
| `L75a` | +0.003675 | -0.085970 | -0.153356 | |
| `L75b` | +0.002966 | -0.083662 | -0.155300 | |
| W1 | +0.002772 | -0.093964 | -0.172260 | |

The planted mean is lower in all 13 groups. No published number gives the mean of the reference strangers on a planted record, so that half rests on the code. The program therefore prints, for every planted cell, how many of the studies with `t ≤ 5` lie on each side. If in any planted cell more of them were rises than falls, the naming would be wrong there and no reading below would hold for it.

## The checks that can stop the run

Each group is run and then held to three checks, null groups first, in the order of the table above (the seven null groups; then the planted groups, cue world by cue world, share 0.2 before 0.5; W0 at 29 last). A failed check returns an error, runs no further group, writes `checks.txt`, and leaves no `side.txt` and no `sides.txt`, not even older ones. Both are removed when the full command starts.

- **Check B** (T-5754's): every study is there, in seed order, and for each reference nothing but the two p values of `Rf` differs from the scoring under the first reference.
- **Check P**: for every study and reference, `t` made from the kept `low` and `high` equals the step in [`pvalues.txt`](../tag-ref-roc/pvalues.txt) of T-5754. The seeds on the line must be the group's.
- **Check C** (T-5754's checks N and P, renamed here): counting `p ≤ .05` must give the published null counts of 2,000 and found counts of 1,000. They are the two tables in [T-5754's plan](../tag-ref-roc/plan.md), read from `output.txt`, `between.txt`, `mismatch.txt` and `power.txt`.

## Reading 1: lopsided false alarms

For each of the 18 null cells, at the nominal two-sided cut `t ≤ 5`: the false alarms that are falls, those that are rises, and the exact two-sided binomial p of that split against a half (`paired.split_p` of T-5734: twice the smaller tail, at most 1; 1 when there is none).

A cell **leans to the rise side** when that p is at or below .05 and there are more rises. It **leans to the fall side** when p is at or below .05 and there are more falls. Otherwise it has **no lean**.

Per reference, over its null cells (matched 7, hunt number 6, clock 5; a matched cell of W0 or W1 cues is counted as matched only): how many lean to each side, how many have no lean, and how many simply have more rises than falls.

The matched reference is fair by construction: the cue's own stranger and the strangers of the chance sets are drawn from the same list and placed the same way, so ties and empty lists apart, either side is equally likely. One matched cell of 7 could still lean by chance.

The rival predicts that a mismatched reference leans where the matched one does not, and that it leans to the rise side in the cells where T-5754's `D` is below 0.

## Reading 2: the equal rate on the silence side

For a reference, `a(c)` is the number of null studies with fall step at or below `c`, of 2,000, and `f(c)` the number of planted studies with fall step at or below `c`, of 1,000, for `c` = 0 to 101. At `c` = 0 both are 0. T-5754's rule with the target `A` = 50:

1. The **lower cut** is the largest `c` with `a(c) ≤ A`.
2. The **upper cut** is `c + 1`.
3. `w = (A - a(c)) / (a(c + 1) - a(c))`.
4. `G50 = f(c) + w (f(c + 1) - f(c))`.

50 is half of T-5754's 100: the rate of a fair two-sided test at 5% on one side. `G40` and `G60` are made the same way with `A` = 40 and 60. They are a sensitivity and decide nothing.

**`Dg`** = `G50` of a mismatched reference minus `G50` of the matched one, in studies of 1,000.

**The interval** is T-5754's, with a new key. One generator, `numpy.random.default_rng([840017, g])`, serves a group. For each of 2,000 resamples in order it draws `integers(0, 2000, size=2000)`, the null studies, then `integers(0, 1000, size=1000)`, the planted studies. Both lists are used for every reference of the group. `G50` and `Dg` are made again each time, with the brackets found again. The interval runs from the 2.5th to the 97.5th percentile (`numpy.percentile`, `linear`). `g` is T-5754's:

| Group | W0 | `L50a` | `L50b` | `L75a` | `L75b` | W1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| size 7, share 0.2 | 0 | 2 | 4 | 6 | 8 | 10 |
| size 7, share 0.5 | 1 | 3 | 5 | 7 | 9 | 11 |
| size 29, share 0.2 | 12 | | | | | |

**Words**, T-5754's: **fewer** when the upper end is below 0, **more** when the lower end is above 0, otherwise **not told apart**, also when an end is exactly 0. "Not told apart" does not say that the two are equal.

Beside each `Dg` the program prints the published `D` and its word from [`roc.txt`](../tag-ref-roc/roc.txt), and `Dg - D`. That last number has no interval and decides nothing.

## The test of the rival

It is read on the 12 pairs where T-5754's word is "fewer at an equal false-alarm rate". They are in `roc.txt`:

| # | Cue world | Share | Reference | `D` | Interval |
| ---: | --- | --- | --- | ---: | --- |
| 1 | `L50a` | 0.2 | hunt number | -46.87 | -86.00 to -3.01 |
| 2 | `L50a` | 0.2 | clock | -94.54 | -137.41 to -37.61 |
| 3 | `L50a` | 0.5 | clock | -36.25 | -54.72 to -15.91 |
| 4 | `L75a` | 0.2 | hunt number | -61.33 | -95.76 to -26.69 |
| 5 | `L75a` | 0.2 | clock | -65.98 | -103.65 to -23.46 |
| 6 | `L75a` | 0.5 | hunt number | -12.00 | -25.34 to -3.20 |
| 7 | `L75a` | 0.5 | clock | -30.90 | -47.89 to -13.34 |
| 8 | `L75b` | 0.2 | hunt number | -48.92 | -85.98 to -15.11 |
| 9 | `L75b` | 0.2 | clock | -56.67 | -86.48 to -18.71 |
| 10 | `L75b` | 0.5 | clock | -14.76 | -26.00 to -4.28 |
| 11 | W1 | 0.2 | clock | -68.55 | -109.50 to -29.21 |
| 12 | W1 | 0.5 | clock | -19.39 | -31.60 to -9.14 |

All are at size 7. The program takes them from `roc.txt` by that word and stops if they are not these 12.

For one pair, the rival

- **fails** if `Dg` is still "fewer";
- **explains** the pair if `Dg` is "not told apart" or "more" **and** the null cell of that mismatched reference leans to the rise side (split p ≤ .05);
- otherwise **cannot be told**.

**Headline**: these three counts of 12. The rival is **the main story** if it explains at least 9 and fails in at most 1. It is **wrong as the main story** if it fails in at least 6. Anything else is **neither**.

Pairs of one cue world and reference with two shares have one null cell in common, so the 12 pairs rest on 7 null cells. They are not 12 separate tests.

A pair that fails leaves a reference whose chance scores follow the study's own listeners less closely: it sets a cut that fits some studies and not others. This task does not count that.

## The strongest competing explanations

**The rival "explains" a pair.** The competing explanation is a weaker reading. A cut at 50 null studies rests on fewer studies than a cut at 100, and one null study more or less moves the found count about twice as far. So the interval of `Dg` is wider than that of `D`, and a real deficit can become "not told apart" for that reason alone. The demand for a lean guards against it only in part. `Dg - D` and the size of `Dg` have to be read beside the word: a pair that is explained with `Dg` still far below 0 is a weak case.

**The rival fails in a pair.** The competing explanation is the matched reference's own split. By chance its null studies may lie more on the rise side, which gives it a looser cut on the fall side and lowers every `Dg` of that cue world. The resampling carries this noise, and the matched cells of Reading 1 show its direction.

**A lean.** The plain reading is a centre that lies off. A band of another shape, or listeners whose offsets are large and uneven, would give a lean too. The split does not tell them apart.

**No lean.** The run may be too small. A cell has about 100 false alarms. A split of 60 to 40 has p = .057, so a true share of 60% on one side is missed in about half of such cells.

## What was already examined

- All of `roc.txt`, `checks.txt`, `tables.md` and the page of T-5754: the found and null counts at each step between 40 and 200 null studies, all 21 `D`, their intervals and words. The first 20 or so steps of each line of `pvalues.txt` were on the screen when its format was read. They hold no side.
- `power.txt` of T-5741: found counts, paired splits and mean scores, all at size 7 and W0 cues at 29.
- T-5734: the null counts, the paired splits on the null studies, the mean score of a cue list in each world, and the mean standard deviation across a listener's strangers (W0 0.087017, `L50a` 0.089378, `L50b` 0.090135, `L75a` 0.090815, `L75b` 0.088655, W1 0.093493).
- T-5754 had set the published means beside the signs of `D`: they agree in 19 of 21 pairs. That table made the rival worth reading. It is not evidence from this task.

Every study has been run before. New is only which side each p came from. This is a third reading of the same made-up studies, not an independent check.

## Predictions

Written from the published numbers only.

**The arithmetic.** Take a study's score as normal. `σ` is the cue world's mean standard deviation across strangers divided by the square root of the size. The gap `δ` is (mean of the cue world minus mean of the reference world) / `σ`. `ρ` is the reference world's standard deviation over the cue world's. The false alarms then split as `Φ(-1.96 ρ - δ)` on the fall side to `Φ(-1.96 ρ + δ)` on the rise side. Call the fall share `q`. The published null count at `t ≤ 5`, divided that way, gives the predicted split and its p.

If nearly all planted finds are falls and `q` is the same at each step, then the cut with 50 null falls is the cut with `50/q` null studies in all. So the predicted `G50` is read from T-5754's published points at `A = 50/q`, and for the matched reference at `A` = 100. The predicted half width is `sqrt(h² + (1.96 s)² n)`, with `h` the half width of the published interval, `n` the null studies that change their answer between the two references (T-5734) and `s = 0.5 φ(Φ⁻¹(F)) / (2 φ(1.96))`, `F` the matched found share. A few lines outside the repository did this arithmetic. They read published points, means and spreads, and no kept p.

**1. The silence side.** In each of the 34 planted cells at most 2% of the studies with `t ≤ 5` are rises.

**2. The matched reference** leans in none of its 7 null cells.

**3. The clock** has more rises than falls in all 5 of its null cells. It leans to the rise side in 3: `L50a`, `L75a` and W1. `L75b` is a toss-up and I say no lean. `L50b` has no gap and no lean.

**4. The hunt number** leans to the rise side in none of its 6 null cells. It leans to the fall side in 2, both with W0 cues, because the strangers placed by hunt number are centred above the W0 cues.

| Reference | Cue world | Size | Gap `δ` | Predicted rises and falls | p | Lean |
| --- | --- | ---: | ---: | --- | ---: | --- |
| hunt number | W0 | 7 | -0.089 | 44 and 69 | .024 | fall |
| hunt number | `L50a` | 7 | +0.043 | 48 and 39 | .39 | none |
| hunt number | `L50b` | 7 | -0.075 | 40 and 57 | .10 | none |
| hunt number | `L75a` | 7 | +0.026 | 53 and 47 | .62 | none |
| hunt number | `L75b` | 7 | +0.006 | 42 and 41 | 1.00 | none |
| hunt number | W0 | 29 | -0.181 | 27 and 66 | < .001 | fall |
| clock | `L50a` | 7 | +0.130 | 71 and 39 | .003 | rise |
| clock | `L50b` | 7 | +0.011 | 63 and 61 | .93 | none |
| clock | `L75a` | 7 | +0.112 | 80 and 49 | .008 | rise |
| clock | `L75b` | 7 | +0.093 | 61 and 40 | .046 | none (toss-up) |
| clock | W1 | 7 | +0.083 | 85 and 59 | .037 | rise |

**5. The 12 pairs.**

| # | Cue world | Share | Reference | Predicted `Dg` | Word of `Dg` | Lean | The rival |
| ---: | --- | --- | --- | ---: | --- | --- | --- |
| 1 | `L50a` | 0.2 | hunt number | -20 ± 48 | not told apart | none | cannot be told |
| 2 | `L50a` | 0.2 | clock | -10 ± 58 | not told apart | rise | explains |
| 3 | `L50a` | 0.5 | clock | -10 ± 21 | not told apart | rise | explains |
| 4 | `L75a` | 0.2 | hunt number | -48 ± 41 | fewer | none | fails |
| 5 | `L75a` | 0.2 | clock | +4 ± 49 | not told apart | rise | explains |
| 6 | `L75a` | 0.5 | hunt number | -10 ± 12 | not told apart | none | cannot be told |
| 7 | `L75a` | 0.5 | clock | -9 ± 18 | not told apart | rise | explains |
| 8 | `L75b` | 0.2 | hunt number | -47 ± 41 | fewer | none | fails |
| 9 | `L75b` | 0.2 | clock | -26 ± 44 | not told apart | none | cannot be told |
| 10 | `L75b` | 0.5 | clock | -7 ± 12 | not told apart | none | cannot be told |
| 11 | W1 | 0.2 | clock | -32 ± 50 | not told apart | rise | explains |
| 12 | W1 | 0.5 | clock | -13 ± 11 | fewer | rise | fails |

**6. Headline.** The rival explains 5 of 12, fails in 3 and cannot be told in 4. It is **not the main story** and is not wrong as the main story either: **neither**. The reason is that the two mismatched references differ. The clock lies well below the locked worlds, so the rival can work for it. The hunt number lies close to them, so its deficit needs another cause.

**7. The other 9 pairs.** With W0 cues the lean of the hunt number helped it in T-5754, so its `Dg` lies below its `D`: -74 ± 48 at share 0.2 and size 7 ("fewer", where `D` was not told apart), -19 ± 36 at share 0.5 (not told apart), 0 ± 16 at size 29 (not told apart, where `D` was "more"). The other six (`L50a` hunt number at 0.5; `L50b`, both references and shares; `L75b` hunt number at 0.5) are not told apart.

**What makes them fail.** In 1: one cell above 2%. In 2: one lean. In 3 and 4: another sign, side or number of leans than written, and each lean of the table is scored by itself. In 5 and 7: a word that is not the one written, or a `Dg` more than 30 away at share 0.2 and size 7, or more than 12 away elsewhere. In 6: another verdict, or a count of 12 that is more than 2 away from the one written. A wrong prediction will be reported as wrong.

**What speaks against the rival whatever my numbers say**: a mismatched reference with `D` below 0 whose false alarms are balanced, or lean to the fall side.

## What this cannot show

The cells of T-5754 only: two lock draws per level, 7 encounters and one group at 29, one extract of 29 encounters and 44 tags, shares 0.2 and 0.5, a silence and no other response. A lean is read at the nominal cut only. The pairs share their studies. The interval is a resample of studies, and its coverage is not simulated; it does not cover other lock draws, extracts or whales. An analyst with a real pair knows neither the matched reference nor the null rate of their own, so `G50` compares references on the bench and is not a procedure. Nothing here is about whales.

## The program on numbers made up for the tests

The tests make studies of a normal score with 200 normal chance scores each, and count `low` and `high` with the function the run uses.

- A reference that is the matched one shifted down by a constant must lean to the rise side and have the word "fewer" under T-5754's two-sided reading, and must be "not told apart" under Reading 2, with `Dg` near 0. The rival must explain it.
- A reference that is the matched one with its own noise added to the centre in every study must stay "fewer" under Reading 2. The rival must fail.

These test the program. They are not runs of the bench.

## Commands and files

```sh
python3 -I experiments/tag-ref-side/test_side.py
python3 -I experiments/tag-ref-side/side.py --smoke N DIR [--jobs K]
python3 -I experiments/tag-ref-side/side.py --jobs K
```

The full command writes three files in this folder. None holds a time, a number of processes or a path, and all have the same bytes for any `K`.

- `checks.txt`: one line per check.
- `side.txt`: Reading 1 by null cell and by reference; for each planted group the finds on each side, the `G` of each reference with its two bracketing points, and the `Dg` lines; then the 12 verdicts and the headline.
- `sides.txt`: `low/high` of every study, one line for each null cell (18 lines of 2,000) and each planted cell (34 lines of 1,000), in seed order. About 0.5 MB.

`--smoke N DIR` runs the first N studies of every cell, holds them to checks B and P, and writes only to `DIR`: `smoke.txt`, `sides.txt` and `time.txt`. It is a test that the program runs, not a count of a cell. A bare call prints the usage and runs nothing.

The program imports the bench, `runs.py` (T-5632), `between.py` (T-5690), `mismatch.py` and `paired.py` (T-5734), `power.py` (T-5741) and `roc.py` (T-5754) and calls their functions. It changes none of their files. During a run it replaces some of their functions by wrappers and puts them back.

In the session that writes this plan only the tests and `--smoke 10` are run.

## Notes

A rule settled while the program is written goes here, with the date, before the full command is run.

Note of 2 January 2027, written with the program, after the tests and `--smoke 10` and before the full command. No rule, seed or prediction above changed.

- `side.txt` prints T-5754's words short: "fewer", "more", "not told apart". They are decided by its function.
- The smoke holds its first N studies to the first N steps of each line of `pvalues.txt`. It makes no count at the nominal cut, no split and no `G`.
- In the made-up cases of the tests the constant shift is 0.3 and the noise per study has a standard deviation of 0.7, both in units of the spread of the chance scores. In the shifted case `Dg` is held to less than a quarter of `D` in size and to the word "not told apart", because it carries the noise of 2,000 made-up null studies. A shift the other way must give "more" under the two-sided reading and a lean to the fall side.
- The program stops before the first group if the "fewer" lines of `roc.txt` are not the 12 pairs above, in that order.
- A correction to "What was already examined": about the first 30 to 45 steps of each line of `pvalues.txt` were on the screen, not "20 or so". They hold no side, and no prediction used them.

Note of 2 January 2027, by the supervisor, after the run. The full command was run once, on 8 processes, and ended without an error; every line of `checks.txt` passes (checks B, P and C of every group). `recount.py` was written by the supervisor from this plan and committed before the full command was run. It imports nothing from `side.py`, `roc.py`, `power.py`, `mismatch.py` or `paired.py`. It makes `low` and `high` of every study again with its own draw of listeners and strangers, its own plant and per-second score (those of the supervisor's second count of T-5741), its own reference sets and counts; it takes the loaded tags, the pools and the cue lists from the bench. From those counts it makes both readings again: the splits, their p and lean, `G50`, `Dg`, the resampled interval and its word, the 12 verdicts and the headline. Before the run it was tried in one way only: its two-sided steps were held to the steps T-5754 published (52 of 52 cells the same), and nothing of a side was printed. While writing it the supervisor saw the first eight kept pairs of two null cells in the smoke file of the first session (10 studies per cell). After the run it agrees with the run on everything it makes: `low` and `high` of all 52 cells (70,000 study readings), the 18 null cells, the 21 pairs, the 12 verdicts and the headline. Its print is `recount.txt`. `G40` and `G60` are not recounted. No rule of this plan changed.

Note of 2 January 2027, after the run. [`table.py`](table.py), its tests, [`tables.md`](tables.md) and [the result page](README.md) were written after the run, from `side.txt`, `checks.txt` and `recount.txt`. No study was run again. No rule, prediction or count above was changed. The page labels what it reads beyond this plan. One sentence above did not hold everywhere: "So the interval of `Dg` is wider than that of `D`" is true in 9 of the 12 pairs; in the other 3, all at share 0.5, the interval of `Dg` is a little narrower.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5821 and T-5821; the header of this plan keeps its placeholders. The page names who did what in its credits; the supervising session is Claude Code (Fable 5.2), and no person recounted anything.

Note of 2 January 2027, by the supervisor, after a review of the page. Five corrections. None changes a count, a word or a verdict.

1. `recount.py` printed "same" for the headline after comparing its three counts only. It now compares the word too. Its print for the committed run is unchanged, byte for byte.
2. The supervisor's note above and the docstring of `recount.py` said the score of each list and the plant are its own. The random stream, the plant, the score of every second, the mean of a list and the table of planted seeds come from the supervisor's second count of T-5741, which it loads. It is independent of `side.py`, `roc.py` and `power.py`, not of that earlier second count.
3. The docstring of `table.py` said every line of `side.txt` is held to `recount.txt`. The NULL, DG, PAIR and HEADLINE lines are. The falls and rises of a PLANTED line are held only to their sum.
4. The page quoted this plan's sentence on what speaks against the rival and named only the null cells behind the 12 pairs. The sentence has no such limit. The page now also names W0 cues under the hunt-number reference at 7 encounters and `L50b` under the clock reference.
5. The key of the page gave the two-sided p without its cap at 1.
