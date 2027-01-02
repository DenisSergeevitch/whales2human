# Plan: is a difference between two draws of the locks the locks or the seeds?

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task existed and before any new cell was run. Four of the 32 counts per comparison were already published by [T-5690](../tag-world-between/README.md) and were read. The other 28 had not been computed.

**A check of methods.** No whale is tested. Every cue comes from a stranger, a tag of another encounter, so no listener heard it. Nothing is planted. No real pair of tags of the same encounter is used. Nothing here can pass a check of the progress bar.

## What this asks

T-5690 built made-up worlds between the clock and hunts locked by number. It ran each middle level in two draws of the locks, `a` and `b`. Each draw had its own study seeds. At 29 encounters the two cells of a level differ by 1.96 spreads or more in 8 of 45 pairs of counts. Four of those 8 are at the two levels read here: In at 50, and S2, S20 and Mr at 75, of 30 pairs. That run cannot say whether the locks or the seeds did it.

With the seeds held apart from the locks, how much do the false-alarm counts of the fifteen comparisons depend on which hunts are locked, at a half and at three quarters, at 29 encounters? And on which side does `Ck` fall at 75?

## The distinction, the unit, the comparison

There is no caller, recipient or behaviour of a whale to name. The distinction is **which** hunts of a stranger are locked, at a fixed chance of being locked.

The **unit** is the made-up study. Inside it the unit is the encounter: one listener and one stranger from outside that encounter. Each study of size 29 uses each of the 29 qualifying encounters once. The eight draws of the locks are the unit for the question about the locks. There are eight of them per level, whatever the number of studies.

The **comparison** is a table of eight lock draws by two seed sets. Along a row the locks are the same and the seeds differ. Down a column the seeds are the same and the locks differ.

## The studies

All of this is the bench of [T-5605](../../tools/tag-onset-bench.md) ([plan](../tag-onset-bench/plan.md)), with the nearer-side count and the two added comparisons of [T-5632](../tag-bench-runs/plan.md) and the worlds of [T-5690](../tag-world-between/plan.md). The rules that decide a count are repeated here.

**Records.** The committed extract of [S2648R](../../SOURCES.md), 44 tags. A hunt is a run of click trains and buzzes with no gap over 480 s, at least 600 s long. A cue is a buzz start inside a hunt. An encounter joins tags that overlap or start within 12 hours. 29 encounters have a tag with at least 50 buzzes. The listener is the one with the most buzzes, ties by name. Its strangers are the tags with at least 50 buzzes outside its encounter, sorted by name.

**Score.** Buzz starts in the 120 s after the cue minus buzz starts in the 120 s before, on a grid of integer seconds. A cue whose two windows do not fit on the listener's record is dropped. The encounter mean is the mean over its cues. The study score is the mean of the encounter means. An encounter with no cue abstains.

**A study.** Seed `s` draws, from stream 0 of that seed, one stranger for each of the 29 listeners in the order of the encounters. Each comparison has a stream of its own, and 200 chance sets. Stream `b` of seed `s` is `numpy` PCG64 seeded with `(1000003 s + 9176 b) mod 2^32`.

**The fifteen comparisons**, in the order of `runs.ORDER`:

- `Zb`, `Zf`, `Zs`, `Zt` read the encounter means against zero: a bootstrap, sign flips, a sign test, a t-test. Each has one p.
- `Ta`, `Tn`, `S2`, `S20` move all cues of a listener by one offset round the record. Offsets nearer than 0, 60, 120 and 1,200 s are refused.
- `Ck` moves them by 120 to 1,200 s, earlier or later, not round a circle.
- `In` turns the cues inside each hunt and each gap.
- `Me` draws for each cue another second in the same third of the same hunt or gap, at least 120 s away. `Mp` pools those cues. `Mr` moves each run of cues (gaps of 240 s or less) as one piece.
- `Oh` takes the same fraction of another hunt of the listener.
- `Rf` draws another stranger from the same list, placed by the same world.

**The deciding count.** For the last eleven, `low` is the number of chance sets at or below the observed score and `high` the number at or above it, ties and empty sets on both sides, and p = min(1, 2 (min(low, high) + 1) / 201). This is the nearer-side count of T-5632. For `Zb`, `Zf`, `Zs`, `Zt` it is the only p. A study is **found** when p ≤ .05 (with 1e-12 of slack). The count is the number of found studies of 2,000. The rate at .10 decides nothing.

