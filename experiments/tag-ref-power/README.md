@lari4 · [#5741](https://github.com/DenisSergeevitch/whales2human/pull/5741) · T-5741 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](power.py) · [Tests](test_power.py) · [Table program](table.py) · [Table tests](test_table.py) · [Output](power.txt) · [Checks](checks.txt) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt)

# At 7 encounters, Rf with strangers placed by hunt number finds fewer planted silences than the matched reference in three of four made-up worlds (these Norwegian tag records, a silence after one cue in five)

[T-5734](../tag-ref-mismatch/README.md) found that `Rf` is not too generous in any of 14 null cells when its strangers are placed by hunt number. It did not say how often that reference finds a response. An analyst with a real pair cannot build the matched reference, because nobody knows how many hunts the two whales share. So this page plants a silence in made-up studies and counts how often `Rf` finds it at p ≤ .05, with the strangers placed by hunt number, as the cues are (matched), and by the clock.

**(a) The plan's reading.** At 7 encounters, with a silence after one cue in five, the hunt-number reference finds 508 of 1,000 studies in `L50a` against 573 matched (45 found only by hunt number, 110 only by matched: fewer), 550 against 561 in `L50b` (50 and 61: not told apart), 591 against 621 in `L75a` (40 and 70: fewer) and 603 against 671 in `L75b` (21 and 89: fewer). At level 75 the reading is fewer. At level 50 the draws disagree, so the plan makes no statement about that level. Under the clock reference the counts are 532 (fewer), 577 (not told apart), 649 (more) and 648 (not told apart). Those of `L50b` and `L75a` are not power, because that reference is too generous there with nothing planted (124 and 129 of 2,000). For the clock the draws disagree at both levels. At 29 encounters and the same share, the four worlds between are at 989 to 999 of 1,000 under every reference, and that ceiling hides any difference. With a silence after half of the cues, hunt number at 7 encounters finds 937, 939, 959 and 969 against 953, 939, 965 and 973, fewer only in `L50a`; at 29 encounters every cell is 1,000 of 1,000.

**Wrong predictions.** 10 of 27 rows were wrong, 16 right, and 1 cannot be told. The loss in `L75b` was larger than predicted (−68, predicted −40). Three of the four clock predictions at the headline were wrong, and so was the sentence that the clock finds more only in `L50b`: it finds more in `L75a`. The clock on W1 cues was predicted to find more and is not told apart. With W0 cues, hunt number was predicted to stay within 10 of 944 at 29 encounters and to lose about 15 at 7 encounters with share 0.5; it found 958, and 865 against 839. At share 0.5 and 7 encounters, four cells fell below the predicted 940, and the largest difference was 22, not at most 15.

**Limits.** The shares are nominal, at p ≤ .05, and no cut was matched between the references. A reference that is stricter with nothing planted can find fewer planted studies for that reason alone, and this run cannot say how much of a difference that is. The null counts of hunt number and matched are 87 and 93 of 2,000 in `L50a`, 97 and 109 in `L50b`, 100 and 86 in `L75a`, 83 and 85 in `L75b`. The null counts do not sort the results either: in `L75a` the reference with the higher null count finds fewer. So "fewer" means fewer at the nominal cut, and whether a reference is less able at an equal false-alarm rate is open. The unit is the made-up study. All studies draw from the same 29 encounters, so the cells are not independent samples of whales. The program plants the silence: nothing here says whether whales fall silent. This is a check of methods. It cannot move the progress bar, and no row of the discovery table changes.

## Key

- **`Rf`**: for each encounter it draws a stranger from that listener's own list and scores the stranger's cues on the listener's record. 200 such chance sets are the comparison. [The bench](../../tools/tag-onset-bench.md) defines it. A study is **found** when the nearer-side p of [T-5632](../tag-bench-runs/README.md) is at most .05.
- **W0**: a stranger's buzz is placed by the UTC time of day. **W1**: it is placed at the same fraction of the listener's hunt with the same number.
- **`Lq`**: a share q/100 of the stranger's hunts is placed as in W1 and the rest as in W0 ([T-5690](../tag-world-between/README.md)). `L50` and `L75` are the **levels** 50 and 75.
- **A draw**, `a` or `b`: one random choice of which hunts are locked.
- **Cue world**: how the cues are placed. **Reference**: how the strangers of `Rf` are placed. **Matched**: as the cues are. **Hunt number**: W1. **Clock**: W0.
- **The planted silence**, in the plan's words: "each cue is kept with probability `share` by one `rng.random() < share`. A kept cue deletes every buzz start of the listener in `(c, c + 120]`." Share 0.2 is one cue in five.
- **Power**, in the plan's words: "A found share is called **power** only where the null cell of the same cue world, reference and size is not too generous."
- **Null count**: studies of 2,000 found with nothing planted. 80 or fewer is too strict, 81 to 119 holds, 120 or more is too generous. These counts are published in T-5632, T-5690 and T-5734. The null studies have other seeds than the planted ones.

## What was run

24 groups: six cue worlds (W0, `L50a`, `L50b`, `L75a`, `L75b`, W1), shares 0.2 and 0.5, sizes 7 and 29 encounters. A group is 1,000 made-up studies, each read under two or three references. That gives 64 cells and 40 pairs of a reference with the matched one. W0 and W1 use the published seeds of the bench. The `Lq` groups use new seeds, 764,000 to 779,999, 1,000 for each group.

Each study is built and planted once, in its cue world. Then only the cue lists of the reference strangers change (`row.alt_cues`). They are scored on the planted record. The listeners, the cues, the planted record and the drawn strangers stay the same. So inside a group a pair isolates the reference. It does not say why the reference matters.

Check A asks the eight matched cells of W0 and W1 for their published counts. Check B asks, in every group, that nothing but the two p values of `Rf` changes between the references. Both passed. The method, with every constant, is in [the plan](plan.md).

## The reading rule

The plan's words: "The word of a pair is `fewer` or `more`, by the sign of the difference, when p ≤ .05, and `not-told-apart` otherwise. `not-told-apart` does not say the two are equal: the difference is printed beside it." The p is the exact two-sided binomial p of the studies found under one reference only. "Two of 40 would reach .05 by chance if no reference mattered, so a pair with p ≤ .05/40 is marked too."

"A statement about a level (50 or 75) needs the same word in both draws. Otherwise the draws disagree and no statement about the level is made."

In the tables, `More` counts the studies found under the named reference and not under the matched one. `Fewer` counts the reverse. Every found count has its null count beside it.

## The headline: 7 encounters, one cue in five

**(a) The plan's reading.** Hunt number finds fewer in `L50a`, `L75a` and `L75b`, and is not told apart in `L50b`. Two of the four pairs, `L50a` and `L75b`, also pass .05/40. All eight cells are power by the plan's rule.

| Cue world | Reference | Found | Matched | More | Fewer | Difference | p | Word | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | hunt number | 508/1000 (null 87/2000 holds) | 573/1000 (null 93/2000 holds) | 45 | 110 | -65 | below 0.000001 | fewer, also at .05/40 | power |
| L50b | hunt number | 550/1000 (null 97/2000 holds) | 561/1000 (null 109/2000 holds) | 50 | 61 | -11 | 0.342581 | not-told-apart | power |
| L75a | hunt number | 591/1000 (null 100/2000 holds) | 621/1000 (null 86/2000 holds) | 40 | 70 | -30 | 0.005447 | fewer | power |
| L75b | hunt number | 603/1000 (null 83/2000 holds) | 671/1000 (null 85/2000 holds) | 21 | 89 | -68 | below 0.000001 | fewer, also at .05/40 | power |

## The other shares and sizes

**(a) The plan's reading.** At 7 encounters and share 0.5, hunt number finds fewer in `L50a` and is not told apart in the other three worlds.

| Cue world | Reference | Found | Matched | More | Fewer | Difference | p | Word | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | hunt number | 937/1000 (null 87/2000 holds) | 953/1000 (null 93/2000 holds) | 16 | 32 | -16 | 0.029305 | fewer | power |
| L50b | hunt number | 939/1000 (null 97/2000 holds) | 939/1000 (null 109/2000 holds) | 18 | 18 | +0 | 1.000000 | not-told-apart | power |
| L75a | hunt number | 959/1000 (null 100/2000 holds) | 965/1000 (null 86/2000 holds) | 7 | 13 | -6 | 0.263176 | not-told-apart | power |
| L75b | hunt number | 969/1000 (null 83/2000 holds) | 973/1000 (null 85/2000 holds) | 3 | 7 | -4 | 0.343750 | not-told-apart | power |
| L50a | clock | 931/1000 (null 110/2000 holds) | 953/1000 (null 93/2000 holds) | 13 | 35 | -22 | 0.002088 | fewer | power |
| L50b | clock | 945/1000 (null 124/2000 too-generous) | 939/1000 (null 109/2000 holds) | 16 | 10 | +6 | 0.326940 | not-told-apart | null too generous: not power |
| L75a | clock | 960/1000 (null 129/2000 too-generous) | 965/1000 (null 86/2000 holds) | 18 | 23 | -5 | 0.532709 | not-told-apart | null too generous: not power |
| L75b | clock | 964/1000 (null 101/2000 holds) | 973/1000 (null 85/2000 holds) | 8 | 17 | -9 | 0.107752 | not-told-apart | power |

At 29 encounters no pair of the four worlds between is told apart, at either share. Most counts are at or near 1,000 of 1,000. A ceiling hides any difference there, so this is not a finding that the references are equal.

| Cue world | Reference | Found | Matched | More | Fewer | Difference | p | Word | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | hunt number | 990/1000 (null 85/2000 holds) | 992/1000 (null 94/2000 holds) | 1 | 3 | -2 | 0.625000 | not-told-apart | power |
| L50b | hunt number | 995/1000 (null 93/2000 holds) | 994/1000 (null 103/2000 holds) | 1 | 0 | +1 | 1.000000 | not-told-apart | power |
| L75a | hunt number | 997/1000 (null 110/2000 holds) | 998/1000 (null 102/2000 holds) | 0 | 1 | -1 | 1.000000 | not-told-apart | power |
| L75b | hunt number | 999/1000 (null 87/2000 holds) | 999/1000 (null 96/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| L50a | clock | 989/1000 (null 125/2000 too-generous) | 992/1000 (null 94/2000 holds) | 4 | 7 | -3 | 0.548828 | not-told-apart | null too generous: not power |
| L50b | clock | 994/1000 (null 104/2000 holds) | 994/1000 (null 103/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| L75a | clock | 997/1000 (null 136/2000 too-generous) | 998/1000 (null 102/2000 holds) | 0 | 1 | -1 | 1.000000 | not-told-apart | null too generous: not power |
| L75b | clock | 998/1000 (null 101/2000 holds) | 999/1000 (null 96/2000 holds) | 0 | 1 | -1 | 1.000000 | not-told-apart | power |

| Cue world | Reference | Found | Matched | More | Fewer | Difference | p | Word | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | hunt number | 1000/1000 (null 85/2000 holds) | 1000/1000 (null 94/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| L50b | hunt number | 1000/1000 (null 93/2000 holds) | 1000/1000 (null 103/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| L75a | hunt number | 1000/1000 (null 110/2000 holds) | 1000/1000 (null 102/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| L75b | hunt number | 1000/1000 (null 87/2000 holds) | 1000/1000 (null 96/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| L50a | clock | 1000/1000 (null 125/2000 too-generous) | 1000/1000 (null 94/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | null too generous: not power |
| L50b | clock | 1000/1000 (null 104/2000 holds) | 1000/1000 (null 103/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| L75a | clock | 1000/1000 (null 136/2000 too-generous) | 1000/1000 (null 102/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | null too generous: not power |
| L75b | clock | 1000/1000 (null 101/2000 holds) | 1000/1000 (null 96/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |

## The two ends: W0 and W1 cues

**(a) The plan's reading.** With W0 cues the hunt-number reference is the wrong one and the clock is the matched one. At share 0.2 and 7 encounters the two are not told apart. At share 0.2 and 29 encounters, and at share 0.5 and 7 encounters, hunt number finds more. So "fewer" is not the rule in every cue world.

| Share | Size | Cue world | Reference | Found | Matched | More | Fewer | Difference | p | Word | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | 7 | W0 | hunt number | 361/1000 (null 113/2000 holds) | 384/1000 (null 109/2000 holds) | 69 | 92 | -23 | 0.082626 | not-told-apart | power |
| 0.2 | 29 | W0 | hunt number | 958/1000 (null 93/2000 holds) | 944/1000 (null 105/2000 holds) | 18 | 4 | +14 | 0.004344 | more | power |
| 0.5 | 7 | W0 | hunt number | 865/1000 (null 113/2000 holds) | 839/1000 (null 109/2000 holds) | 59 | 33 | +26 | 0.008781 | more | power |
| 0.5 | 29 | W0 | hunt number | 1000/1000 (null 93/2000 holds) | 1000/1000 (null 105/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |

With W1 cues the clock is the wrong reference. It is not told apart from the matched one in any of the four groups. At 7 encounters it is too generous with nothing planted, so its two shares there are not power.

| Share | Size | Cue world | Reference | Found | Matched | More | Fewer | Difference | p | Word | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.2 | 7 | W1 | clock | 699/1000 (null 144/2000 too-generous) | 683/1000 (null 83/2000 holds) | 76 | 60 | +16 | 0.198181 | not-told-apart | null too generous: not power |
| 0.2 | 29 | W1 | clock | 1000/1000 (null 117/2000 holds) | 1000/1000 (null 90/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |
| 0.5 | 7 | W1 | clock | 987/1000 (null 144/2000 too-generous) | 994/1000 (null 83/2000 holds) | 4 | 11 | -7 | 0.118469 | not-told-apart | null too generous: not power |
| 0.5 | 29 | W1 | clock | 1000/1000 (null 117/2000 holds) | 1000/1000 (null 90/2000 holds) | 0 | 0 | +0 | 1.000000 | not-told-apart | power |

## The clock reference, and the cells that are not power

**(a) The plan's reading.** At the headline the clock finds fewer in `L50a`, where its share is power. It finds more in `L75a`, where its share is not power. It is not told apart in `L50b` (not power) and in `L75b` (power, p just above .05).

| Cue world | Reference | Found | Matched | More | Fewer | Difference | p | Word | Mark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | clock | 532/1000 (null 110/2000 holds) | 573/1000 (null 93/2000 holds) | 61 | 102 | -41 | 0.001647 | fewer | power |
| L50b | clock | 577/1000 (null 124/2000 too-generous) | 561/1000 (null 109/2000 holds) | 74 | 58 | +16 | 0.191499 | not-told-apart | null too generous: not power |
| L75a | clock | 649/1000 (null 129/2000 too-generous) | 621/1000 (null 86/2000 holds) | 93 | 65 | +28 | 0.031387 | more | null too generous: not power |
| L75b | clock | 648/1000 (null 101/2000 holds) | 671/1000 (null 85/2000 holds) | 52 | 75 | -23 | 0.050487 | not-told-apart | power |

10 of the 64 cells are not power. All ten are clock cells. None of the hunt-number or matched cells is among them.

| Cue world | Reference | Share | Size | Found | Mark |
| --- | --- | --- | --- | --- | --- |
| L50a | clock | 0.2 | 29 | 989/1000 (null 125/2000 too-generous) | null too generous: not power |
| L50a | clock | 0.5 | 29 | 1000/1000 (null 125/2000 too-generous) | null too generous: not power |
| L50b | clock | 0.2 | 7 | 577/1000 (null 124/2000 too-generous) | null too generous: not power |
| L50b | clock | 0.5 | 7 | 945/1000 (null 124/2000 too-generous) | null too generous: not power |
| L75a | clock | 0.2 | 7 | 649/1000 (null 129/2000 too-generous) | null too generous: not power |
| L75a | clock | 0.2 | 29 | 997/1000 (null 136/2000 too-generous) | null too generous: not power |
| L75a | clock | 0.5 | 7 | 960/1000 (null 129/2000 too-generous) | null too generous: not power |
| L75a | clock | 0.5 | 29 | 1000/1000 (null 136/2000 too-generous) | null too generous: not power |
| W1 | clock | 0.2 | 7 | 699/1000 (null 144/2000 too-generous) | null too generous: not power |
| W1 | clock | 0.5 | 7 | 987/1000 (null 144/2000 too-generous) | null too generous: not power |

## The two draws

**(a) The plan's reading.** One of the four level lines has the same word in both draws.

| Level | Reference | Draw a | Draw b | Reading |
| --- | --- | --- | --- | --- |
| 50 | hunt number | fewer | not-told-apart | the draws disagree |
| 75 | hunt number | fewer | fewer | fewer |
| 50 | clock | fewer | not-told-apart | the draws disagree |
| 75 | clock | more | not-told-apart | the draws disagree |

Draw `a` and draw `b` differ in which hunts are locked and in their seeds, both together. This run cannot say which of the two makes the words differ. "The draws disagree" is the plan's phrase for two different words. It is not a finding about the locks.

## Every cell with its interval

Each cell gives the studies found, the null count with its word, the 95% Wilson limits of the found share (z = 1.96), and the plan's mark.

| Cue world | Matched | Hunt number | Clock |
| --- | --- | --- | --- |
| W0 | 384/1000 (null 109/2000 holds), 35.44-41.45%, power | 361/1000 (null 113/2000 holds), 33.18-39.12%, power | the matched cell |
| L50a | 573/1000 (null 93/2000 holds), 54.21-60.33%, power | 508/1000 (null 87/2000 holds), 47.70-53.89%, power | 532/1000 (null 110/2000 holds), 50.10-56.27%, power |
| L50b | 561/1000 (null 109/2000 holds), 53.01-59.15%, power | 550/1000 (null 97/2000 holds), 51.90-58.06%, power | 577/1000 (null 124/2000 too-generous), 54.61-60.73%, null too generous: not power |
| L75a | 621/1000 (null 86/2000 holds), 59.05-65.06%, power | 591/1000 (null 100/2000 holds), 56.02-62.11%, power | 649/1000 (null 129/2000 too-generous), 61.89-67.80%, null too generous: not power |
| L75b | 671/1000 (null 85/2000 holds), 64.13-69.94%, power | 603/1000 (null 83/2000 holds), 57.23-63.29%, power | 648/1000 (null 101/2000 holds), 61.79-67.70%, power |
| W1 | 683/1000 (null 83/2000 holds), 65.35-71.11%, power | the matched cell | 699/1000 (null 144/2000 too-generous), 66.99-72.66%, null too generous: not power |

| Cue world | Matched | Hunt number | Clock |
| --- | --- | --- | --- |
| W0 | 839/1000 (null 109/2000 holds), 81.49-86.05%, power | 865/1000 (null 113/2000 holds), 84.24-88.48%, power | the matched cell |
| L50a | 953/1000 (null 93/2000 holds), 93.81-96.45%, power | 937/1000 (null 87/2000 holds), 92.02-95.05%, power | 931/1000 (null 110/2000 holds), 91.36-94.51%, power |
| L50b | 939/1000 (null 109/2000 holds), 92.24-95.22%, power | 939/1000 (null 97/2000 holds), 92.24-95.22%, power | 945/1000 (null 124/2000 too-generous), 92.91-95.75%, null too generous: not power |
| L75a | 965/1000 (null 86/2000 holds), 95.17-97.47%, power | 959/1000 (null 100/2000 holds), 94.49-96.96%, power | 960/1000 (null 129/2000 too-generous), 94.60-97.05%, null too generous: not power |
| L75b | 973/1000 (null 85/2000 holds), 96.10-98.14%, power | 969/1000 (null 83/2000 holds), 95.63-97.81%, power | 964/1000 (null 101/2000 holds), 95.06-97.39%, power |
| W1 | 994/1000 (null 83/2000 holds), 98.70-99.72%, power | the matched cell | 987/1000 (null 144/2000 too-generous), 97.79-99.24%, null too generous: not power |

| Cue world | Matched | Hunt number | Clock |
| --- | --- | --- | --- |
| W0 | 944/1000 (null 105/2000 holds), 92.80-95.66%, power | 958/1000 (null 93/2000 holds), 94.37-96.88%, power | the matched cell |
| L50a | 992/1000 (null 94/2000 holds), 98.43-99.59%, power | 990/1000 (null 85/2000 holds), 98.17-99.46%, power | 989/1000 (null 125/2000 too-generous), 98.04-99.38%, null too generous: not power |
| L50b | 994/1000 (null 103/2000 holds), 98.70-99.72%, power | 995/1000 (null 93/2000 holds), 98.83-99.79%, power | 994/1000 (null 104/2000 holds), 98.70-99.72%, power |
| L75a | 998/1000 (null 102/2000 holds), 99.27-99.95%, power | 997/1000 (null 110/2000 holds), 99.12-99.90%, power | 997/1000 (null 136/2000 too-generous), 99.12-99.90%, null too generous: not power |
| L75b | 999/1000 (null 96/2000 holds), 99.44-99.98%, power | 999/1000 (null 87/2000 holds), 99.44-99.98%, power | 998/1000 (null 101/2000 holds), 99.27-99.95%, power |
| W1 | 1000/1000 (null 90/2000 holds), 99.62-100.00%, power | the matched cell | 1000/1000 (null 117/2000 holds), 99.62-100.00%, power |

| Cue world | Matched | Hunt number | Clock |
| --- | --- | --- | --- |
| W0 | 1000/1000 (null 105/2000 holds), 99.62-100.00%, power | 1000/1000 (null 93/2000 holds), 99.62-100.00%, power | the matched cell |
| L50a | 1000/1000 (null 94/2000 holds), 99.62-100.00%, power | 1000/1000 (null 85/2000 holds), 99.62-100.00%, power | 1000/1000 (null 125/2000 too-generous), 99.62-100.00%, null too generous: not power |
| L50b | 1000/1000 (null 103/2000 holds), 99.62-100.00%, power | 1000/1000 (null 93/2000 holds), 99.62-100.00%, power | 1000/1000 (null 104/2000 holds), 99.62-100.00%, power |
| L75a | 1000/1000 (null 102/2000 holds), 99.62-100.00%, power | 1000/1000 (null 110/2000 holds), 99.62-100.00%, power | 1000/1000 (null 136/2000 too-generous), 99.62-100.00%, null too generous: not power |
| L75b | 1000/1000 (null 96/2000 holds), 99.62-100.00%, power | 1000/1000 (null 87/2000 holds), 99.62-100.00%, power | 1000/1000 (null 101/2000 holds), 99.62-100.00%, power |
| W1 | 1000/1000 (null 90/2000 holds), 99.62-100.00%, power | the matched cell | 1000/1000 (null 117/2000 holds), 99.62-100.00%, power |

## Read after the results

**(b) Not in the plan.** The next two tables were chosen after the counts were seen. They are counts of the printed lines.

Hunt number is called fewer in 4 of 20 pairs and more in 2. All four "fewer" are at 7 encounters, in the worlds between. All 20 pairs draw on the same 29 encounters, so they are not 20 independent tests.

| Reference | Size | fewer | more | not-told-apart | Pairs |
| --- | --- | --- | --- | --- | --- |
| hunt number | 7 | 4 | 1 | 5 | 10 |
| hunt number | 29 | 0 | 1 | 9 | 10 |
| clock | 7 | 2 | 1 | 7 | 10 |
| clock | 29 | 0 | 0 | 10 | 10 |

The plan names a rival for "fewer": the reference may only be stricter. For each hunt-number pair that is told apart, this table puts the gap of the found counts beside the gap of the null counts.

| Cue world | Share | Size | Found gap | Null, hunt number | Null, matched | Null gap | Sign of the two gaps |
| --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 0.2 | 29 | +14 of 1000 | 93 | 105 | -12 of 2000 | not the same |
| W0 | 0.5 | 7 | +26 of 1000 | 113 | 109 | +4 of 2000 | the same |
| L50a | 0.2 | 7 | -65 of 1000 | 87 | 93 | -6 of 2000 | the same |
| L50a | 0.5 | 7 | -16 of 1000 | 87 | 93 | -6 of 2000 | the same |
| L75a | 0.2 | 7 | -30 of 1000 | 100 | 86 | +14 of 2000 | not the same |
| L75b | 0.2 | 7 | -68 of 1000 | 83 | 85 | -2 of 2000 | the same |

In `L75a` hunt number finds fewer planted studies although its null count is higher. With W0 cues at 29 encounters it finds more although its null count is lower. In the other four the two gaps have the same sign. This does not rule the rival out. The null gaps are 2 to 14 of 2,000, and the plan puts the noise of one null count at about 10 of 2,000. Only a cut held to the same false-alarm rate can answer it.

## Explanations

**(c) Guesses. No count here isolates a cause.** The plan reasoned that hunt-number strangers spread most, so the band of chance scores is widest and a silence has to be larger to fall outside it. That fits the three "fewer" at the headline. It does not fit W0 cues, where the same wide band found more in two groups. The plan also reasoned that the centre of the band matters: a centre above the cue world's own mean helps to find a silence. That could be why W0 cues do better with hunt number, but the plan used the same reasoning and predicted a loss at share 0.5. The same reasoning failed for the clock in `L75a`. The arithmetic behind the predictions is not a guide to the next case.

## Predictions one by one

The plan's rule: "In 1 to 4, a word that is not the one written, or a difference more than 25 of 1,000 away from the one written. A matched count in the table fails when it is more than 50 away. In 5 to 7, any cell outside the stated range."

The plan has seven numbered predictions and a table of counts. They are split here into 27 rows, and some overlap: the clock in `L75a` makes two rows wrong. The row that cannot be told is the plan's list of counts under hunt number and under the clock, for which the plan gives no distance at which they fail. For W0 at share 0.5 the plan says "about 15" and no range. The count went the other way, so it is wrong under any reading.

| In the plan | Subject | The plan's words | Printed | Verdict |
| --- | --- | --- | --- | --- |
| table | L50a, matched count | table: 580 | 573/1000, -7 from it | right |
| table | L50b, matched count | table: 575 | 561/1000, -14 from it | right |
| table | L75a, matched count | table: 660 | 621/1000, -39 from it | right |
| table | L75b, matched count | table: 675 | 671/1000, -4 from it | right |
| 1 | L50a, hunt number against matched | table: difference -50, fewer | difference -65, fewer, -15 from it | right |
| 1 | L50b, hunt number against matched | table: difference +0, not-told-apart | difference -11, not-told-apart, -11 from it | right |
| 1 | L75a, hunt number against matched | table: difference -30, fewer | difference -30, fewer, +0 from it | right |
| 1 | L75b, hunt number against matched | table: difference -40, fewer | difference -68, fewer, -28 from it | wrong |
| 2 | L50a, clock against matched | table: difference -25, not-told-apart | difference -41, fewer, -16 from it | wrong |
| 2 | L50b, clock against matched | table: difference +25, more | difference +16, not-told-apart, -9 from it | wrong |
| 2 | L75a, clock against matched | table: difference -10, not-told-apart | difference +28, more, +38 from it | wrong |
| 2 | L75b, clock against matched | table: difference -15, not-told-apart | difference -23, not-told-apart, -8 from it | right |
| table | Hunt-number and clock counts themselves | Predicted counts of 1,000 | L50a 508 and 532, L50b 550 and 577, L75a 591 and 649, L75b 603 and 648; the plan gives these counts no distance at which they fail | cannot be told |
| 2 | Where the clock finds more | The clock reference does not find more, in spite of its higher nulls, except in `L50b`. | the word is more in: L75a | wrong |
| 2 | Clock cells that are not power | Under the rule above, `L50b` and `L75a` are `not power` under the clock. | marked: L50b, L75a | right |
| 3 | W0 cues, hunt number, size 7 | A small loss, about 20 of 1,000 (365 beside 384), `not-told-apart`. | 361 beside 384, difference -23, not-told-apart | right |
| 3 | W0 cues, hunt number, size 29 | At size 29, within 10 of the published 944. | 958/1000, +14 from it | wrong |
| 4 | W1 cues, clock, size 7 | About 20 more than the published 683, `more`, | 699 beside 683, difference +16, not-told-apart | wrong |
| 4 | W1 cues, clock, the mark | and not power (null 144 of 2,000). | null 144/2000, null too generous: not power | right |
| 5 | Size 29, share 0.2, Lq cells | At share 0.2 every `Lq` cell is at 980 or more under every reference, | the lowest is 989/1000 | right |
| 5 | Size 29, share 0.2, differences | and no difference from the matched count is larger than 10. | the largest is 3 | right |
| 5 | Size 29, share 0.5, every cell | At share 0.5 every cell is at 995 or more. | the lowest is 1000/1000 | right |
| 6 | Share 0.5, size 7, Lq cells | Every `Lq` cell is between 940 and 1,000 under every reference, | below 940: L50a ref=W1 937, L50a ref=W0 931, L50b ref=L50b 939, L50b ref=W1 939 | wrong |
| 6 | Share 0.5, size 7, differences | and no difference is larger than 15. | the largest is 22 | wrong |
| 6 | Share 0.5, size 7, W0 cues, hunt number | W0 against hunt number loses about 15 (825 beside 839). | 865 beside 839, difference +26, more | wrong |
| 7 | Matched counts between the ends | each matched `Lq` count lies between the published 384 (W0) and 683 (W1), | L50a 573, L50b 561, L75a 621, L75b 671 | right |
| 7 | 75 above 50 | and both draws of 75 are above both draws of 50. | L50a 573, L50b 561, L75a 621, L75b 671 | right |

| right | wrong | cannot be told | All |
| --- | --- | --- | --- |
| 16 | 10 | 1 | 27 |

## What this shows and does not show

For an analyst with a real pair and 7 encounters: in these made-up worlds, where half or three quarters of the hunts are shared, with a silence after one cue in five, placing the strangers by hunt number found 11 to 68 fewer of 1,000 studies at the nominal cut than a reference that cannot be built. The loss is told apart from zero in three of the four worlds. With a silence after half of the cues it was 0 to 16 of 1,000, told apart in one of the four. In return, T-5734 found this reference not too generous in any of its 14 null cells, while the clock reference was too generous in some.

It does not show:

- what the cost is at an equal false-alarm rate. No cut was matched;
- anything between 7 and 29 encounters. Nothing was run there;
- a difference, or the lack of one, at 29 encounters in the worlds between. The counts are at the ceiling;
- other responses. One kind was planted: 120 s without a buzz after a share of the cues;
- other ways to share hunts. Whole hunts were locked, with two draws for each level;
- on which side a study was found. The count is two-sided, and the program does not print the side;
- which placement is right for a real pair, or that any whale falls silent.

## Counted once more

Check A and check B are part of the run. [`recount.py`](recount.py) is a second count of `Rf` by the supervisor, written from the plan before the full run. It draws the listeners and strangers, plants the silence, scores the record and counts the nearer side itself. It takes the tags, the stranger lists and the cue lists from the bench, so an error there would be in both counts. It does not recount the fourteen other comparisons of check B.

| What | Result |
| --- | --- |
| Check A, published matched counts | 8 of 8 the same |
| Check B, groups where only Rf differs | 24 of 24 |
| Check B, records compared | 1,120,000, 0 differ |
| recount.txt, counts of Rf | 64 of 64 cells the same |

`table.py` makes every `CELL`, `PAIR`, `HEADLINE` and `LEVEL` line of `power.txt` again from its counts and stops if one does not follow. The `mean=` at the end of a `GROUP` line is the mean list score of the planted studies; it cannot be remade from counts, no table uses it, and `table.py` checks only its form.

## How to repeat it

No manual step. The programs need numpy and scipy, except `table.py` and `test_table.py`, which use the standard library only. `recount.py` prints and writes nothing. A matching run prints nothing after `diff`.

```sh
python3 -I experiments/tag-ref-power/test_power.py
python3 -I experiments/tag-ref-power/power.py --jobs 6
python3 -I -B experiments/tag-ref-power/recount.py experiments/tag-ref-power/power.txt | diff experiments/tag-ref-power/recount.txt -
python3 -I experiments/tag-ref-power/test_table.py
python3 -I experiments/tag-ref-power/table.py
python3 -I experiments/tag-ref-power/table.py --check
```

`power.py` writes `checks.txt` and `power.txt`. `table.py` writes `tables.md`. `--check` writes nothing and returns an error if `tables.md` is not the print.

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256.

Parents: [T-5605](../../tools/tag-onset-bench.md), the bench and its planted silence; [T-5632](../tag-bench-runs/README.md), the nearer-side count; [T-5690](../tag-world-between/README.md), the worlds between; [T-5734](../tag-ref-mismatch/README.md), the three references and their null counts. This work sits on the open pull request #5734, which sits on #5690. The published matched counts of W0 and W1 on planted studies are those of #5655 and #5645, which are not on this branch.

Claude Code (Opus 5.6) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. The supervisor, Claude Code (Fable 5.2), wrote the briefs and the recount (committed before the run), checked from the history that the plan was committed before the program, and ran the full command and the recount between the two sessions. The page was written from the outputs, and no study was run for it. Afterwards the supervisor reran both test files and the table check and held every number in the prose against the output files. No person recounted anything.

## Next steps

- Sizes between 7 and 29 encounters, where the counts leave the ceiling.
- A cut held to the same false-alarm rate for each reference, so that "fewer" can be read as less able or only stricter.
- The eight lock draws of #5737 on shared seeds, so that locks and seeds are not changed together.
- A reference placed by the measured overlap of the real pair.
