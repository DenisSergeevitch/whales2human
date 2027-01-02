# Plan: at 7 encounters, do the false-alarm counts depend on which hunts are locked, as they do at 29?

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any study of it was run. This task makes 544 counts. 68 of them were already published and were read: fifteen comparisons in four cells by [T-5690](../tag-world-between/README.md), and eight counts of `Rf` by [T-5734](../tag-ref-mismatch/README.md). The other 476 had not been computed.

**A check of methods.** No whale is tested. Every cue comes from a stranger, a tag of another encounter, so no listener heard it. Nothing is planted, so every study that is found is a false alarm. No real pair of tags of the same encounter is used. Nothing here can pass a check of the progress bar.

## What this asks

`Rf` compares the stranger a listener was given with other strangers of the same list. [T-5805](../tag-ref-locks/README.md) placed those other strangers by the clock, or by hunt number, while the cues followed partly locked hunts. At 29 encounters both counts moved with the lock draw, at both levels, and the clock reference was above the matched one in all 32 cells. [T-5737](../tag-lock-draws/README.md) found that 20 of the 28 readings of the fourteen other comparisons moved with the lock draw, at 29 encounters.

At 7 encounters only lock draws `a` and `b` have been run, each on its own seeds. T-5734 found the clock reference too generous with `L50b` and `L75a` and not with `L50a` and `L75b`. Locks and seeds changed together. Pull requests #5741 and #5754 read these references on planted studies of 7 encounters, on the same two lock draws.

So, at 7 encounters, with eight lock draws on two seed sets:

1. Does the count of `Rf` move with the lock draw, under the matched, the clock and the hunt-number reference?
2. Is the clock reference above the matched one in every cell?
3. Do the fourteen other comparisons hold under every lock draw?
4. Does a lock draw that runs high at 29 encounters run high at 7?

## The distinction, the unit, the comparison

There is no caller, recipient or behaviour of a whale to name. The distinction is **which** hunts of the cue world are locked, at a fixed chance of being locked.

The **unit** is the made-up study. Inside it the unit is the encounter: one listener and one stranger from outside that encounter. A study draws 7 of the 29 qualifying encounters **with replacement**. For the question about the locks the unit is the lock draw. There are eight per level, whatever the number of studies. For the question about the seeds there are two batches.

The **comparison** is a table of eight lock draws by two seed sets, per level and per reference (or per comparison). Along a row the locks are the same and the seeds differ. Down a column the seeds are the same and the locks differ. A second comparison is inside a study: the same study under the matched reference and under another one. A third sets the eight draws at 7 encounters beside the same eight at 29.

## The studies

All of this is the bench of [T-5605](../../tools/tag-onset-bench.md) ([plan](../tag-onset-bench/plan.md)), with the nearer-side count of [T-5632](../tag-bench-runs/plan.md), the worlds of [T-5690](../tag-world-between/plan.md), the lock draws of [T-5737](../tag-lock-draws/plan.md) and the change of reference of [T-5734](../tag-ref-mismatch/plan.md). The rules that decide a count are repeated here.

**Records.** The committed extract of [S2648R](../../SOURCES.md), 44 tags, file `s2648r_audit_rc_buzz.csv.gz`. A row is a click train (`RC`) or a buzz (`BUZZ`) from `GMTtime` to `GMTtime + duration`. A time goes to the grid as `floor(t + 0.5)` whole seconds. The grid of a tag runs from its first start to its last end.

**Hunts.** Rows of both labels are merged where they touch or overlap. A new hunt begins when the next piece starts more than 480 s after the last one ends. A hunt is kept when it is at least 600 s long. Hunts are numbered from 0 after the short ones are dropped. A buzz belongs to the first hunt with `start ≤ GMTtime ≤ end`.

**Encounters.** Two tags are joined when their records overlap or start within 12 hours of each other, and joins chain. An encounter qualifies when one of its tags has at least 50 buzzes. There are 29. The listener is the tag with the most buzzes, ties by name. The encounters are in the order of the listener's first time. A listener's strangers are all tags with at least 50 buzzes outside its encounter, sorted by name.

**Cues.** The buzz starts of a stranger that lie in one of its hunts, placed on the listener's grid by the world:

- **W0, the clock.** The same UTC time of day on the listener's record. Of the days that fit, the one nearest the middle of the record, and the earlier one in a tie.
- **W1, hunt number.** A buzz at a fraction of the stranger's hunt `k` goes to the same fraction of the listener's hunt `k`. It is dropped when the listener has no hunt `k`.
- **L50 and L75.** A buzz of a locked hunt goes where W1 puts it, any other where W0 puts it.

A cue is dropped when it is not at least 120 s inside both ends of the grid: index `j` is kept when `120 ≤ j ≤ length − 121`.