**The word** of a count comes from `tag_onset_bench._rate_word`: the 95% Wilson interval (z = 1.96) against 5%. Of 2,000, 80 or fewer is **too strict**, 81 to 119 **holds**, 120 or more is **too generous**.

## The locks

For a listener and a stranger, hunt `k` of the stranger gets `u[k]` from `numpy.random.default_rng([770077, d, i, j]).random(hunts)`. Here `i` and `j` are the positions of the listener and the stranger in the sorted list of the 44 tag names, from 0, and `hunts` is the number of hunts of the stranger. At level `q`, hunt `k` is locked when `u[k] < q / 100`.

A buzz of a locked hunt goes to the same fraction of the listener's hunt `k`, as in W1, and is dropped when the listener has no hunt `k`. Any other buzz goes to the same UTC time of day, as in W0. Kept cues are sorted.

**Eight draws per level**, `d` = 0 to 7, named by the letters `a` to `h`: `L50a` to `L50h` and `L75a` to `L75h`. `d` = 0 and 1 are the published `a` and `b`. One `u` serves both levels, so a hunt locked in `L50c` is locked in `L75c`. The readings at 50 and at 75 share their lock draws.

## The seed sets

| Level | Set A, the published seeds of draw `a` | Set B, the published seeds of draw `b` |
| ---: | --- | --- |
| 50 | 310,000 to 311,999 | 314,000 to 315,999 |
| 75 | 318,000 to 319,999 | 322,000 to 323,999 |

No seed is new. That is the design: the same seeds under other locks.

What a shared seed keeps the same, read from the code. Stream 0 does not read the world, so a seed draws the same 29 strangers under every lock draw. The offsets of Ta, Tn, S2, S20, Ck and In, the strangers Rf draws, and the resamples and sign patterns of Zb and Zf are the same too, except that the last two depend on how many encounters have a cue. Me, Mp, Mr and Oh start from the same stream, but they take one number per cue or per run, so their chance draws differ once the cue lists differ.

## Cells

Levels 50 and 75, size 29, cue `buzz`, buzz score, no gap rule, nothing planted, the whole record (no exposure cut), 200 chance sets, 2,000 studies. Eight draws by two seed sets by two levels is 32 cells. Four are published: `a` on A and `b` on B at each level. 28 are new. Size 7 is not run, and nothing here is about size 7. Level 25 is not run.

## What was already examined

**Size 29, T-5690, of 2,000.** The four columns of this task are the last four rows. The W0 and W1 rows are T-5632's.

| World | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Rf | Mr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | 150 | 98 | 57 | 86 | 121 | 117 | 129 | 123 | 149 | 114 | 270 | 171 | 213 | 105 | 222 |
| W1 | 123 | 82 | 47 | 77 | 156 | 163 | 165 | 158 | 81 | 335 | 261 | 236 | 135 | 90 | 247 |
| L25a | 146 | 100 | 58 | 95 | 124 | 127 | 130 | 125 | 122 | 116 | 249 | 175 | 174 | 111 | 223 |
| L25b | 140 | 95 | 47 | 89 | 137 | 147 | 136 | 132 | 160 | 160 | 317 | 177 | 191 | 102 | 278 |
| L50a on A | 171 | 112 | 49 | 101 | 157 | 155 | 160 | 167 | 134 | 133 | 258 | 190 | 157 | 94 | 283 |
| L50b on B | 138 | 91 | 41 | 81 | 147 | 135 | 147 | 150 | 114 | 189 | 272 | 208 | 184 | 103 | 249 |
| L75a on A | 158 | 100 | 54 | 94 | 182 | 175 | 182 | 185 | 120 | 202 | 278 | 211 | 168 | 102 | 306 |
| L75b on B | 136 | 87 | 61 | 84 | 150 | 146 | 146 | 146 | 97 | 206 | 262 | 222 | 140 | 96 | 251 |

**Size 7, the same worlds, of 2,000.** Read, and not cells of this task.

