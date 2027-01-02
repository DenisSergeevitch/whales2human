# Plan: how many tag encounters a fresh stranger needs to find a planted silence

Written on 2 January 2027, before any program of this task existed and before any cell of this task was computed. Owner @OWNER, track T-XXXX, pull request #XXXX. The plan and the program are written from a brief. The full run is not part of this session. No cell at a size other than 7 or 29, and no cell with one cue in ten, has been computed.

**A check of methods.** No whale is tested, no published result is rescored, and nothing here can pass a check of the progress bar. The cues are taken from a tag the listener never met. The same 29 encounters and 44 tags as [T-5605](../../tools/tag-onset-bench.md) are used again. The real pairs of simultaneous tags are not scored.

## Why

[T-5645](../tag-bench-plants/plan.md) held each comparison to a cut that really is 5% in the made-up world the study was built in. That cut needs the null studies of that world. An analyst of real tags cannot take it, because the analyst does not know the world.

`Rf`, a fresh stranger, is the comparison whose null held 5% in every null cell T-5645 used. At the nominal cut p ≤ .05 it needs no such knowledge, as long as that null still holds. The question is how many encounters a study then needs before `Rf` finds a planted silence in 800 of 1,000 studies.

## What was already seen

All of T-5605, all of T-5632 and all of T-5645. The plans are `experiments/tag-onset-bench/plan.md`, `experiments/tag-bench-runs/plan.md` and `experiments/tag-bench-plants/plan.md`. The programs are `tools/tag_onset_bench.py`, `experiments/tag-onset-bench/rank.py`, `experiments/tag-bench-runs/runs.py` and `experiments/tag-bench-plants/plants.py`. The tables this task cuts against are `experiments/tag-bench-plants/plant.txt`.

T-5645 planted a silence on these records under the nearer-side count, cues as they are and thinned at 240 s, shares 0.2 and 0.5, sizes 7 and 29, worlds W0 and W1. Held to an honest cut, all twelve comparisons find a silence after one cue in five at 29 encounters in W0 (894 to 989 of 1,000) and none at 7 (345 to 506 of 1,000). Those honest shares are not what this task reads. No cell at another size, and no cell with one cue in ten, has been computed by anyone.

The lines this question starts from are the unthinned `Rf` lines in `experiments/tag-bench-plants/plant.txt`. One cue in five, cues as they are, W0:

```
Rf null 109/2000   5.45% Wilson z=1.96  4.5378- 6.5330 holds nominal05 384/1000  38.40% nominal10 522/1000  52.20% honest 345/1000  34.50% cut=0.039801 Wilson z=1.96 31.6180-37.5006 Wilson z=3.29 29.7440-39.5879
Rf null 105/2000   5.25% Wilson z=1.96  4.3555- 6.3161 holds nominal05 944/1000  94.40% nominal10 973/1000  97.30% honest 931/1000  93.10% cut=0.039801 Wilson z=1.96 91.3585-94.5116 Wilson z=3.29 89.9754-95.3015
```

The first line is size 7, seeds 100000 to 100999. The second is size 29, seeds 102000 to 102999. The nominal share is 384 of 1,000 at 7 encounters and 944 of 1,000 at 29. The null at .05 holds on both lines, 109 of 2,000 and 105 of 2,000.

The same file, still unthinned, gives these `Rf` nominal shares at .05. The null count is the null of that world and size. It does not depend on the silence.

| Silence | World | Size | Null at .05 | Nominal at .05 |
| --- | --- | ---: | --- | --- |
| one in five | W0 | 7 | 109/2000 holds | 384/1000 |
| one in five | W0 | 29 | 105/2000 holds | 944/1000 |
| one in five | W1 | 7 | 83/2000 holds | 683/1000 |
| one in five | W1 | 29 | 90/2000 holds | 1000/1000 |
| one in two | W0 | 7 | 109/2000 holds | 839/1000 |
| one in two | W0 | 29 | 105/2000 holds | 1000/1000 |
| one in two | W1 | 7 | 83/2000 holds | 994/1000 |
| one in two | W1 | 29 | 90/2000 holds | 1000/1000 |

On 2,000 studies the bench's 95% Wilson interval contains 5% for 81 to 119 studies inclusive, and not for 80 or for 120. That window is the one [T-5632](../tag-bench-runs/plan.md) states for this n. It is not a new threshold. `Rf` on the four unthinned nulls sits inside it. The lower limit rises above 5% at 120 of 2,000.

The five comparisons this task prints have these null counts on the same unthinned cells. Check A has to reprint them. `Tn`, `In`, `Zt` and `Mp` are not read for the question.