**Score.** At second `j`, buzz starts in seconds `j + 1` to `j + 120` minus buzz starts in seconds `j − 120` to `j − 1`. The score of a cue list is the mean over its cues, each cue counted, also when two fall on one second. The observed score of a study is the mean of its 7 list scores. A list with no cue is left out of that mean.

**A study of size 7.** Stream `b` of seed `s` is `numpy` PCG64 seeded with `(1000003 s + 9176 b) mod 2^32`. Stream 0 first draws the seven encounters in one call, `integers(0, 29, size=7)`, repeats allowed, and keeps them in the order drawn. Then, for each of the seven in that order, it draws one stranger, `integers(0, number of strangers)`. An encounter drawn twice votes twice, each time with a stranger of its own, which can be the same one.

**Rf.** Stream 13 draws, for the seven places in the same order, 200 strangers each: `integers(0, number of strangers, size=200)`, with the observed stranger allowed. A repeated encounter gets 200 fresh draws at each place. Chance set `m` is the mean over the seven places of the score of the `m`-th stranger's cue list, **placed by the reference world**. A list with no cue is left out of that mean.

**The fourteen others.** In the order of `runs.ORDER`, with `Rf` among them:

- `Zb`, `Zf`, `Zs`, `Zt` read the encounter means against zero: a bootstrap, sign flips, a sign test, a t-test. Each has one p.
- `Ta`, `Tn`, `S2`, `S20` move all cues of a listener by one offset round the record. Offsets nearer than 0, 60, 120 and 1,200 s are refused.
- `Ck` moves them by 120 to 1,200 s, earlier or later, not round a circle.
- `In` turns the cues inside each hunt and each gap.
- `Me` draws for each cue another second in the same third of the same hunt or gap, at least 120 s away. `Mp` pools those cues. `Mr` moves each run of cues (gaps of 240 s or less) as one piece.
- `Oh` takes the same fraction of another hunt of the listener.

Their full rules are in the plans of T-5605 and T-5632. None of them reads the reference strangers.

**The count.** For `Rf` and the ten others with chance sets, `low` is the number of chance sets at or below the observed score and `high` the number at or above it, with 1e-12 of slack and with an empty set on both sides. p = min(1, 2 (min(low, high) + 1) / 201). For `Zb`, `Zf`, `Zs`, `Zt` it is their only p. A study is **found** when p ≤ .05 (1e-12 of slack). The count is the number of found studies of 2,000. This is the nearer-side count. The bench's other count, by distance from zero, is never read here.

**The word** of a count comes from `tag_onset_bench._rate_word`: the 95% Wilson interval (z = 1.96) against 5%. Of 2,000, 80 or fewer is **too strict**, 81 to 119 **holds**, 120 or more is **too generous**.

## The locks and the seed sets

Hunt `k` of a stranger gets `u[k]` from `numpy.random.default_rng([770077, d, i, j]).random(hunts)`. `i` and `j` are the positions of the listener and the stranger in the sorted list of the 44 tag names, from 0. `hunts` is the number of hunts of the stranger. At level `q` hunt `k` is locked when `u[k] < q / 100`. The eight draws per level are `d` = 0 to 7, named `a` to `h`. One `u` serves both levels, so the readings at 50 and at 75 share their lock draws. They are the same lock draws as at 29 encounters.

The seed sets follow T-5737's rule carried to this size: the published seeds of draw `a` are set A, those of draw `b` are set B.

| Level | Set A | Set B |
| ---: | --- | --- |
| 50 | 308,000 to 309,999 | 312,000 to 313,999 |
| 75 | 316,000 to 317,999 | 320,000 to 321,999 |

No seed is new. None of them is a seed of the cells at 29 encounters. A shared seed keeps the seven encounters, their strangers and the 200 by 7 reference strangers the same under every lock draw and every reference, because streams 0 and 13 read no world. At a given seed the clock reference gives the same 200 chance scores under all eight lock draws. Only the observed score moves. The same is true of the hunt-number reference. Under the matched reference both move.

## The cells and the references

Cue worlds `L50a` to `L50h` and `L75a` to `L75h`, seed sets A and B, size 7, cue `buzz`, buzz score, no gap rule, nothing planted, the whole record (no exposure cut), 200 chance sets, 2,000 studies. That is **32 cue cells**.

Each study is built once. It is then read three times, with the two reference fields of each row (`alt_cues`, `alt_mean`) pointed by `mismatch.retarget` at the cue world itself (**matched**), at **W0** (the clock reference) and at **W1** (the hunt-number reference). `reflocks.one_study` does this.

That gives 96 readings of `Rf` and 14 other comparisons in 32 cells. The other-locks reference of T-5734, level 25 and other sizes are not run.

## The checks that can stop the run

The full command first removes an older `seven.txt` and an older `checks.txt`. A failed check writes `checks.txt` with the failure, returns an error, runs no further cell and leaves no result file.