| World | Zb | Zf | Zs | Zt | Ta | Tn | S2 | S20 | Ck | In | Me | Mp | Oh | Rf | Mr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| W0 | 288 | 79 | 48 | 81 | 123 | 123 | 125 | 119 | 148 | 120 | 268 | 167 | 189 | 109 | 256 |
| W1 | 274 | 83 | 36 | 75 | 182 | 184 | 188 | 194 | 103 | 170 | 284 | 247 | 152 | 83 | 293 |
| L25a | 259 | 80 | 41 | 79 | 129 | 139 | 129 | 131 | 146 | 101 | 238 | 185 | 146 | 95 | 259 |
| L25b | 301 | 94 | 43 | 93 | 128 | 130 | 139 | 140 | 147 | 123 | 287 | 198 | 178 | 102 | 297 |
| L50a | 277 | 78 | 31 | 72 | 152 | 164 | 160 | 158 | 135 | 120 | 255 | 184 | 160 | 93 | 268 |
| L50b | 283 | 90 | 45 | 80 | 145 | 162 | 156 | 158 | 151 | 143 | 296 | 223 | 161 | 109 | 299 |
| L75a | 273 | 82 | 42 | 76 | 158 | 161 | 162 | 179 | 114 | 136 | 296 | 225 | 165 | 86 | 282 |
| L75b | 259 | 87 | 33 | 75 | 151 | 153 | 160 | 163 | 106 | 125 | 272 | 228 | 133 | 85 | 298 |

Also read: the ratios and added counts of [`draws.txt`](../tag-world-between/draws.txt) (Ck at size 29: 248 of 4,000 at 50, too generous; 217 of 4,000 at 75, holds), the positions in `worlds.txt`, and the tables of T-5605 and T-5632, among them that the plan's own count of a band gives very different rates from the nearer-side count for In, Me, Mp and Oh. That says the chance sets of those four are not centred where the cues' scores are.

One more figure worked out from those rows before this plan. If the locks did nothing, the mean square of the fifteen ratios (difference over the spread of two samples of one rate) would be about 1. At size 29 it is 2.10 at 50 and 2.13 at 75. At size 7 it is 1.23 at 50 and 0.61 at 75. The fifteen share studies, so each of these is worth far less than fifteen readings.

The question was asked because of these four columns, so they are not fresh evidence for its answer. The ratio below is also printed for the six unseen draws alone.

## Check W

It runs no study. This task builds its own cue lists for the 16 worlds, by calling `between.draw_u`, `between.place_buzzes` and the bench. For `L50a`, `L50b`, `L75a` and `L75b` every list must equal the list `between.install_worlds` gives: every listener, every stranger, with and without the exposure cut. That is 1,148 pairs by 2 by 4 = 9,184 lists. The stored stranger means that Rf reads (29 listeners by 2 by 4 = 232 blocks, buzz and click) must be equal as well. Any mismatch stops the command before a position is printed.

Then, for each of the 16 worlds: the position of each of the 29 listeners, and their median, minimum and maximum. The position is T-5690's. For one listener, `s` is the mean over its strangers of the share of placed cues that fall on one of its hunts, and the position is `(s(world) − s(W0)) / (s(W1) − s(W0))`. A stranger with no cue is left out.

## Check A

First part of the full run. The four published cells are run again through this task's own path, on this task's own lists. For each of the fifteen comparisons the deciding count must equal the one in [`between.txt`](../tag-world-between/between.txt). That is 60 counts. One mismatch stops the run: an error, no new cell, no result file, not even an older one. The full command also repeats the comparison of check W before check A, and a mismatch there stops it the same way.

The four rerun cells then take their places in the table.

## How it is read

Everything is read per comparison and per level. Write `A[d]` and `B[d]` for the counts of lock draw `d` on the two seed sets, n = 2,000.

**The table.** The 16 counts, each with the bench's word.

**Seeds.** The eight differences `D[d] = A[d] − B[d]`. Beside them their mean, their standard deviation about that mean (divisor 7), and the spread two samples of one rate would have, `sqrt(2 n p (1 − p))` with p the mean of the 16 counts over n. The mean of `D` is the shift between the two seed sets that all eight lock draws share.

**Locks.** For each seed set, the standard deviation of its eight counts (divisor 7), the smallest and the largest. Beside them `sqrt(n p (1 − p))` with p the mean of those eight counts over n, the spread of independent samples of one rate. The eight counts of a seed set share their strangers, so with no effect of the locks they should spread **less** than that. A spread below it does not show that the locks do nothing.

**The two-way reading.** Add and subtract the two counts of each lock draw: `T[d] = A[d] + B[d]` and `D[d] = A[d] − B[d]`. The statistic is

    F = sum of (T[d] − mean T)² / sum of (D[d] − mean D)²