| | W0, 7 | W0, 29 | W1, 7 | W1, 29 |
| --- | --- | --- | --- | --- |
| Tn | 123/2000 too-generous | 117/2000 holds | 184/2000 too-generous | 163/2000 too-generous |
| In | 120/2000 too-generous | 114/2000 holds | 170/2000 too-generous | 335/2000 too-generous |
| Zt | 81/2000 holds | 86/2000 holds | 75/2000 too-strict | 77/2000 too-strict |
| Mp | 167/2000 too-generous | 171/2000 too-generous | 247/2000 too-generous | 236/2000 too-generous |
| Rf | 109/2000 holds | 105/2000 holds | 83/2000 holds | 90/2000 holds |

Nothing in this file states a nominal share at size 10, 14, 20 or 29r, or at one cue in ten, except as a prediction in [Predictions](#predictions).

## Method

The program imports `tools/tag_onset_bench.py`, `experiments/tag-onset-bench/rank.py`, `experiments/tag-bench-runs/runs.py` and `experiments/tag-bench-plants/plants.py` by path. It calls their functions. It does not copy their bodies. Where one of them already does what this plan says, the new program calls it.

The thread limits are set before numpy is imported, as `runs.py` sets them: `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` and `NUMEXPR_NUM_THREADS` are 1. One study is a function of its seed, its world, its size and its plant. The number of workers does not change a p. Results are reduced in seed order. The program tries a process pool and, if the pool cannot start, uses threads, as `runs.run_list` does. Workers take the bench's initializer.

### Records, window, score, worlds

Copied from [T-5605](../tag-onset-bench/plan.md). Nothing here is redefined.

The extract, the hashes, the 29 encounters, the listener and the stranger pool are those of T-5605. The program calls the bench's `ensure` and uses the encounters, the pool, the cache, the tags and the stored means. It does not rebuild them.

A tag qualifies with at least 50 buzzes. An encounter qualifies if it has at least one qualifying tag. 29 do. The listener is the qualifying tag in the encounter with the most buzzes. The stranger is one qualifying tag from outside the encounter, drawn uniformly. The draw list is the bench's pool, sorted by `ind`. No study pairs two tags from one encounter.

A hunt is merged `RC` and `BUZZ` intervals. A new hunt starts when the next interval begins more than 480 s after the previous one ends. A run of intervals is a hunt when its length is at least 600 s. A cue is a buzz start inside a hunt. The 19 buzz starts outside a hunt are dropped in every world. There are 686 hunts.

The window is 120 s. For a cue at integer second `c`, **before** is `[c − 120, c)` and **after** is `(c, c + 120]`. A cue whose window leaves the record is already absent from the cue list the bench stores. The **buzz score** of a cue is buzz starts after minus buzz starts before. The click score is not a cell of this task. It is not computed.

The encounter mean is the mean of that encounter's cues. An encounter with no cue left abstains. The study score is the unweighted mean of the encounter means that remain, except `Mp`, which weights every cue of the study equally. If none remain, p = 1 and the study is not found.

**W0** keeps the stranger's time of day, UTC, as T-5605 places it. **W1** maps the stranger's hunt k onto the listener's hunt k and keeps the fraction along the hunt. Extra hunts are dropped, not cycled. There is no thinning. Every cell uses the cues as the bench stored them.

### The draw

`tools/tag_onset_bench.py` `_picks` returns seven draws with replacement when the size is 7, and every index once when the size equals the number of encounters. It raises for any other size. The study builder of this task is in `sizes.py` because of that refusal. At sizes 7 and 29 it follows `build_study` call for call.

The generator is the study's branch 0, `tag_onset_bench.generator(seed, 0)`, which is `numpy.random.Generator(numpy.random.PCG64(mix(seed, 0)))`. The stream seed is `(seed * 1000003 + branch * 9176) mod 2^32`, from T-5605. The encounter draw, when there is one, is the first use of that generator. The stranger draws come next. The plant, when there is one, comes after the strangers. That is the place of `_picks` in `build_study`.

Let `n_enc` be 29, the number of qualifying encounters.

- **Sizes 7, 10, 14 and 20.** `rng.integers(0, n_enc, size=size)`, one call, then each index as an int. The same call the bench makes for size 7. Repeats are kept. A repeated encounter is a second row, with its own stranger.
- **Size 29.** `list(range(n_enc))`. The generator is not asked for an encounter index. The first numbers on stream 0 are the stranger indices. This is the bench's size 29, and T-5605's note that size 29 does not draw an encounter.
- **Size 29r.** `rng.integers(0, n_enc, size=29)`, one call. Twenty-nine encounters drawn with replacement from the same 29. The stranger stream then sits 29 draws later than it does at size 29. That is the change of draw at the same count. `29r` is not a size the bench accepts.

For each picked encounter, in that order, the stranger is `pool[int(rng.integers(0, len(pool)))]`, one call per encounter, as `build_study` does it.

### The silence

Copied from [T-5605](../tag-onset-bench/plan.md#responses-put-in). The function is `tag_onset_bench.plant_counts` with `how="silence"`.

Each cue is kept with probability `share`, independently, encounters in draw order and cues in time order. A kept cue deletes every buzz start in `(c, c + 120]`. Clicking is left as it was. Share 0.1 is one cue in ten. Share 0.2 is one cue in five. Share 0.5 is one cue in two. Chance sets read the planted record.

`plant_counts` copies the count arrays on each call. A repeated encounter therefore gets its own copy when a silence is planted, and the two rows do not share the deletions. That is T-5605's rule for size 7. The same call applies at 10, 14, 20 and 29r, because those sizes use the same builder. A null study does not copy the arrays. Nothing is deleted, and a repeated row reads the same record the bench would hand it.

### Comparisons

Five are printed. `Rf` is the one that is read. `Tn`, `In`, `Zt` and `Mp` are printed beside it and are not read for the question.

The program scores the buzz score by the bench's evaluator, with the hook `runs.install_band` installed, so each band returns the plan's count and records the nearer-side count. The nearer-side function is `rank.rank_p`. The program checks that `runs.rank_p` is that function. It then keeps the nearer-side p of `Tn`, `In`, `Mp` and `Rf`. `Zt` is `runs.student_p` on the encounter means of the buzz score. The other comparisons the evaluator computes are not printed. `Mr` is not computed. The click score is not computed. Adding or leaving out `Mr` does not move these five: each comparison has its own stream, and `Zt` draws no random numbers. `Me` and `Mp` share branch 10, so the evaluator still draws `Me` before it reads `Mp`. That draw is the bench's.

The definitions, from [T-5605](../tag-onset-bench/plan.md#the-comparisons) and from [T-5632](../tag-bench-runs/plan.md):

- **Tn.** Every cue of a listener moves by one offset, uniform around the record. An offset whose shorter distance around the circle to 0 is under 60 s is refused, and a fresh offset is drawn. The study score is the mean of encounter means. Branch 5.
- **In.** Inside each hunt, and inside each gap, one offset, uniform on the segment's integer length. The cues stay in that segment. The window may use the record outside the segment. Branch 9.
- **Mp.** For each cue, a second in the same third of the same hunt or gap, at least 120 s away. The study score weights every cue equally. The control draw is branch 10, shared with `Me`.
- **Rf.** Each chance set draws a new stranger for each listener, uniformly from that listener's pool, which may be the stranger the study drew. The same mapping, W0 or W1. The study score is the mean of encounter means. The observed score is one more set. Branch 13.
- **Zt.** A two-sided one-sample Student t-test of the encounter means against zero. The tail is `scipy.stats.t`, through `runs.student_p`, and from nowhere else. If fewer than two encounters have a cue, p = 1. If the sample variance is 0, p = 1 when the mean is 0 and p = 0 otherwise. p is capped at 1. `Zt` draws no random numbers.

A band has 200 chance sets. The nearer-side count, from `rank.py`, is `band_one` of T-4217 with the score as one more set. With `low` the sets at or below the observed score and `high` those at or above it, `p = min(1, 2 * (min(low, high) + 1) / 201)`. A tie, and a set with no cue left, count on both sides. The program does not reimplement it.

**Found** at a nominal cut means p ≤ .05, with the bench's tolerance: `runs._hits` counts `p <= threshold + 1e-12`. The same count at .10 is printed because check B compares it. It is not read for the question.

### The honest cut

The function is `tag_onset_bench.honest_cut`, called through `plants.honest_hit`. It is not reimplemented.

Sort the distinct null p-values. Keep those at which the share of null studies with p at or below the value, plus a tolerance of 1e-12, is at most 5%. The cut is the largest such p. The honest share is the share of planted studies with p at or below that cut. A tie at the cut is all in or all out. If no such p exists, the honest share is missing. That is the case T-5645 prints as `honest=missing`.

The null studies are the cell with the same world and the same size: 2,000 studies. The planted studies are the 1,000 of that cell. The p-values are the ones this task prints for that comparison. Size `29r` is cut against the `29r` null, not against the size-29 null.

### Wilson limits and the bench's word

The bench's `wilson(k, n, z)` and `_rate_word`. With `p = k / n` and z = 1.96,

```
mid = p + z^2 / (2n)
half = z * sqrt(p(1-p)/n + (z / (2n))^2)
den = 1 + z^2 / n
limits = (mid - half) / den, (mid + half) / den
```

**Holds** means the interval contains 5%. **Too generous** means the lower limit lies above 5%. **Too strict** means the upper limit lies below 5%. The program calls `_rate_word`. It does not reimplement the word.

### Cells

Buzz score, cues as they are, nearer-side p, 200 chance sets, worlds W0 and W1. No thinning. No click score. No early end of a hunt.

**Null cells.** Twelve. 2,000 studies each.

| Cell | Seeds | Where the seeds come from |
| --- | --- | --- |
| W0, size 7 | 0 to 1,999 | T-5645, which kept T-5605 |
| W0, size 29 | 2,000 to 3,999 | T-5645, which kept T-5605 |
| W1, size 7 | 4,000 to 5,999 | T-5645, which kept T-5605 |
| W1, size 29 | 6,000 to 7,999 | T-5645, which kept T-5605 |
| W0, size 10 | 200,000 to 201,999 | new, j = 0 |
| W0, size 14 | 202,000 to 203,999 | new, j = 1 |
| W0, size 20 | 204,000 to 205,999 | new, j = 2 |
| W0, size 29r | 206,000 to 207,999 | new, j = 3 |
| W1, size 10 | 208,000 to 209,999 | new, j = 4 |
| W1, size 14 | 210,000 to 211,999 | new, j = 5 |
| W1, size 20 | 212,000 to 213,999 | new, j = 6 |
| W1, size 29r | 214,000 to 215,999 | new, j = 7 |

A new null base is `200000 + 2000 * j`. The index j counts world (W0, then W1) and then size (10, 14, 20, 29r), from 0. The seeds of a cell are `base` through `base + 1999`.

**Planted cells.** Thirty-six. Silence, 1,000 studies each. Shares 0.1, 0.2 and 0.5. The formula base is `220000 + 1000 * j`. The index j counts share (0.1, 0.2, 0.5), then world (W0, W1), then size (7, 10, 14, 20, 29, 29r), from 0 to 35. A slot whose cell T-5645 already ran is left unused, and that cell keeps T-5645's seeds. Those cells are shares 0.2 and 0.5, sizes 7 and 29, both worlds. The seeds of a new cell are `base` through `base + 999`.

| j | Silence | World | Size | Seeds | Slot |
| ---: | --- | --- | --- | --- | --- |
| 0 | 0.1 | W0 | 7 | 220,000 to 220,999 | new |
| 1 | 0.1 | W0 | 10 | 221,000 to 221,999 | new |
| 2 | 0.1 | W0 | 14 | 222,000 to 222,999 | new |
| 3 | 0.1 | W0 | 20 | 223,000 to 223,999 | new |
| 4 | 0.1 | W0 | 29 | 224,000 to 224,999 | new |
| 5 | 0.1 | W0 | 29r | 225,000 to 225,999 | new |
| 6 | 0.1 | W1 | 7 | 226,000 to 226,999 | new |
| 7 | 0.1 | W1 | 10 | 227,000 to 227,999 | new |
| 8 | 0.1 | W1 | 14 | 228,000 to 228,999 | new |
| 9 | 0.1 | W1 | 20 | 229,000 to 229,999 | new |
| 10 | 0.1 | W1 | 29 | 230,000 to 230,999 | new |
| 11 | 0.1 | W1 | 29r | 231,000 to 231,999 | new |
| 12 | 0.2 | W0 | 7 | 100,000 to 100,999 | kept; formula 232,000 unused |
| 13 | 0.2 | W0 | 10 | 233,000 to 233,999 | new |
| 14 | 0.2 | W0 | 14 | 234,000 to 234,999 | new |
| 15 | 0.2 | W0 | 20 | 235,000 to 235,999 | new |
| 16 | 0.2 | W0 | 29 | 102,000 to 102,999 | kept; formula 236,000 unused |
| 17 | 0.2 | W0 | 29r | 237,000 to 237,999 | new |
| 18 | 0.2 | W1 | 7 | 104,000 to 104,999 | kept; formula 238,000 unused |
| 19 | 0.2 | W1 | 10 | 239,000 to 239,999 | new |
| 20 | 0.2 | W1 | 14 | 240,000 to 240,999 | new |
| 21 | 0.2 | W1 | 20 | 241,000 to 241,999 | new |
| 22 | 0.2 | W1 | 29 | 106,000 to 106,999 | kept; formula 242,000 unused |
| 23 | 0.2 | W1 | 29r | 243,000 to 243,999 | new |
| 24 | 0.5 | W0 | 7 | 108,000 to 108,999 | kept; formula 244,000 unused |
| 25 | 0.5 | W0 | 10 | 245,000 to 245,999 | new |
| 26 | 0.5 | W0 | 14 | 246,000 to 246,999 | new |
| 27 | 0.5 | W0 | 20 | 247,000 to 247,999 | new |
| 28 | 0.5 | W0 | 29 | 110,000 to 110,999 | kept; formula 248,000 unused |
| 29 | 0.5 | W0 | 29r | 249,000 to 249,999 | new |
| 30 | 0.5 | W1 | 7 | 112,000 to 112,999 | kept; formula 250,000 unused |
| 31 | 0.5 | W1 | 10 | 251,000 to 251,999 | new |
| 32 | 0.5 | W1 | 14 | 252,000 to 252,999 | new |
| 33 | 0.5 | W1 | 20 | 253,000 to 253,999 | new |
| 34 | 0.5 | W1 | 29 | 114,000 to 114,999 | kept; formula 254,000 unused |
| 35 | 0.5 | W1 | 29r | 255,000 to 255,999 | new |

### Seeds already used

Checked against the three plans before this program existed. No new seed falls in a range those tasks used.

T-5605 study seeds, from its plan under "Order and seeds". Each null, sensitivity, exposure, hunt-end and busy block is 2,000 studies: 0–1,999, 2,000–3,999, 4,000–5,999, 6,000–7,999, 8,000–9,999, 10,000–11,999, 12,000–13,999, 14,000–15,999, 16,000–17,999, 18,000–19,999, 20,000–21,999, 22,000–23,999, 24,000–25,999, 26,000–27,999. Each planted block is 1,000 studies at `100000 + 2000 * c` for c from 0 to 15, silence 0.2 then silence 0.5 then an early hunt end at 0.2 then at 0.5, worlds W0 then W1, sizes 7 then 29. The last of those is 130,000–130,999. The thousands in between, such as 101,000–101,999, are not study seeds. This task does not use them.

T-5632 uses those same null seeds for its tag cells, and T-5605's silence seeds for the plants it described and did not run. It also names four PCG64 seeds that are not study seeds: 71,007 and 71,029 for 10,000 normal samples, and 72,007 and 72,029 for 100,000 normal samples. `random.Random(0)` and `random.Random(1)` build the bootstrap lists and the sign-flip lists. They are not study seeds. A study seed of 0 is the first null study, which this task keeps on purpose.

T-5645 uses the four null blocks 0–7,999 and the eight silence blocks in the table above. Thinning did not change the seed. It added no study seed.

The new null seeds occupy 200,000–215,999. The new plant seeds occupy the "new" rows above, between 220,000 and 255,999. The highest earlier study seed is 130,999, and the four PCG64 seeds sit near 72,000. None of them lie in 200,000–215,999 or in 220,000–255,999. The kept seeds are exactly T-5645's seeds for those cells. They do not meet a new seed: the kept nulls end at 7,999 and the kept plants end at 114,999. The eight unused formula slots are not the seed of any cell. Two new plant blocks start 1,000 apart, so they do not meet each other. The null block ends at 215,999 and the first plant block starts at 220,000.

## Fixed by this brief

These rules are the brief's. They are not moved.

**Chosen after numbers were seen.** The numbers are the T-5645 cells named above, including the two `Rf` lines quoted in full. The choice of `Rf` as the comparison that is read, and of 800 of 1,000 as the bar, were made after those numbers were seen. No cell at another size, and no cell with one cue in ten, had been seen.

**Cells.** The twelve null cells and the thirty-six planted cells above. Buzz score, cues as they are, nearer-side p, 200 chance sets, worlds W0 and W1. Sizes 7, 10, 14, 20, 29 and 29r. Shares 0.1, 0.2 and 0.5. Null cells are 2,000 studies. Planted cells are 1,000 studies. The seeds are the table above.

**Comparisons printed.** `Rf` is read. `Tn`, `In`, `Zt` and `Mp` are printed with the same columns and are not read.

**Columns**, on each planted cell, for each of those five. The null count at .05 of the same world and size, with its 95% Wilson limits and the bench's word. The nominal share at .05, with its 95% Wilson limits. The nominal count at .10, because check B compares it. The honest share and the cut, as T-5645 defines them.

## Checks

Run by the full command in this order. A failed check is written with the counts. No threshold, window, size or comparison is changed after it. `test_sizes.py` is check C. It does not run inside the full command, and it does not read the extract. The command list below runs it before the smoke, which is before the full command.

**A, the four null cells.** Sizes 7 and 29, worlds W0 and W1, are recomputed on their kept seeds. For `Tn`, `In`, `Zt`, `Mp` and `Rf`, the null count at .05 matches the `null k/2000` on the unthinned lines of `experiments/tag-bench-plants/plant.txt`. That is the table in "What was already seen". Share 0.2 and share 0.5 of that file carry the same null for a world and a size. If they disagree with each other, or with the recomputed count, A fails. Twenty comparisons: four cells, five comparisons. A failure stops the run before any planted cell. `sizes.txt` is not written.

**B, the eight planted cells.** Sizes 7 and 29, shares 0.2 and 0.5, both worlds, cues as they are. For the same five comparisons, the nominal count at .05, the nominal count at .10, the honest share and the cut match `plant.txt`. The honest share matches as a count out of 1,000, or as `honest=missing` on both sides. The cut matches to six decimal places, or both sides are missing. Forty comparisons: eight cells, five comparisons. A failure stops the run before any new cell is computed, and before any new cell is written. `sizes.txt` is not written.

A and B are what show that the study builder equals the bench's `build_study` at sizes 7 and 29. The p-values come from the bench's evaluator and from `rank.rank_p` and `runs.student_p`. A builder that drew a different encounter, a different stranger or a different plant would miss the published counts.

**C, tests on made-up numbers, no extract.** `test_sizes.py` prints `ok <name>` for each of these. It does not load the extract and it does not read `plant.txt`.

- The draw at size 7 equals the bench's `_picks`, indices and the next integer on the generator, on more than one seed.
- At sizes 10, 14, 20 and 29r the draw has that many indices, each in `0 .. 28`, and repeats are kept. Across seeds 0 through 200, with 29 encounters, at least one draw of each of those sizes contains a repeated index. The bench's `build_study` raises on each of those sizes.
- At size 29 the draw is every index once, in order, and the generator is not advanced. It equals `_picks`.
- On a made-up record of 29 tags, no extract, the rows at sizes 7 and 29 equal `build_study` for a null study and for a silence: listeners, strangers, cue lists and buzz arrays. The size-7 seeds include one whose draw repeats an encounter.
- The ladder on made-up shares. Counts are out of 1,000 planted studies and out of 2,000 null studies. A null of 100 of 2,000 holds. A null of 200 of 2,000 is too generous. A null of 40 of 2,000 is too strict.
  - Shares 300, 500, 700, 800, 900 at sizes 7, 10, 14, 20, 29, null 100 of 2,000 at each. The shares are in order. The smallest enough size is 20.
  - Shares 300, 850, 700, 860, 900, null 100 of 2,000. The shares are out of order. The smallest enough size is 10. The line keeps every size.
  - Shares 900, 920, 930, 940, 950. Sizes 7 and 10 have a null of 200 of 2,000. Sizes 14, 20 and 29 have a null of 100 of 2,000. The shares are in order. Sizes 7 and 10 are not enough. The smallest enough size is 14.
  - Every ladder size has a null of 100 of 2,000 and a nominal share of 799 of 1,000. The smallest is `not-by-29`. A `29r` row with 1,000 of 1,000 and a null that holds does not enter the ladder.
  - Every ladder size has a null of 40 of 2,000 and a nominal share of 850 of 1,000. Too strict is still usable. The smallest is 7.
  - A nominal share of 800 of 1,000 is enough when the null is usable. A nominal share of 799 of 1,000 is not.
- The seed table. The cells in the two tables above are pairwise disjoint. Each kept cell equals the T-5645 interval for that cell. Each new cell is disjoint from every T-5605 study-seed interval named above and from the four PCG64 seeds 71007, 71029, 72007 and 72029. The eight unused formula bases are not the seed of any cell.

## What will be read

Fixed now, before the run.

1. `Rf` is **usable** at a world and a size when its null at .05 is not too generous. The lower 95% Wilson limit is at or under 5%. Too strict is usable. Too generous is not.
2. A size is **enough** for a silence in a world when `Rf` is usable there and its nominal share at .05 is at least 800 of 1,000.
3. For each world and each silence, the ladder is the sizes 7, 10, 14, 20 and 29, in that order. The answer is the smallest that is enough, or `not-by-29` when none is. `29r` is not on the ladder. The shares are **in order** when each nominal count is at least the count of the size before it. Otherwise they are **out of order**. The line still lists every size, and the smallest is still the first that is enough. The program does not smooth a ladder and does not drop a size.
4. The headline is W0, one cue in five.
5. Limits to state with the result. The sizes below 29 redraw encounters from the same 29, so this is a statement about studies built from these records and not about a wider population of encounters. At 29 every study has the same encounters, and only the strangers and the plant change. The silence is one form of response. In a real study the observed score is with the real companion, and `Rf` would also find any difference between a companion and a stranger that is no response, such as a shared place and hour.

The nominal cut is the one an analyst can take. The honest share is printed so a reader can see how far the nominal cut sits from a cut that holds 5%. The find rule does not read the honest share. On the two quoted lines the nominal share is 39 studies above the honest share at size 7 (384 against 345) and 13 studies above it at size 29 (944 against 931). A size can clear 800 on the nominal share and miss it on the honest share. The rule still calls that size enough. That is the brief's rule. It is what the question asks, because the analyst does not have the honest cut.

## Predictions

Written before any program of this task, from the published cells above. A wrong one is reported as wrong. No share at size 10, 14, 20 or 29r, and no share at one cue in ten, has been seen.

The curve used below is a normal approximation, not a cell. The study score is a mean of encounter means, so its standard error falls like one over the square root of the number of draws. A two-sided 5% cut then has power about `Φ(−1.96 + λ √n)`. The two published headline shares fix the line without assuming the 1.96: `Φ(−2.115 + 0.688 √n)` passes through 384 of 1,000 at 7 and through 944 of 1,000 at 29. It gives about 524, 677 and 832 of 1,000 at 10, 14 and 20. Forcing the critical value to 1.96 and fitting only the size-7 share, which is the draw the sizes below 29 actually use, gives about 512, 654 and 804 of 1,000 at those sizes, and about 924 of 1,000 at 29 draws with replacement.

**Headline.** W0, one cue in five. The nominal shares of `Rf` rise with size, so the ladder is in order. Sizes 7, 10 and 14 stay under 800 of 1,000. Sizes 20 and 29 are at or above it. The smallest enough size is 20. Both curves put the crossing between 14 and 20. On the size-7 curve, size 20 is only a little above the bar, so this call can miss by one size.

**One cue in ten.** Not by 29 in W0, and not by 29 in W1. Half the one-in-five shift, on the headline curve, is about 400 of 1,000 at 29 encounters in W0, and 55% of that shift is about 470 of 1,000. The published share at one cue in five is 944 of 1,000, so there is room to fall and still be short of 800. In W1 the size-7 share is 683 of 1,000 and the size-29 share is already 1,000 of 1,000, so the margin above the bar is hidden. Half of the shift implied by the size-7 share is about 700 of 1,000 at size 29, and 55% of that shift is about 780 of 1,000. Overlap of the 120 s windows makes one cue in ten a little more than half of one cue in five, not close to four fifths of it. The median gap between buzz starts on these tags is 66 s. Both worlds stay under 800. W1 is the one that sits nearer the bar.

**29r against 29.** On the headline, the `29r` nominal share comes out lower than the size-29 share, and the two 95% Wilson intervals overlap. The interval of 944 of 1,000, from the bench's formula at z = 1.96, runs from 92.80% to 95.66%. A second share on 1,000 studies has to be 911 of 1,000 or lower before its upper limit falls below 92.80%. The size-7 curve, extended to 29 draws with replacement, gives about 924 of 1,000, which still overlaps. This arithmetic is on the printed count. It is not a new cell.

**Usable.** `Rf` stays usable at every size in both worlds, including `29r`. The four published unthinned nulls are 83, 90, 105 and 109 of 2,000, and all four hold. Too generous starts at 120 of 2,000. The new sizes use the same comparison. I expect every new null to hold. Too strict would still be usable. I do not expect too strict either.

**One further ladder.** W1, one cue in five, is not the headline. The published shares are 683 of 1,000 at 7 encounters, which is not enough, and 1,000 of 1,000 at 29. The size-7 curve gives about 829 of 1,000 at 10 encounters. I expect the smallest enough size there to be 10.

One cue in two is already answered by the published cells. At 7 encounters the nominal share is 839 of 1,000 in W0 and 994 of 1,000 in W1, and both nulls hold, so 7 is already enough. That is not a prediction.

## What this can and cannot show

These are the same 29 encounters and 44 tags as T-5605, used by many earlier pages. Nothing here is new whales. The shares say how often `Rf`, at p ≤ .05, calls a silence that was put into these records. A size that is enough is not shown to be enough on another species, site or tag. A size that misses is not shown to be useless at another window or another hunt gap.

The sizes below 29 redraw encounters from these 29. The statement is about studies built from these records. It is not about a wider population of encounters. At 29 every study has the same encounters. Only the strangers and the plant change. `29r` puts the encounter draw back, at the same count of rows, and it is not part of the ladder.

The silence deletes buzzes in the two minutes after the cue and leaves clicking as it was. A response that is not that silence is not tested. In a real study the observed score is with the real companion. `Rf` would also find a difference between a companion and a stranger that is no response, such as a shared place and hour. `Rf` cannot see a pattern every stranger shares. That limit is T-5605's.

The bar is the nominal cut. It is a cut an analyst can take without knowing the made-up world. It is not the honest cut. Where the null is a little above 5% and still holds, the nominal share sits above the honest share, by 39 studies at the published size 7 and by 13 studies at the published size 29, both in W0 at one cue in five.

No published finding is rescored. A comparison that is too generous on the null does not make a finding wrong, and one that holds does not make it right. `Tn`, `In`, `Zt` and `Mp` are printed and not read.

## Commands

`experiments/tag-bench-sizes/sizes.py` and `experiments/tag-bench-sizes/test_sizes.py`. Numpy builds the arrays through the imported bench. The standard library does the counts, the Wilson limits and the file handles. `scipy.stats.t` supplies the tail of `Zt` only, through `runs.student_p`.

```sh
python3 -I experiments/tag-bench-sizes/test_sizes.py
python3 -I experiments/tag-bench-sizes/sizes.py --smoke 10 DIR
python3 -I experiments/tag-bench-sizes/sizes.py --jobs 4
```

`--smoke N DIR` runs the first N studies of every cell. The first N studies are the seeds `base` through `base + N - 1` of that cell. It writes the p-values and the seconds each study took into DIR. It does not write `checks.txt` or `sizes.txt`. Smoke output is never a result. The seconds are the study's own time. The smoke command uses one worker unless `--jobs` is also given.

`--jobs K` is the full run. It recomputes the four kept null cells and runs check A, then the eight kept planted cells and check B, and only then the new cells. It writes:

- `experiments/tag-bench-sizes/checks.txt` — check A, then check B. Each comparison has its own line, with the counts and PASS or FAIL.
- `experiments/tag-bench-sizes/sizes.txt` — one header per planted cell, in the order of the planted table above, then one line per comparison in the order `Tn`, `In`, `Zt`, `Mp`, `Rf`, then one `LADDER` line per world and silence for `Rf`. The ladder order is share 0.1, 0.2, 0.5, and within a share W0 then W1.

A header looks like this:

```
CELL world=W0 size=7 gap=none how=silence share=0.2 studies=1000 sets=200 seeds=100000-100999 cues=1233.7
```

`cues` is the mean number of cues over the studies of that cell, to one decimal. A comparison line looks like this:

```
Rf null 109/2000   5.45% Wilson z=1.96  4.5378- 6.5330 holds nominal05 384/1000  38.40% Wilson z=1.96 35.4354-41.4534 nominal10 522/1000  52.20% honest 345/1000  34.50% cut=0.039801
```

That line is the published size-7 cell. The nominal Wilson limits are the bench's formula on the printed count 384 of 1,000. They are not a new cell. A missing honest share is `honest=missing`, with no cut. A ladder line looks like this:

```
LADDER world=W0 share=0.2 Rf 7=384/1000 usable not-enough 10=.../1000 usable not-enough 14=.../1000 usable not-enough 20=.../1000 usable enough 29=944/1000 usable enough order=in smallest=20
```

`usable` or `not-usable`, then `enough` or `not-enough`. `order` is `in` or `out`. `smallest` is `7`, `10`, `14`, `20`, `29` or `not-by-29`. `29r` is not on the line.

The two files do not contain a clock time, a worker count, or a path outside the repository. The same bytes come out for any K. Progress goes to stderr. If A fails, the command writes `checks.txt`, does not write `sizes.txt`, and does not run a planted cell. If B fails, the command writes `checks.txt`, does not write `sizes.txt`, and does not run a new cell.

## Notes

A rule settled while the program is being written goes here, with the date, before the cell it affects is run.

2 January 2027. The supervisor ran the full command at commit `289dc72ee9`, `sizes.py --jobs 12` and again `sizes.py --jobs 7`. The two runs wrote the same bytes. `table.py`, its tests, `tables.md` and the result page were written afterwards from `checks.txt` and `sizes.txt`. No cell was run again.

Note of 2 January 2027, by the supervisor. `reread.py` and `reread.txt` were added after the page was written: other code that rebuilds the six ladders from the cell lines. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5655 and T-5655; the header of this plan keeps its placeholders.

Note of 2 January 2027, by the supervisor, after a review of the pull request. Nothing above this note was changed. In `sizes.py` the copied runner now calls `runs.run_list` with this program's study in its place, as this plan says a program should; a partial-run option that no caller used and two functions only the tests called were removed. The full command was run again on 12 processes: `checks.txt` and `sizes.txt` are the same bytes. `test_sizes.py` now compares the draw at 10, 14, 20 and 29r with the one call this plan fixes, and the rows with the bench's own builder given that draw; it also fails check B on a changed .10 count, honest share or cut. `table.py` lost eight constants nothing read, names a too generous null beside its verdict, and no longer says its prediction lines follow this plan's order; `tables.md` changed in that one sentence. `reread.py` now compares every word of a ladder line. The page's title and lead say that 20 is the smallest of the five sizes run and that 15 to 19 were not run, and its lead quotes the predictions in this plan's words.