- **Check W**, before any study. `locks.install` builds the cue lists of the 16 worlds and compares those of `L50a`, `L50b`, `L75a`, `L75b` with `between.install_worlds`: 9,184 lists and 232 blocks of stranger means.
- **Check P**, before any study. The counts at 29 encounters are read from [`reflocks.txt`](../tag-ref-locks/reflocks.txt): each line `CELL world=… size=29 … set=…` and the three lines `Rf ref=… k/2000` below it, up to the first `READ` line. There must be 96. `F` worked out from them must print as the published `F`, to three decimals: the lines `TWOWAY level=… ref=W0|W1 F=…` of the same file, and for the matched reference the lines `TWOWAY Rf F=…` of [`locks.txt`](../tag-lock-draws/locks.txt), the first below `READ level=50` and the second below `READ level=75`. Six values.
- **Check B**, on the four published cue cells, which run first (`a` on A and `b` on B at each level). The matched counts of all fifteen comparisons equal those of [`between.txt`](../tag-world-between/between.txt), the lines `CELL world=… size=7 … seeds=…` and the fifteen lines `NAME k/2000` below each. 60 counts.
- **Check A**, on the same four cells. The `Rf` counts under W0 and W1 equal those of [`mismatch.txt`](../tag-ref-mismatch/mismatch.txt), lines `CELL group=clock|hunt cue=… ref=… size=7 … seeds=…` and the `Rf k/2000` line below. 8 counts.
- **Check S**, after each of the 32 cells. In each study the p of each of the fourteen other comparisons is the same number under the three references. This is 32 by 14 by 2 = 896 lists of 2,000 p.

| Cue cell | Matched | Clock reference | Hunt-number reference |
| --- | ---: | ---: | ---: |
| L50a on A | 93 | 110 | 87 |
| L50b on B | 109 | 124 | 97 |
| L75a on A | 86 | 129 | 100 |
| L75b on B | 85 | 101 | 83 |

The other 28 cells have no published count to be held against.

The order of the run is L50a on A, L50b on B, L75a on A, L75b on B, then the other 28 in the order level, letter, set. The checks of a cell are made before the next cell starts. The result file lists the cells in the order level, letter, set.

## What was already examined

**Size 7, T-5690, of 2,000, matched reference.** The last four rows are cells of this task. W0 and W1 are T-5632's.

| World | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Rf | Mr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | 288 | 79 | 48 | 81 | 123 | 123 | 125 | 119 | 148 | 120 | 268 | 167 | 189 | 109 | 256 |
| W1 | 274 | 83 | 36 | 75 | 182 | 184 | 188 | 194 | 103 | 170 | 284 | 247 | 152 | 83 | 293 |
| L25a | 259 | 80 | 41 | 79 | 129 | 139 | 129 | 131 | 146 | 101 | 238 | 185 | 146 | 95 | 259 |
| L25b | 301 | 94 | 43 | 93 | 128 | 130 | 139 | 140 | 147 | 123 | 287 | 198 | 178 | 102 | 297 |
| L50a on A | 277 | 78 | 31 | 72 | 152 | 164 | 160 | 158 | 135 | 120 | 255 | 184 | 160 | 93 | 268 |
| L50b on B | 283 | 90 | 45 | 80 | 145 | 162 | 156 | 158 | 151 | 143 | 296 | 223 | 161 | 109 | 299 |
| L75a on A | 273 | 82 | 42 | 76 | 158 | 161 | 162 | 179 | 114 | 136 | 296 | 225 | 165 | 86 | 282 |
| L75b on B | 259 | 87 | 33 | 75 | 151 | 153 | 160 | 163 | 106 | 125 | 272 | 228 | 133 | 85 | 298 |

**Size 7, T-5734, `Rf` of 2,000**, with the paired split (found under the new reference only, against found under the matched one only):

| Cue world | Matched | Clock | Split | Hunt number | Split |
| --- | ---: | ---: | --- | ---: | --- |
| W0 | 109 | | | 113 | 41 against 37 |
| L25a | 95 | 83 | 20 against 32 | 84 | 32 against 43 |
| L25b | 102 | 113 | 36 against 25 | 109 | 43 against 36 |
| L50a | 93 | 110 | 49 against 32 | 87 | 25 against 31 |
| L50b | 109 | 124 | 49 against 34 | 97 | 25 against 37 |
| L75a | 86 | 129 | 61 against 18 | 100 | 33 against 19 |
| L75b | 85 | 101 | 53 against 37 | 83 | 26 against 28 |
| W1 | 83 | 144 | 84 against 23 | | |

Its other-locks counts at size 7 were read too: 83, 131, 101, 123, 116, 82 for the six `L` worlds in the same order.

**Size 29, T-5805 and T-5737, `Rf` of 2,000.** The mean of set A and set B, per lock draw:

| Reference | Level | a | b | c | d | e | f | g | h | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| matched | 50 | 98.0 | 99.5 | 111.5 | 96.0 | 97.5 | 86.5 | 98.5 | 103.0 | 1.112 |
| matched | 75 | 103.5 | 100.0 | 100.0 | 97.0 | 100.0 | 102.0 | 102.0 | 99.5 | 0.232 |
| clock | 50 | 128.5 | 110.5 | 134.0 | 102.5 | 145.5 | 120.5 | 118.0 | 124.5 | 4.783 |
| clock | 75 | 131.5 | 110.5 | 122.0 | 142.0 | 112.5 | 143.0 | 129.0 | 152.5 | 9.384 |
| hunt number | 50 | 84.5 | 90.0 | 106.5 | 80.0 | 117.5 | 82.5 | 74.0 | 110.5 | 7.329 |
| hunt number | 75 | 106.5 | 87.0 | 92.0 | 111.0 | 79.5 | 113.0 | 101.5 | 121.0 | 8.561 |

There the clock reference was too generous in 20 of 32 cells and the hunt-number reference in 2, with 4 too strict. The answer for the clock reference was "the lock draw" at 50 and "both" at 75. Its lock spread was 11.967 and 14.164 studies, against a seed spread left of 8.701 and 6.918. The rest of `reflocks.txt`, its page and its plan were read.

**Size 29, T-5737, F of the fourteen others.**

| Level | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Mr |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 3.167 | 3.317 | 8.129 | 4.203 | 4.317 | 4.179 | 6.175 | 8.054 | 3.036 | 53.957 | 5.600 | 1.856 | 8.150 | 15.114 |
| 75 | 1.502 | 1.747 | 5.896 | 0.721 | 16.552 | 7.447 | 7.628 | 10.062 | 8.495 | 28.915 | 4.961 | 5.394 | 3.361 | 7.276 |

Ten cross at each level. T-5737's plan worked out one more figure from draws `a` and `b`: the mean square of the fifteen ratios between the two draws, which is about 1 when the locks do nothing. It is 2.10 and 2.13 at 29 encounters, and 1.23 and 0.61 at 7.

**The worlds, T-5734.** The mean list score over the 29 listeners (`SCORE`) and the mean spread across a listener's strangers (`SPREAD`), no exposure cut. W0 −0.000155 and 0.087017; L50a +0.004220 and 0.089378; L50b +0.000206 and 0.090135; L75a +0.003675 and 0.090815; L75b +0.002966 and 0.088655; W1 +0.002772 and 0.093493. They are not known for draws `c` to `h` and are not computed here.

Draws `a` and `b` at 7 encounters are among the reasons the question was asked, so they are not fresh evidence for its answer. F is also printed for the six draws `c` to `h` alone.

## How it is read