This is the mean square between lock draws over the mean square left after lock draws and seed sets, in a two-way table with one count per place. If the locks do not move the rate, the sums and the differences spread alike. If a draw of the locks runs high, it runs high on both seed sets, and the sums spread more.

- **The reference** is the F distribution with 7 and 7 degrees of freedom. It takes the noise of a count as normal with one size in the eight draws, which is close for counts of 40 to 340 of 2,000.
- **The line** is **F ≥ 3.787**, its upper 5% point. At or over the line the page says "**the locks move this comparison's count**". Below it the page says "**not shown**", never "the locks do nothing".
- The program compares whole numbers: `8 ΣT² − (ΣT)²` against 3.787 times `8 ΣD² − (ΣD)²`. If the differences have no spread, the line is crossed when the sums have some, and not when they have none.

**How large.** `c = (Var T − Var D) / 4`, divisor 7, is the covariance of `A` and `B` over the eight draws. The **lock spread** is `sqrt(c)` studies of 2,000, and 0 when `c` is negative. The **seed spread left** is `sqrt(Var D / 2)`. The lock spread is at most `sqrt((3.787 F − 1) / 2)` times the seed spread left, a one-sided 95% limit, and 0 when that is negative. This limit says what a "not shown" still allows.

**What this line can see.** With eight draws it is blunt. If the lock spread equals the seed spread left, F crosses in 38% of tries. At half of it, 12%. At one and a half times, 68%. At twice, 86%.

**By chance.** Each reading crosses with chance 5% when the locks do nothing. That is 0.75 of the 15 comparisons at a level and 1.5 of the 30 readings. The expected number holds however the comparisons depend on each other. Its scatter does not: Ta, Tn, S2 and S20 nearly repeat one another, and so do Me, Mp and Mr, because the comparisons of a cell read the same studies. One odd table can cross in four places at once. So four crossings by a family count as one sign and not as four.

**How many cross, with that dependence kept.** Pair the lock draws of set A with the lock draws of set B in each of the 8! = 40,320 orders, the same order for all fifteen comparisons. With no effect of the locks every order is as likely as the true one, because the two seed sets share no study. For each order count the comparisons at or over the line. The page gives the number observed, the mean over the orders, and the share of orders with at least as many. It is given at 50, at 75, and for both together, with the same order used at both levels because they share the lock draws. A share of .05 or less reads "more comparisons cross than chance gives".

**What sharing a seed set does.** The eight counts of a column are not eight samples of studies. A batch of strangers that runs high runs high under every lock draw. That common part is in the mean of `D`, and it leaves both the sums' spread and the differences' spread. So the eight differences are not eight separate signs that the seeds matter: if their mean is far from 0, that is one sign. And all of this is for two batches of 2,000 studies.

**The six unseen draws.** F over `c` to `h` only, with 5 and 5 degrees of freedom and the line 5.050. It is printed beside the reading and decides nothing.

**The headline.** For each of the fifteen comparisons at 50 and at 75: in how many of the eight lock draws the count is too generous on both seed sets, on one only (and which), on neither. Holds and too strict both count as not too generous. A comparison reads "mostly too generous" when at least five of eight draws are on both, "mostly not too generous" when at least five are on neither, and "split" otherwise. `Ck` at 75 is read from that line.

## The strongest competing explanation of each outcome

- **F crosses.** Chance, at 1.5 readings of 30, arriving in families. The count over the 40,320 orders is there for that. `Rf` is a control for it: the observed stranger and the chance strangers are draws from one list under any locks, so its true rate is 10 of 201 or a little less (ties) in every lock draw. A crossing of Rf is chance.
- **F does not cross.** Too few draws. The limit on the lock spread is there for that.
- **The differences are large.** Two batches of seeds differ because studies are samples. That is not an effect of anything in the world.
- **A comparison is too generous on both sets in some draws only.** Its rate can sit near 6% in every draw and the counts fall on either side of 120. A mixed headline without a crossing of F is that case, and is not evidence that the locks matter.

## Predictions

Written from the published counts above. None of the new cells was run.

How large can the locks be? At size 29 a study averages 29 pairs. Which hunts are locked changes the score of each pair, but what moves the rate of a cell is the average over all 1,148 pairs, and that changes little from draw to draw. A small change of that average moves the rate only where the cues' scores and the chance sets are already off centre from each other. T-5605 shows that for In, Me, Mp, Oh and not for the turns and slides. So I expect a lock spread of about 5 to 8 studies for most comparisons, against a seed spread of 9 to 15, and more for In.

