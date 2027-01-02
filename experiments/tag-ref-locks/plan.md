# Plan: is the clock reference too generous because of the lock draw or because of the seeds?

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any study of it was run. Of the 64 counts this task makes, eight were already published by [T-5734](../tag-ref-mismatch/README.md) and were read. The other 56 had not been computed. The 32 matched counts beside them were published by [T-5737](../tag-lock-draws/README.md) and were read.

**A check of methods.** No whale is tested. Every cue comes from a stranger, a tag of another encounter, so no listener heard it. Nothing is planted, so every study that is found is a false alarm. No real pair of tags of the same encounter is used. Nothing here can pass a check of the progress bar.

## What this asks

`Rf` compares the stranger a listener was given with other strangers of the same list. T-5734 placed those reference strangers by a rule the cues did not follow. With the reference placed by the clock, at 29 encounters, `Rf` was too generous with cues of lock draw `a` (125 of 2,000 at level 50, 136 at 75) and not with cues of lock draw `b` (104 and 101). Draw `a` and draw `b` ran on different study seeds. So that task could not say whether the locks or the batch of studies made the difference.

Here the locks and the seeds are crossed, as in T-5737. With cues from each of eight lock draws, on both seed sets, is `Rf` with its reference placed by the clock too generous, and does its count move with the lock draw or with the seed set? The same for the reference placed by hunt number.

## The distinction, the unit, the comparison

There is no caller, recipient or behaviour of a whale to name. The distinction is **which** hunts of the cue world are locked, at a fixed chance of being locked, while the reference strangers are placed by a rule that knows nothing of the locks.

The **unit** is the made-up study. Inside it the unit is the encounter: one listener and one stranger from outside that encounter. Each study uses each of the 29 qualifying encounters once. For the question about the locks the unit is the lock draw. There are eight per level, whatever the number of studies. For the question about the seeds there are two batches.

The **comparison** is a table of eight lock draws by two seed sets, per level and per reference. Along a row the locks are the same and the seeds differ. Down a column the seeds are the same and the locks differ. A second comparison is inside a study: the same study read under the matched reference and under another one.

## The studies

All of this is the bench of [T-5605](../../tools/tag-onset-bench.md) ([plan](../tag-onset-bench/plan.md)), with the nearer-side count of [T-5632](../tag-bench-runs/plan.md), the worlds of [T-5690](../tag-world-between/plan.md), the lock draws and seed sets of [T-5737](../tag-lock-draws/plan.md) and the change of reference of [T-5734](../tag-ref-mismatch/plan.md). The rules that decide a count of `Rf` are repeated here.

**Records.** The committed extract of [S2648R](../../SOURCES.md), 44 tags, file `s2648r_audit_rc_buzz.csv.gz`. A row is a click train (`RC`) or a buzz (`BUZZ`) from `GMTtime` to `GMTtime + duration`. A time goes to the grid as `floor(t + 0.5)` whole seconds. The grid of a tag runs from its first start to its last end.

**Hunts.** Rows of both labels are merged where they touch or overlap. A new hunt begins when the next piece starts more than 480 s after the last one ends. A hunt is kept when it is at least 600 s long. Hunts are numbered from 0 after the short ones are dropped. A buzz belongs to the first hunt with `start ≤ GMTtime ≤ end`.

**Encounters.** Two tags are joined when their records overlap or start within 12 hours of each other, and joins chain. An encounter qualifies when one of its tags has at least 50 buzzes. There are 29. The listener is the tag with the most buzzes, ties by name. The encounters are in the order of the listener's first time. A listener's strangers are all tags with at least 50 buzzes outside its encounter, sorted by name.

**Cues.** The buzz starts of a stranger that lie in one of its hunts, placed on the listener's grid by the world:

- **W0, the clock.** The same UTC time of day on the listener's record. Of the days that fit, the one nearest the middle of the record, and the earlier one in a tie.
- **W1, hunt number.** A buzz at a fraction of the stranger's hunt `k` goes to the same fraction of the listener's hunt `k`. It is dropped when the listener has no hunt `k`.
- **L50 and L75.** A buzz of a locked hunt goes where W1 puts it, any other where W0 puts it.

A cue is dropped when it is not at least 120 s inside both ends of the grid: index `j` is kept when `120 ≤ j ≤ length − 121`.