The rules for `Rf` are those of [T-5805's plan](../tag-ref-locks/plan.md#how-it-is-read), applied here at size 7 and also to the matched reference. Those for the fourteen others are [T-5737's](../tag-lock-draws/plan.md#how-it-is-read). The program calls the functions of `reflocks.py` and `locks.py`. `A[d]` and `B[d]` are the counts of lock draw `d` on the two seed sets, n = 2,000.

**The table.** The 16 counts, each with the bench's word.

**Seeds.** `D[d] = A[d] − B[d]`. Beside the eight: their mean, their standard deviation `s` about that mean (divisor 7), the standard error `s / sqrt(8)`, and the spread two samples of one rate would have, `sqrt(2 n p (1 − p))` with p the mean of the 16 counts over n. The mean is more than two standard errors from 0 when `7 (ΣD)² > 4 (8 ΣD² − (ΣD)²)`, in whole numbers. Exactly two is "within two". The standard error takes the eight differences as independent once their shared shift is out. They share their studies, so this is not given. With that assumption and no shared shift, the mean is beyond two with chance 8.6%.

**Locks.** For each seed set: mean, standard deviation (divisor 7), smallest and largest of its eight counts, and `sqrt(n p (1 − p))`, the spread of independent samples of one rate.

**The two-way reading.** `T[d] = A[d] + B[d]`.

    F = sum of (T[d] − mean T)² / sum of (D[d] − mean D)²

- **The line is F ≥ 3.787**, the upper 5% point of F with 7 and 7 degrees of freedom. At or over it: "**the locks move this count**". Below it: "**not shown**", never "the locks do nothing". Whole numbers are compared: `1000 (8 ΣT² − (ΣT)²) ≥ 3787 (8 ΣD² − (ΣD)²)`. If the differences have no spread, the line is crossed when the sums have some, and F is printed as `undefined`.
- **The line needs** normal noise, of one size in the eight draws, and noise of the eight counts of a set that is independent between draws (or equally correlated between every two) once the shared part is out. The third is not given.
- **The orders**, beside the line and deciding nothing. The lock draws of set B are put in each of the 8! = 40,320 orders against those of set A. The share of orders whose F is at least the observed one is printed. This does not need the three assumptions.
- **How large.** The lock spread is `sqrt((Var T − Var D) / 4)`, and 0 when that is negative. The seed spread left is `sqrt(Var D / 2)`. The one-sided 95% limit of the first over the second is `sqrt((3.787 F − 1) / 2)`, and 0 when that is negative.
- **What the line can see**, T-5737's numbers. If the lock spread equals the seed spread left, F crosses in 38% of tries. At half of it, 12%. At one and a half times, 68%. At twice, 86%.
- **By chance.** Six readings of `Rf`, each crossing with chance 5%: 0.3 of them. They are not six independent looks. The levels share their lock draws and the references share their studies.
- **The six unseen draws.** F over `c` to `h`, line 5.050 (5 and 5 degrees of freedom). It decides nothing.

**The headline count.** In how many of the eight lock draws the count is too generous on both seed sets, on A only, on B only, on neither. "**mostly too generous**" when at least five are on both, "**mostly not too generous**" when at least five are on neither, "**split**" otherwise. "Holds" and "too strict" both count as not too generous.

**The answer**, for the clock reference at each level, to what T-5734 left open at 7 encounters:

| F | Mean of `D` | Answer |
| --- | --- | --- |
| crosses | within two standard errors of 0 | **the lock draw** |
| does not cross | more than two from 0 | **the seeds** |
| crosses | more than two from 0 | **both** |
| does not cross | within two | **not separated** |

**The published gap**, a description that decides nothing. For the clock reference, `A[a] − B[b]` (110 − 124 = −14 at 50, 129 − 101 = +28 at 75) is a part with the lock draw, `(T[a] − T[b]) / 2`, plus a part with the seed set, `(D[a] + D[b]) / 2`.

**The excess over the matched reference.** For each cue cell and each of the clock and hunt-number references, over the same 2,000 studies: `more` is the number of studies found under that reference and not under the matched one, `fewer` the other way round, `E = more − fewer`, and p is the exact two-sided binomial p of `more` against `fewer` at one half (1 when no study changes). Per level: how many of 16 are above 0, at 0 and below 0; how many splits have p ≤ .05 each way; the mean, standard deviation and standard error of `E` on A minus `E` on B; and the same F, line, orders and limit on `E`. F on `E` is a second view of the same studies and no independent evidence. No answer word is given for `E`.

**Question 2** is answered by one number: in how many of the 32 cells `E` of the clock reference is above 0. "In every cell" needs 32. 0 is not above 0.

**The fourteen others.** For each comparison and level: the 16 counts with their words, the lines above for seeds, locks, F, orders and unseen draws, and the headline count. Then:

- How many of the 14 cross at 50, at 75, and of the 28 together. By chance 1.4 of 28 would, 0.7 at a level. The crossings come in families: `Ta`, `Tn`, `S2` and `S20` nearly repeat one another, and so do `Me`, `Mp` and `Mr`.
- The same order of set B's lock draws is used for all fourteen, and for both levels together, in each of the 40,320 orders. The observed number of crossings, the mean over the orders and the share of orders with at least as many are printed. A share of .05 or less reads "more than chance".
- **Question 3** is answered by the words: for each comparison, how many of its 32 cells are too strict, hold and are too generous. It "holds under every lock draw" only when all 32 hold.

## Beside 29 encounters

- For each reference and level, F at 7 and the published F at 29 (check P), each with its word.
- For each reference and level, the eight draw means (mean of A and B) at 7 and at 29, and their **rank correlation** (Spearman). Equal means get the mean of their ranks. Ranks are kept as whole numbers (twice the rank), so no rounding decides a tie. rho is the correlation of the ranks.
- Its p is exact and two-sided: the share of all 40,320 orders of the eight ranks at 29 for which the size of rho is at least the observed size. It is worked out from the orders and not taken from a table. If one side has no spread, rho and p are `undefined`.
- p ≤ .05 with rho above 0 reads "**runs the same way**". p ≤ .05 with rho below 0 reads "**runs the opposite way**". Otherwise "**not shown**".

**What eight draws can see.** Without ties, p ≤ .05 needs a rho of 0.738 or more in size, and has chance 4.6% with no relation. In 40,000 tries with normal numbers, a true correlation of 0.5 between the draw means reaches it in 19%, 0.7 in 40%, 0.8 in 60% and 0.9 in 82%. The draw means carry seed noise, which makes the correlation that can be seen smaller than that of the locks' own effects. So "not shown" says very little. Six readings give 0.3 by chance, and they are not six independent looks.

A lock draw that runs high at both sizes points to the draw itself, because the two sizes share no study seed. They do share the 29 listeners and the strangers. No relation leaves noise of one size, or an effect of the locks that depends on the size. This reading cannot tell those apart.

F at 7 and F at 29 are two ratios from eight draws each. One over the line and one under it does not show that the locks matter less at one size. The lock spreads and their limits are there to say how different they can be.

## The headline

For the clock reference at 50 and at 75: the headline count and word, whether F crosses, the mean of `D` and the answer word. Then in how many of 32 cells `E` is above 0. Then the same count and F for the hunt-number and the matched reference. Then how many of the 28 readings of the fourteen others cross, and how many of the fourteen hold in all 32 cells. Then the six rank correlations.

## The strongest competing explanation of each outcome

- **F crosses for the clock or the hunt-number reference.** Chance, at 0.3 of six readings. The share of orders and F on the unseen draws are there for that.
- **F crosses for the matched reference.** Chance. The observed stranger and the chance strangers are draws from one list under any locks, so its true rate is 10 of 201, or a little less with ties, in every lock draw.
- **F does not cross.** Too few draws. The limit on the lock spread says what is still allowed. It is not evidence that 7 encounters are safe from the locks.
- **Too generous in some draws and not in others, with no crossing.** One rate near 6% in every draw gives counts on both sides of 120.
- **The mean of `D` is far from 0.** Two batches are samples. A batch of strangers that runs high runs high under all eight draws.
- **`E` is above 0.** The reference strangers spread less than the cue strangers, or sit at another mean. This run does not separate the two.
- **`E` is not above 0 in some cells.** An excess of the same true size in every cell, with the noise of about 80 changed studies, gives some cells at or below 0.
- **Few of the fourteen cross.** Too few draws again, and not safety.
- **A rank correlation is large.** Chance, or a few draws at the ends. The eight draws are shown.

## Predictions

Written from the published counts above. No study was run.

**Where the numbers come from.** A reference that differs from the cue world finds more when the cue lists sit at another mean, or spread more. In normal numbers, with `g` the gap of the means, `σ` the spread, `r` the ratio of the spreads and `n` the encounters, the count is about 99.5 + 229 `g² n / σ²` + 458 (`r` − 1). The gap term shrinks with `n`. The spread term does not. With T-5734's figures this gives, for the clock reference on L50a, L50b, L75a and L75b, 129, 116, 132 and 117 at 29 encounters, where the means of A and B were 128.5, 110.5, 131.5 and 110.5. At 7 it gives 116, 116, 123 and 110, where 110, 124, 129 and 101 were published. The sketch is fitted to nothing, leaves out the differences between listeners, and is a reason and not a result.

So at 7 encounters the part of the lock effect that goes through the mean should be a quarter of what it is at 29. I expect a lock spread of about 5 to 8 studies for the clock reference, against a seed spread left of about 9. The line then crosses in one try of five to one of three.

| | Matched, 50 | Matched, 75 | Clock, 50 | Clock, 75 | Hunt number, 50 | Hunt number, 75 |
| --- | --- | --- | --- | --- | --- | --- |
| F | does not cross | does not cross | does not cross | does not cross | does not cross | does not cross |
| Draws too generous on A | 0 of 8 | 0 of 8 | 2 of 8 | 5 of 8 | 0 of 8 | 0 of 8 |
| Draws too generous on B | 0 of 8 | 0 of 8 | 4 of 8 | 3 of 8 | 0 of 8 | 0 of 8 |
| Headline word | mostly not too generous | mostly not too generous | split | split | mostly not too generous | mostly not too generous |
| Sign of the rank correlation with 29 | above 0 | above 0 | above 0 | above 0 | above 0 | above 0 |

Reasons.

- **F, clock.** As above. The call at 75 is the weaker one, because the lock spread was larger there at 29 (14.164 against 11.967).
- **F, hunt number.** Its lock spread at 29 was 14.943 and 13.348. The two lock draws at 7 differ by 10 and by 17 studies with locks and seeds together, which is no more than two samples of one rate do.
- **Draws of the clock reference.** The sketch and the four published counts put the mean near 116. With 12 studies of spread about four of ten cells reach 120. At 50 the published counts lean to B (matched 93 on A and 109 on B), at 75 the clock count leans to A (129 and 101).
- **Answer words, clock.** At 50 **not separated**, at 75 **not separated**. The mean of `D` is below 0 at 50 and above 0 at 75, and within two standard errors at both.
- **`E`, clock.** **Not** above 0 in all 32 cells, but in at least 28. The four published values are +17, +15, +43 and +16, about 20 in the mean, and a split of some 80 changed studies has a noise of 9. That leaves one or two cells of 32 at or below 0.
- **F on `E`.** Crosses in none of the four readings (clock and hunt number, 50 and 75).
- **Hunt-number cells.** Too generous in 0 of 32. The four published counts are 87, 97, 100 and 83. At 29 it was 2 of 32, with a larger lock spread.
- **Matched cells.** Too generous in 0 of 32.
- **The fourteen others.** 5 of the 28 readings cross, and a number from 2 to 9 counts as right. `In` is over the line at both levels: its F was 53.957 and 28.915 at 29. I name no other. The mean squares of T-5737's plan, 1.23 and 0.61 at 7, give no sign of a lock effect there.
- **Holding in every cell.** None of the fourteen holds in all 32 cells. `Zb`, `Me`, `Mp` and `Mr` are too generous in all 32, and `Zs` is too strict in all 32.
- **Rank correlations.** Above 0 in all six, and p ≤ .05 in none. For the clock and the hunt-number reference, the spread of the cue lists belongs to the lock draw and acts at both sizes. For the matched reference no relation is expected, and "above 0" is hardly better than a coin: in the published cells the draw of the two that is higher at 7 is also the higher one at 29, at both levels.

## What would make a prediction fail

Any word, sign or number of draws that is not the one stated. `E` of the clock reference above 0 in all 32 cells, or in fewer than 28: the first fails "not all", the second "at least 28". One hunt-number cell, or one matched cell, at 120 or more. A number of crossings among the fourteen outside 2 to 9, and `In` under the line at one level. One comparison of the fourteen that holds in all 32 cells. A rank correlation of exactly 0 fails the sign. Each is reported as it comes. No line is moved.

## What this cannot show

Eight lock draws and two seed sets. One extract, 44 tags, the same 29 encounters behind every study, so no count here is a sample of whales. Whole hunts are locked. Real companions may share parts of every hunt instead. Nothing is planted, so nothing here says how often a reference finds a real response. At size 7 the encounters are drawn with replacement, so a study can hold one encounter twice, and one pair of tags twice. The eight counts of a seed set share their strangers, and under the clock or the hunt-number reference they share their chance scores too. Levels 50 and 75 only, and they share their lock draws. The F line and the rank correlation are blunt with eight draws. A comparison or a reference that holds here is not shown to be safe on a real pair.

## Commands

The program is `experiments/tag-draws-seven/seven.py`. It imports the bench, `runs.py`, `between.py`, `mismatch.py`, `locks.py` and `reflocks.py` and calls their functions. `locks.py` holds its size and its seeds as constants, 29 and the seeds of that size. `seven.py` sets them to 7 and to the seeds above in its own process, and edits no file. The tests are `experiments/tag-draws-seven/test_seven.py`, on made-up records and counts, with no extract.

```sh
python3 -I experiments/tag-draws-seven/test_seven.py
python3 -I experiments/tag-draws-seven/seven.py --smoke N DIR [--jobs K]
python3 -I experiments/tag-draws-seven/seven.py --jobs K
```

`--smoke N` runs the first N studies of each of the 32 cells and writes only `DIR/smoke.txt`. Checks W, P and S apply to it. Checks A and B cannot, because the published counts are of 2,000. The last command makes the checks and the cells and writes `checks.txt` and `seven.txt`. Those two files hold no time and no job count, and are the same bytes for any K. A call with neither `--smoke` nor `--jobs` is refused, so that the long run is not started by accident. One thread is set for the numeric libraries before they are loaded.

The full command is not part of the session that writes this plan.

## Note, 2 January 2027, with the program, before the full command was run

Only the tests and the first 10 studies of each cell had been run. No rule, line or prediction above changed. Settled while writing the program:

- The lines keep the form of `reflocks.txt`. Lines about one of the fourteen others say `comp=NAME` where a line about `Rf` says `ref=NAME`, and their `READ` line says `reference=none`. Each `CELL` has the three counts of `Rf` and then the fourteen others.
- Lines that `reflocks.txt` does not have: `WORDS` (how many of the 32 cells are too generous, hold and are too strict, for each reference and each of the fourteen), `ABOVE` (in how many of 32 cells `E` is above 0, at 0 and below 0), `CROSS` (how many of the fourteen cross), `ORDERS … comps=14` (the same over the 40,320 orders), and `SIZES`, `MEANS` and `RANKS` (beside 29 encounters).
- The excess, the answer word and the published gap are not printed for the matched reference. It has no excess over itself.
- Checks P and W are both made before the program stops, so `checks.txt` shows both. Check S of a published cell is listed before its checks B and A. All are made before the next cell starts.
- When all eight ranks of one side are equal, `RANKS` prints `undefined` and `not-shown`.
- The readings that the smoke prints from 10 studies are there to exercise the format. Their words mean nothing.

Note of 2 January 2027, by the supervisor, after the run. The full command was run once, on 9 processes, in about 19 minutes, and ended without an error; every line of `checks.txt` passes. `recount.py` was written by the supervisor from this plan and committed before the full command was run. It imports nothing from `seven.py`, `reflocks.py`, `locks.py` or `mismatch.py`. It builds the lock worlds with its own placement, draw and lock rule, draws the 7 encounters and their strangers itself, and makes the reference sets, the nearer-side count and the paired split again. It takes from the bench the per-second buzz score of each listener and the finished W0 and W1 cue lists, so it is independent of this task's program and not of the bench. Before the run it was tried on the four published cue cells only: the matched counts of T-5690 and the clock and hunt-number counts of T-5734 at 7 encounters, 12 of 12 the same. After the run it agrees with `seven.txt` on all 96 readings, the counts and the paired splits; its print is `recount.txt`. `Rf` is the one comparison recounted. No rule of this plan changed.

Note of 2 January 2027, after the run. `table.py`, its tests, `tables.md` and the result page were written afterwards, from `seven.txt`, `checks.txt` and `recount.txt`. No study was run again. No rule, line, count or prediction above changed, and the text above is left as it was written.

1. **A correction about the orders.** The plan says of the share of the 40,320 orders: "This does not need the three assumptions." It needs neither normal noise nor one size of noise. It does need the noise to be exchangeable between the lock draws when the locks have no effect. Lock draws that resemble each other more than others would run together on both seed sets and make a small share more likely than it says. The draws were drawn independently by one rule, which is a reason to expect exchangeable noise and not a measurement of it. The same holds for the orders over the fourteen others. The plans of T-5805 and T-5737 carry the same correction.
2. **The turns.** The plan of T-5805 was also corrected on `Ta`, `Tn`, `S2` and `S20`: their chance scores do depend on the lock draw, because the offsets are added to cues that depend on it. This plan does not say otherwise. It says that the chance scores are the same under all eight lock draws for `Rf` under the clock and the hunt-number reference, where no such cue is read.
3. **On the page and not in this plan**, labelled there: how many of 32 cells would be too generous or too strict at a true 5%, T-5734's counts on draws `a` and `b` beside the sixteen counts of each level, and a few short remarks marked (b).
4. **Not judged:** the lock spread "of about 5 to 8" and the seed spread left "of about 9" that the predictions expect for the clock reference. The plan gives no tolerance for them. The page prints them beside what was found.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5827 and T-5827; the header of this plan keeps its placeholders. One sentence was added to the limits in the lead of the page: the F of the six lock draws `c` to `h` alone, which the page already gave further down.

Note of 2 January 2027, by the supervisor, after a review of the page. Corrections to the page, the programs and the notes above. No count, word or answer of the plan's rule changes.

1. **The standard error of the mean `D`** ("How it is read") leaves out that the eight lock draws of a seed set run on the same 2,000 studies. A batch that runs high by chance moves all eight `D` together, and the spread of the eight does not see it. The standard error over studies (each study's eight found flags from `recount.py` averaged; the variance of that mean over the 2,000 studies of each seed set, times 2,000, summed over the two sets, root) is 7.489, 8.822 and 7.703 at level 50 (matched, clock, hunt number) and 8.695, 10.410 and 9.292 at 75, against the plan's 4.686, 3.116, 3.223, 5.276, 5.897 and 3.944. With it two fair batches pass the plan's two-error line in about 2.0 of 6 readings (21%, 48%, 40%, 23%, 26%, 40%), not 0.5. The plan's answer words stay as the rule gives them. The page now says that the seed half of "both" is weak. The same rule is T-5805's, at 29 encounters.
2. The page said that two fair batches exceed the shift at 75 "in about one of three cases". That was the chance for one difference, not for a mean of eight. Against the standard error over studies the chances are about 6%, 9% and 3%, on shared studies.
3. The page explained F over the line as the lock draws differing "by more than the two seed sets differ within a draw". F takes the shift shared by the eight draws out first. For the hunt-number reference at 75 the root mean square of `D` is 22.4 and two lock draws of one seed set differ by 20.8 (root mean square over the 28 pairs of each set).
4. The chance count of the paired splits, 1.6 of 32, is an upper bound: the exact p is discrete, and the sum of its null chances over the 32 cells is 1.26 for the clock and 1.20 for hunt number. The rows of the mean of `D` and of the splits in the table of families are not in this plan.
5. The page gave the rule for the rank correlation without this plan's third word, "runs the opposite way".
6. The note above and the docstring of `recount.py` named two things that the second count takes from the bench. It also takes the loaded tags with their hunts, the encounters with their listeners and the stranger pools.
7. The page said `table.py` works out every line of `seven.txt` again. It takes F at 29 and the draw means at 29 as given; `test_table.py` holds them to T-5805's output.
8. `test_seven.py` had no cell with an excess of exactly 0, so "0 is not above 0" was not tested; its made-up counts now have one. An unused constant was removed from `table.py`. The key of the page gave p without its cap at 1.