| Comparison | Crosses the line at 50 | Crosses the line at 75 | Reason |
| --- | --- | --- | --- |
| Zb | no | no | 171 against 138 at 50 is 1.95 spreads, but the encounter means are centred near zero |
| Zf | no | no | the same means, with a count that holds |
| Zs | no | no | small counts, 41 to 61 |
| Zt | no | no | as Zf |
| Ta | no | no | the chance sets are centred on zero, as the cues are |
| Tn | no | no | as Ta |
| S2 | no | no | as Ta; I read the 2.07 spreads at 75 as seeds |
| S20 | no | no | as Ta; I read the 2.24 spreads at 75 as seeds |
| Ck | no | no | 1.31 and 1.61 spreads, both within what seeds give |
| In | **yes** | **yes** | 133 against 189 at 50 is 3.25 spreads, and its chance sets are off centre |
| Me | no | no | 0.65 and 0.74 spreads |
| Mp | no | no | 0.95 and 0.56 spreads |
| Oh | no | no | 1.53 and 1.66 spreads |
| Rf | no | no | it cannot, except by chance |
| Mr | no | **yes** | 306 against 251 at 75 is 2.51 spreads; the call I hold least firmly |

- **How many cross.** Three are named. Given how blunt the line is, I expect some of the other 27 to cross: between 2 and 8 of the 30 readings in all.
- **Ck at 75.** Too generous on both seed sets in **0 of 8** draws, on neither in at least five ("mostly not too generous"). The published mean is 108.5 of 2,000. At that rate, with a lock spread of 6, a draw is on both sets with chance 5%, on one 25%, on neither 70%. `b` cannot be on both, because 97 on B is known. `a` is on at least one, because 120 on A is known.
- **Ck at 50.** Too generous on both in 3 of 8. "Split". `b` cannot be on both, because 114 on B is known.
- **Rf, Zf, Zt.** No draw is too generous on both seed sets, at 50 or at 75. Zs neither. For Rf a draw is on both with chance about 1 in 2,500, for Zf about 3 in 1,000.
- **The other ten** (Zb, Ta, Tn, S2, S20, In, Me, Mp, Oh, Mr) are too generous on both sets in at least 7 of 8 draws at both levels, except In at 50, in at least 6.
- **Seeds.** At 75 the mean of the eight differences is above 0 for Ta, Tn, S2 and S20, because I read those published gaps (29 to 39 studies) as seed set A running high.
- **Positions.** In each of the 16 worlds the median of the 29 positions is within 0.05 of the level, as in the published four (0.538 and 0.547 at 50, 0.788 and 0.776 at 75).

## What would make a prediction fail

A word at the line that is not the one in the table. A number of crossings outside 2 to 8. Ck at 75 on both sets in one draw or more, or on neither in four or fewer. Ck at 50 on both in a number other than 3; that it does not read "split" is a second failure. One draw of Rf, Zf, Zt or Zs on both. One of the other ten on both in fewer draws than stated. A mean difference at or below 0 for one of Ta, Tn, S2, S20 at 75. A median more than 0.05 from its level. Each is reported as it comes. No line is moved.

## What this cannot show

Eight draws of one way of locking whole hunts, on one extract and at one size. Two seed sets. The cells share the 29 listeners and the 44 tags, so nothing here is a sample of whales. Real companions may share parts of every hunt instead. A comparison that holds here is not shown to be safe on real pairs. The readings at 50 and at 75 share their lock draws and are not two independent looks. A comparison below the line is "not shown" to depend on the locks. It is not shown to be free of them.

## Commands

The program is `experiments/tag-lock-draws/locks.py`. It imports the bench, `experiments/tag-bench-runs/runs.py` and, from `experiments/tag-world-between/`, `between.py` and the reader of `between.txt` in `draws.py`. It calls their functions. The tests are `experiments/tag-lock-draws/test_locks.py`, on made-up records and counts, with no extract.

```sh
python3 -I experiments/tag-lock-draws/test_locks.py
python3 -I experiments/tag-lock-draws/locks.py worlds
python3 -I experiments/tag-lock-draws/locks.py --smoke N DIR --jobs K
python3 -I experiments/tag-lock-draws/locks.py --jobs K
```