**Score.** At second `j`, buzz starts in seconds `j + 1` to `j + 120` minus buzz starts in seconds `j − 120` to `j − 1`. The score of a cue list is the mean over its cues, each cue counted, also when two fall on one second. The observed score of a study is the mean of the 29 list scores. A list with no cue is left out of that mean.

**A study.** Stream `b` of seed `s` is `numpy` PCG64 seeded with `(1000003 s + 9176 b) mod 2^32`. Stream 0 draws, for the 29 listeners in the order of the encounters, one stranger each: `integers(0, number of strangers)`.

**Rf.** Stream 13 draws, for the 29 listeners in the same order, 200 strangers each: `integers(0, number of strangers, size=200)`, with the observed stranger allowed. Chance set `m` is the mean over the 29 listeners of the score of the `m`-th stranger's cue list, **placed by the reference world**. A list with no cue is left out of that mean.

**The count.** `low` is the number of chance sets at or below the observed score and `high` the number at or above it, with 1e-12 of slack and with an empty set on both sides. p = min(1, 2 (min(low, high) + 1) / 201). A study is **found** when p ≤ .05 (1e-12 of slack). The count is the number of found studies of 2,000. This is the nearer-side count. The bench's other count, by distance from zero, is never read here.

**The word** of a count comes from `tag_onset_bench._rate_word`: the 95% Wilson interval (z = 1.96) against 5%. Of 2,000, 80 or fewer is **too strict**, 81 to 119 **holds**, 120 or more is **too generous**.

## The locks and the seed sets

Hunt `k` of a stranger gets `u[k]` from `numpy.random.default_rng([770077, d, i, j]).random(hunts)`. `i` and `j` are the positions of the listener and the stranger in the sorted list of the 44 tag names, from 0. `hunts` is the number of hunts of the stranger. At level `q` hunt `k` is locked when `u[k] < q / 100`. The eight draws per level are `d` = 0 to 7, named `a` to `h`. One `u` serves both levels, so the readings at 50 and at 75 share their lock draws.

| Level | Set A, the published seeds of draw `a` | Set B, the published seeds of draw `b` |
| ---: | --- | --- |
| 50 | 310,000 to 311,999 | 314,000 to 315,999 |
| 75 | 318,000 to 319,999 | 322,000 to 323,999 |

No seed is new. A shared seed keeps the observed strangers and the 200 by 29 reference strangers the same under every lock draw and every reference, because streams 0 and 13 read no world. At a given seed, the clock reference gives the **same 200 chance scores under all eight lock draws**, since W0 has no locks. Only the observed score moves. The same is true of the hunt-number reference.

## The cells and the references

Cue worlds `L50a` to `L50h` and `L75a` to `L75h`, seed sets A and B, size 29, cue `buzz`, buzz score, no gap rule, nothing planted, the whole record (no exposure cut), 200 chance sets, 2,000 studies. That is **32 cue cells**.

Each study is built once. It is then read three times, with the two reference fields of each row (`alt_cues`, `alt_mean`) pointed by `mismatch.retarget` at:

- **matched**: the cue world itself. This is the published cell.
- **W0**, the clock reference.
- **W1**, the hunt-number reference.

Each of the three readings goes through `runs.score_study`, the function the published cells went through. So the fourteen other comparisons are computed again under each reference, and check S can hold them equal. 32 cells by two references are **64 readings of `Rf`**. Eight are published: `a` on A and `b` on B, at two levels, under two references. 56 are new.

Size 7, level 25 and the other-locks reference of T-5734 are not run.

## The checks that can stop the run

The full command first removes an older `reflocks.txt`. A failed check writes `checks.txt` with the failure, returns an error, runs no further cell and leaves no result file.

- **Check W**, before any study. `locks.install` builds the cue lists of the 16 worlds and compares the four published ones with `between.install_worlds`: 9,184 lists and 232 blocks of stranger means.
- **Check M**, after each of the 32 cells. The matched `Rf` count and the counts of the fourteen other comparisons equal the counts in [`locks.txt`](../tag-lock-draws/locks.txt). 32 by 15 is 480 counts. The program reads each `CELL world=… size=29 … seeds=…` line and the fifteen lines `NAME k/2000` that follow it, and stops reading at the first `READ` line. The set is known from the first seed.
- **Check S**, after each cell. In each study the p of each of the fourteen other comparisons is the same number under the three references. This is 32 by 14 by 2 = 896 lists of 2,000 p. It shows that only `Rf` read the change.
- **Check A**, on the four published cue cells, which run first. The `Rf` counts under W0 and under W1 equal those of [`mismatch.txt`](../tag-ref-mismatch/mismatch.txt), lines `CELL group=clock|hunt cue=… ref=… size=29 … seeds=…` and the `Rf k/2000` line below. Eight counts:

| Cue cell | Clock reference | Hunt-number reference |
| --- | ---: | ---: |
| L50a on A | 125 | 85 |
| L50b on B | 104 | 93 |
| L75a on A | 136 | 110 |
| L75b on B | 101 | 87 |

The order of the run is L50a on A, L50b on B, L75a on A, L75b on B, then the other 28 in the order level, letter, set. The checks of a cell are made before the next cell starts. The result file lists the cells in the order level, letter, set.

## What was already examined

**Matched `Rf`, size 29, of 2,000, T-5737.** All 32 hold.

| Level | Set | a | b | c | d | e | f | g | h | Mean |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | A | 94 | 96 | 104 | 86 | 101 | 86 | 82 | 105 | 94.250 |
| 50 | B | 102 | 103 | 119 | 106 | 94 | 87 | 115 | 101 | 103.375 |
| 75 | A | 102 | 104 | 104 | 106 | 105 | 98 | 104 | 105 | 103.500 |
| 75 | B | 105 | 96 | 96 | 88 | 95 | 106 | 100 | 94 | 97.500 |

F is 1.112 at 50 and 0.232 at 75, both "not shown". The mean of `D` is −9.125 at 50 (standard deviation 13.239) and +6.000 at 75 (8.229).

**The turns.** `Ta`, `Tn`, `S2` and `S20` in the same 32 cells. Their chance sets are centred near zero and do not know the locks, which makes them the nearest published thing to a clock reference. Their F is 4.317, 4.179, 6.175 and 8.054 at 50 and 16.552, 7.447, 7.628 and 10.062 at 75: over the line in all eight. The mean of the four counts, rounded:

| Level | Set | a | b | c | d | e | f | g | h |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | A | 160 | 144 | 164 | 125 | 181 | 157 | 137 | 155 |
| 50 | B | 156 | 145 | 177 | 133 | 173 | 152 | 162 | 160 |
| 75 | A | 181 | 144 | 171 | 189 | 146 | 180 | 166 | 208 |
| 75 | B | 164 | 147 | 165 | 178 | 145 | 194 | 164 | 190 |

The rest of `locks.txt`, its page and its tables were read too. Ten of fifteen comparisons cross the line at each level.

**T-5734, size 29, of 2,000**, with the paired split it added after its results (found under the new reference only, against found under the matched one only):

| Cue world | Matched | Clock | Split | Hunt number | Split |
| --- | ---: | ---: | --- | ---: | --- |
| W0 | 105 | | | 93 | 26 against 38 |
| L25a | 111 | 97 | 16 against 30 | 77 | 16 against 50 |
| L25b | 102 | 106 | 25 against 21 | 98 | 28 against 32 |
| L50a | 94 | 125 | 57 against 26 | 85 | 18 against 27 |
| L50b | 103 | 104 | 28 against 27 | 93 | 13 against 23 |
| L75a | 102 | 136 | 52 against 18 | 110 | 27 against 19 |
| L75b | 96 | 101 | 38 against 33 | 87 | 15 against 24 |
| W1 | 90 | 117 | 44 against 17 | | |

At size 7, read and not cells here: clock reference 83, 113, 110, 124, 129, 101, 144 and hunt-number reference 113, 84, 109, 87, 97, 100, 83, in the same order of worlds. The other-locks counts were read as well (size 29: 92, 127, 104, 126, 122, 81).

The mean list score of a world over the 29 listeners (`SCORE`, no exposure cut) is −0.000155 in W0, +0.004220 in L50a, +0.000206 in L50b, +0.003675 in L75a, +0.002966 in L75b, +0.002772 in W1. The mean spread across a listener's strangers (`SPREAD`) is 0.0870, 0.0894, 0.0901, 0.0908, 0.0887 and 0.0935. These figures have not been computed for draws `c` to `h` by anyone, and are not computed here.

The question was asked because of the four clock counts of draws `a` and `b`, so those four are not fresh evidence for its answer. F is also printed for the six draws `c` to `h` alone.

## How it is read