`worlds` does check W and the positions and writes `worlds.txt`. `--smoke N` runs the first N studies of each of the 32 cells and writes only `DIR/smoke.txt`. The last command removes an older `locks.txt`, does the lists of check W, then check A, then the 28 cells, and writes `checks.txt` and `locks.txt`. Those files hold no time and no job count, and are the same bytes for any K. One thread is set for the numeric libraries before they are loaded.

The full command is not part of the session that writes this plan.

## Note, 2 January 2027, before any new cell was run

Two sentences above need a correction. No rule changes.

- Under "What was already examined", "The four columns of this task are the last four rows" should read: the four published cells of this task are the last four rows.
- Under "By chance", a crossing table "can cross in four places at once" means that one odd table of lock draws can take all four of Ta, Tn, S2 and S20 over the line together.

Three things settled while writing the program.

- When the differences have no spread, F and the limit on the lock spread are printed as `undefined`.
- A count is "on A only" or "on B only" in the headline, and "one" is the two added together.
- `--smoke` and a bare call: the long run starts only when `--jobs` is given without `--smoke`.

The `worlds` command was run before this note. Check W passed: 9,184 of 9,184 lists and 232 of 232 blocks of means. The medians at 75 are all within 0.05 of the level. At 50 seven of eight are, and `L50h` is not: 0.5567. So the prediction about the positions is wrong for that world.

## Note, 2 January 2027, by the supervisor, after the run

The supervisor ran `locks.py --jobs 12` at `f949989010`: exit 0, check W passed (9184 of 9184 lists, 232 of 232 means), check A passed 60 of 60. `checks.txt` and `locks.txt` are that run. `recount.py` is the supervisor's second count, written from this plan while the run was going and before any of its counts was read. Before the run ended it was run once, and the supervisor read only the lines that can be checked against published ones: the cue lists of the 16 worlds against the program's (2,296 of 2,296 lists in each world) and the four published `Rf` counts of T-5690 (94, 103, 102, 96 of 2,000). Its counts of the 28 new cells were on disk and were not read until the run had ended. It rebuilds the cue lists of every world from the lock rule and counts `Rf` in all 32 cells with its own draw of listeners and strangers, its own reference sets and its own nearer-side count. `recount.txt` is its output on `locks.txt`: 32 of 32 cells the same. It does not recount the fourteen comparisons other than `Rf`; those go through the bench's functions, and check A ties them to published cells in four of the 32 cells.

## Note, 2 January 2027, after the run

`table.py`, its tests, `tables.md` and the result page were written after the run, from `locks.txt`, `checks.txt`, `recount.txt` and `worlds.txt`. No study was run again. No rule above changed.

A correction to the note written before the run. It says that at 50 seven of eight medians are within 0.05 of the level and names `L50h` alone. Six of eight are. `L50f` is at 0.551904, which is 0.051904 above 0.50, and `L50h` is at 0.556701. The prediction about the positions is wrong for both. `worlds.txt` was right; it was misread.

Two things on the page are not in this plan and are labelled there: the split of the published gaps of T-5690 into a part with the lock draw and a part with the seed set, and two remarks about `Zs` and `In` at 50.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5737 and T-5737; the header of this plan keeps its placeholders.

Note of 2 January 2027, by the supervisor, after a review of the pull request. The plan names two assumptions behind the F line of 3.787: the noise of a count is normal, and of one size in the eight draws. It needs a third that the plan does not name. Once the part shared by a seed set is taken out, the noise of the eight counts of that set must be independent between the lock draws, or equally correlated between every two of them. The eight counts of a set use the same 2,000 seeds, so this is not given. If it fails, the 5% of the line, the powers and the one-sided limit are off by an unknown amount. The count over the 40,320 orders does not use that assumption: the eight lock draws are drawn alike and independently, so with no effect of the locks every pairing of the draws of set A with those of set B is as likely as the true one. The mean number of crossings over the orders, 0.8954 of 15 at 50 and 0.7438 at 75, is near the 0.75 the line promises, which gives no sign of a large failure in this run. No rule and no count changed.

Note of 2 January 2027, by the supervisor, after a review of T-5805, which uses this plan's count over the 40,320 orders. That count needs neither normal noise nor one size of noise. With no effect of the locks it still needs the noise to be exchangeable between the lock draws. The draws are drawn alike and independently, which is a reason to expect that and not a measurement of it. The result page says so now. No count, word or verdict changes.