The rules are those of [T-5737's plan](../tag-lock-draws/plan.md#how-it-is-read), applied to `Rf` under each reference. The program calls the functions of `locks.py`. Everything is per level and per reference. `A[d]` and `B[d]` are the counts of lock draw `d` on the two seed sets, n = 2,000.

**The table.** The 16 counts, each with the bench's word.

**Seeds.** `D[d] = A[d] − B[d]`. Beside the eight: their mean, their standard deviation `s` about that mean (divisor 7), the standard error of the mean, `s / sqrt(8)`, and the spread two samples of one rate would have, `sqrt(2 n p (1 − p))` with p the mean of the 16 counts over n.

**The standard error and what it assumes.** `s / sqrt(8)` takes the eight differences, once their shared shift is out, as independent draws of one spread. The eight share their studies, so this is not given. With that assumption and no shared shift, the mean is more than two standard errors from 0 with chance 8.6% (t with 7 degrees of freedom). It asks whether the eight draws share a shift between the two batches. It does **not** ask whether the two batches differ more than two batches of one rate do. For that the ruler is the two-sample spread, about 14 to 15 studies, which a shift shared by all eight draws can reach by chance.

The program compares whole numbers: with `Q = 8 ΣD² − (ΣD)²`, the mean is more than two standard errors from 0 when `7 (ΣD)² > 4 Q`. Exactly two is "within two".

**Locks.** For each seed set: mean, standard deviation (divisor 7), smallest and largest of its eight counts, and `sqrt(n p (1 − p))`, the spread of independent samples of one rate.

**The two-way reading.** `T[d] = A[d] + B[d]`.

    F = sum of (T[d] − mean T)² / sum of (D[d] − mean D)²

- **The line is F ≥ 3.787**, the upper 5% point of F with 7 and 7 degrees of freedom. At or over it: "**the locks move this count**". Below it: "**not shown**", never "the locks do nothing". Whole numbers are compared: `1000 (8 ΣT² − (ΣT)²) ≥ 3787 (8 ΣD² − (ΣD)²)`. If the differences have no spread, the line is crossed when the sums have some, and F is printed as `undefined`.
- **The line needs** normal noise, of one size in the eight draws, and noise of the eight counts of a set that is independent between draws (or equally correlated between every two) once the shared part is out. T-5737 named the third in a later note. It is not given here either.
- **The orders**, beside the line and deciding nothing. The lock draws of set B are put in each of the 8! = 40,320 orders against those of set A. The share of orders whose F is at least the observed one is printed. With no effect of the locks every order is as likely as the true one. This does not need the three assumptions. T-5737 used the orders to count crossings over fifteen comparisons. Here each reading has its own share.
- **How large.** The lock spread is `sqrt((Var T − Var D) / 4)`, and 0 when that is negative. The seed spread left is `sqrt(Var D / 2)`. The one-sided 95% limit of the first over the second is `sqrt((3.787 F − 1) / 2)`, and 0 when that is negative.
- **What the line can see**, T-5737's numbers. If the lock spread equals the seed spread left, F crosses in 38% of tries. At half of it, 12%. At one and a half times, 68%. At twice, 86%.
- **By chance.** Four readings (two references by two levels), each crossing with chance 5%: 0.2 of them. They are not four independent looks. The two levels share their lock draws and the two references share their studies.
- **The six unseen draws.** F over `c` to `h`, line 5.050 (5 and 5 degrees of freedom), beside the reading. It decides nothing.

**The headline count.** In how many of the eight lock draws the count is too generous on both seed sets, on A only, on B only, on neither. "Holds" and "too strict" both count as not too generous. "**mostly too generous**" when at least five are on both, "**mostly not too generous**" when at least five are on neither, "**split**" otherwise.

**What the two signs mean.**

- A mean of `D` far from 0 with F not shown: the count moved with the batch of studies, in the same direction under all eight lock draws, and no effect of the locks is shown. It is one sign, not eight, and two batches are all there are.
- F over the line: lock draws that run high on one batch run high on the other. The two batches share no study. The locks are then the cause within these worlds, up to the 5%. Whether they act through the mean of the cue lists or through their spread is not separated.

**The answer to T-5734's open point**, for the clock reference at each level:

| F | Mean of `D` | Answer |
| --- | --- | --- |
| crosses | within two standard errors of 0 | **the lock draw** |
| does not cross | more than two from 0 | **the seeds** |
| crosses | more than two from 0 | **both** |
| does not cross | within two | **not separated** |

With neither locks nor seeds at work, and the assumptions above, the first comes up in about 5% of tries and the second in about 8%. The program prints this word for the clock reference only.

**The published gap itself**, a description that decides nothing. For the clock reference, `A[a] − B[b]` (21 at 50, 35 at 75) is the sum of a part that goes with the lock draw, `(T[a] − T[b]) / 2`, and a part that goes with the seed set, `(D[a] + D[b]) / 2`. T-5737 split its gaps the same way after its results. Each part carries the noise of the four counts it is made of.

## The excess over the matched reference

For each cue cell and each of the two references, over the same 2,000 studies:

- `more` is the number of studies found under that reference and not under the matched one. `fewer` is the number found under the matched one and not under that reference.
- `E = more − fewer`, which is the count under that reference minus the matched count.
- p is the exact two-sided binomial p of `more` against `fewer` at one half: twice the smaller tail, at most 1, and 1 when no study changes.

Per level and reference: the 16 values of `E`; how many are above 0, at 0 and below 0; how many of the 16 splits have p ≤ .05, each way (0.8 of 16 by chance, and the cells of a seed set share their strangers, so the marks are a description and not 16 tests); the mean, standard deviation and standard error of `E` on A minus `E` on B; and the same F, line, orders, spreads and limit on `E`. "**the locks move this excess**" or "**not shown**".

`E` takes out what the matched count and the other count share, mostly the luck of a batch of strangers. It does not take out the matched count's own noise. F on `E` is a second view of the same studies. The four F on `E` add no independent evidence to the four F on the counts, and by chance 0.2 of them cross too.

No answer word is given for `E`.

## The headline

For the clock reference at 50 and at 75: the lock draws that are too generous on both seed sets, on one, on neither; whether F crosses; the mean of `D`; and the answer word. Then the same three for the hunt-number reference.

## The strongest competing explanation of each outcome

- **F crosses for the clock reference.** Chance, at 0.2 of four readings. The share of orders and F on the unseen draws are there for that. So is the matched reference, which cannot be moved by the locks and did not cross (1.112 and 0.232).
- **F does not cross.** Too few draws. The limit on the lock spread says what is still allowed.
- **Too generous in some draws and not in others, with no crossing.** One rate near 6% in every draw gives counts on both sides of 120. That is not evidence that the locks matter.
- **The mean of `D` is far from 0.** Two batches are samples. A batch of strangers that runs high runs high under all eight draws. It says nothing about the clock reference if the matched count moves as well, which is what `E` is there to show.
- **`E` is above 0.** The reference strangers spread less than the cue strangers, or sit at another mean. Either gives it. This run does not separate them.
- **The hunt-number reference is never too generous.** It may be too strict or blunt. Nothing is planted, so this run cannot tell a safe reference from one that finds nothing.

## Predictions

Written from the published counts above. No study was run.

**Where the numbers come from.** Under the clock reference the chance scores are the same for all lock draws, and only the observed scores move. That is also how the four turns work. Over the eight published cue worlds of size 29 (W0, L25a, L25b, L50a, L50b, L75a, L75b, W1) the mean of the four turn counts is 122.5, 126.5, 138, 159.75, 144.75, 181, 147, 160.5. Against it the clock count follows the least-squares line 20.6 + 0.615 × turns, with correlation 0.88 and about 7 studies left over. For W0 the clock count is the matched one. The hunt-number count follows 50.6 + 0.278 × turns, correlation 0.55, about 9 left over. Put through the turn counts of the 32 cells, the lines give:

| Level | Set | a | b | c | d | e | f | g | h |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50, clock | A | 119 | 109 | 121 | 98 | 132 | 117 | 105 | 116 |
| 50, clock | B | 117 | 110 | 130 | 103 | 127 | 114 | 120 | 119 |
| 75, clock | A | 132 | 109 | 126 | 137 | 111 | 131 | 123 | 149 |
| 75, clock | B | 122 | 111 | 122 | 130 | 110 | 140 | 121 | 138 |

The hunt-number line gives 85 to 101 at 50 and 91 to 109 at 75. Four of the eight points of the lines are cells of this task, and the lines are fitted to very little. They are a reason for the predictions and not a result.

| | Clock, 50 | Clock, 75 |
| --- | --- | --- |
| Too generous on set A | 3 of 8 | 6 of 8 |
| Too generous on set B | 3 of 8 | 5 of 8 |
| On both, on one, on neither | 2, 2, 4 | 5, 1, 2 |
| Headline word | split | mostly too generous |
| Sign of the mean of `D` | below 0 | above 0 |
| Mean of `D` against two standard errors | within | within |
| F | does not cross | crosses |
| Answer | not separated | the lock draw |

Reasons.

- **The counts of draws.** From the table: on A at 50 `a` (known, 125), `c` and `e`; on B `c`, `e` and `g`. At 75 all but `b` and `e`, less one on B for noise around 120.
- **The sign of `D`.** The matched `Rf` counts run higher on B at 50 (by 9.1) and on A at 75 (by 6.0), and the clock count shares those studies. The line from the turns leans the same way at both levels.
- **F.** The lock spread of the turns is 12 to 15 studies at 50 and 16 to 21 at 75. Times 0.615 that is about 8 and 12, against a seed spread left of about 8. By the numbers on what the line can see, F crosses in about four of ten tries at 50 and in about seven of ten at 75. Both calls are weak, the one at 50 weaker.
- **Hunt-number reference.** None of its 32 cells is too generous. F crosses at neither level. The headline word is "mostly not too generous" at both, with 0 of 8 on both sets. The largest value the line gives is 109 (`h` on A at 75), so a single cell at 120 is the likeliest way to be wrong.
- **`E`, clock reference.** Above 0 in most cells: at least 13 of 16 at 50 and at least 14 of 16 at 75. F on `E` does not cross at 50 and crosses at 75.
- **`E`, hunt-number reference.** Not above 0 in most cells: in at most 8 of 16 at each level. F on `E` crosses at neither. The line gives means of about 94 and 98 against matched means of 98.8 and 100.5.

## What would make a prediction fail

Any count of draws, word or sign that is not the one in the table. A mean of `D` of exactly 0 fails the sign. One hunt-number cell at 120 or more. `E` above 0 in fewer cells than stated for the clock reference, or in more than stated for the hunt-number one. Each is reported as it comes. No line is moved.

## What this cannot show

Eight lock draws and two seed sets. One extract, 44 tags, the same 29 listeners in every study, so no count here is a sample of whales. Whole hunts are locked. Real companions may share parts of every hunt instead. Size 29 only, levels 50 and 75 only, and the two levels share their lock draws. Nothing is planted, so nothing here says how often a reference finds a real response. The F line is blunt with eight draws: a lock spread as large as the seed spread left is missed in 62% of tries. The eight counts of a seed set share their strangers, and under one reference they share their chance scores too. A reference that holds here is not shown to be safe on a real pair.

## Commands

The program is `experiments/tag-ref-locks/reflocks.py`. It imports the bench, `runs.py`, `between.py`, `mismatch.py` and `locks.py` and calls their functions. The tests are `experiments/tag-ref-locks/test_reflocks.py`, on made-up records and counts, with no extract.

```sh
python3 -I experiments/tag-ref-locks/test_reflocks.py
python3 -I experiments/tag-ref-locks/reflocks.py --smoke N DIR [--jobs K]
python3 -I experiments/tag-ref-locks/reflocks.py --jobs K
```

`--smoke N` runs the first N studies of each of the 32 cells and writes only `DIR/smoke.txt`. Checks W and S apply to it. Checks A and M cannot, because the published counts are of 2,000. The last command makes the checks and the cells and writes `checks.txt` and `reflocks.txt`. Those two files hold no time and no job count, and are the same bytes for any K. A call with neither `--smoke` nor `--jobs` is refused, so that the long run is not started by accident. One thread is set for the numeric libraries before they are loaded.

The full command is not part of the session that writes this plan.

## Note, 2 January 2027, with the program, before the full command was run

Only the tests and the first 10 studies of each cell had been run. No rule, line or prediction above changed. Settled while writing the program:

- The full command removes an older `checks.txt` as well as an older `reflocks.txt` at its start, so a run that dies cannot leave an old pass beside it.
- The words are printed with hyphens: `the-locks-move-this-count`, `the-locks-move-this-excess`, `not-shown`, `the-lock-draw`, `the-seeds`, `both`, `not-separated`.
- When the differences have no spread, F and the limit on the lock spread are `undefined`, and the share of orders is worked out by cross-multiplication, so that it needs no division. When neither the sums nor the differences have a spread, the share is 1.
- The two-sample spread is printed for the counts (`RULER`) and not for the excess, because the two counts behind an excess are of the same studies.
- The readings that the smoke prints from 10 studies are there to exercise the format. Their words mean nothing.

Note of 2 January 2027, by the supervisor, after the run. The full command was run once, on 12 processes, and ended without an error: check W passed, check M gave the matched `Rf` count and the fourteen other comparisons of `locks.txt` in all 32 cells (480 of 480), check S found the fourteen other comparisons equal under each reference (896 of 896), and check A gave the eight published counts. `recount.py` was written by the supervisor from this plan and committed while the run was going, before any result was read. It imports nothing from `reflocks.py`, `locks.py` or `mismatch.py`: it builds the lock worlds with its own placement, draw and lock rule, and makes the score, the draw of strangers, the reference sets and the nearer-side count again. Before the run ended it was tried on one published cell only (`L50a` on set A: 94 matched and 125 by the clock, as published). After the run it agreed with `reflocks.txt` on all 96 readings, the counts and the paired splits; its print is `recount.txt`. `Rf` is the one comparison recounted. No rule of this plan changed.

Note of 2 January 2027, after the run. `table.py`, its tests, `tables.md` and the result page were written afterwards, from `reflocks.txt`, `checks.txt` and `recount.txt`. No study was run again. No rule and no prediction above changed. Two tallies on the page are not in this plan and are labelled there: the words of all 32 cells of each reference, and the counts of T-5734 beside the sixteen counts of each level.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5805 and T-5805; the header of this plan keeps its placeholders.

Note of 2 January 2027, by the supervisor, after a review of the page. Four corrections. None changes a count, a word or a verdict, and the text above is left as it was written.

1. The reason given for the prediction of the clock counts is wrong. The plan says that under the clock reference the chance scores are the same for all lock draws and only the observed score moves, and that "That is also how the four turns work." For Ta, Tn, S2 and S20 the bench adds the offsets to the cues of the study, and those cues depend on the lock draw. A shared seed fixes the offsets, not the chance scores. The fitted line from the turn counts is an association that was seen, with no mechanism behind it.
2. The plan says the share of the 40,320 orders does not need the three assumptions of the F line. It needs neither normal noise nor one size of noise. It does need the noise to be exchangeable between the lock draws when the locks have no effect. Draws that resemble each other more than others would run together on both seed sets and make a small share more likely than it says. The draws here were drawn independently by one rule, which is a reason to expect this and not a measurement of it. The same holds for the plan of T-5737, from which the argument was taken.
3. The supervisor's note above says the recount makes the score again. It does not. It averages the bench's per-second buzz score at the cue seconds, and it takes the bench's finished W0 and W1 cue lists for the two references. It is independent of `reflocks.py`, `locks.py` and `mismatch.py`, not of the bench.
4. One more remark on the page was read after the results and is now labelled so there: the two unequal spreads under the hunt-number reference at 50. In `table.py` the split of the published gap now calls the rule of `experiments/tag-lock-draws/table.py` and no longer repeats it.

Note of 2 January 2027, by the supervisor, after the review of T-5827 (the same reading at 7 encounters). One correction to this plan's rule for the seeds. No count, word or answer of the rule changes.

The standard error of the mean `D` ("How it is read": the standard deviation of the eight `D` over the root of 8) leaves out that the eight lock draws of a seed set run on the same 2,000 studies. A batch that runs high by chance moves all eight `D` together, and the spread of the eight does not see it. The standard error over studies (each study's eight found flags from `recount.py` averaged; the variance of that mean over the 2,000 studies of each seed set, times 2,000, summed over the two sets, root) is 6.890, 7.992 and 6.836 at level 50 (matched, clock, hunt number) and 8.355, 10.095 and 8.661 at 75, against 4.681, 4.351, 4.200, 2.909, 3.459 and 3.433 by the plan's rule. With it two fair batches pass the plan's two-error line in about 2.1 of 6 readings (17%, 28%, 22%, 49%, 49%, 43%), not 0.5. For the clock reference at 75 the mean `D` of +8.500 is 0.84 standard errors from 0. The answer "both" at 75 stays as the rule gives it; the page now says that its seed half does not stand outside the rule. F and the answer at 50 are not affected.

The ledger lines said the count differs between lock draws "by more than between seed sets". F takes the shift shared by the eight draws out first: it sets the spread between lock draws against how much the difference between the seed sets changes from draw to draw.
