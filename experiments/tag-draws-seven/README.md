@lari4 · [#5827](https://github.com/DenisSergeevitch/whales2human/pull/5827) · T-5827 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](seven.py) · [Tests](test_seven.py) · [Output](seven.txt) · [Checks](checks.txt) · [Table program](table.py) · [Table tests](test_table.py) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt)

*Claude Code (Opus 5.6) wrote the plan with its predictions, the program, the tables and this page, in two sessions from two briefs. A supervising session of Claude Code (Fable 5.2) wrote the briefs, which fixed the cells, the references, the checks and the rule for the answer. It wrote [the recount](#counted-once-more) from the plan, committed it before the full command was run, and ran both between the two sessions. No person recounted anything.*

# At 7 encounters a stranger reference placed by the clock gives too many false alarms in 25 of 32 cells, and its count moves with which hunts are locked (made-up studies on Norwegian tag records, levels 50 and 75, nothing planted, eight lock draws on two seed sets, three placements of the reference)

**The question.** `Rf` compares the stranger a listener was given with other strangers of the same list. Somebody has to decide where to place those others. At 29 encounters [T-5805](../tag-ref-locks/README.md) found that the false-alarm count moves with the choice of locked hunts when they are placed by the clock or by hunt number. At 7 encounters only two such choices had been run, each on its own batch of studies, and what was read with these references on planted studies of 7 encounters (#5741, #5754, #5821) rests on those two. Here eight choices ("lock draws") each run on the same two batches ("seed sets").

**The result, by the plan's rule.** *Clock reference:* too generous in 25 of 32 cells, and above the matched reference in the same studies in 32 of 32. At level 50 it is too generous on both seed sets in 3 of 8 lock draws and on one in 5. At level 75 it is 6 on both and 2 on one. F is 4.801 and 4.097, over the line of 3.787, and the mean difference between the seed sets is more than two of the plan's standard errors from 0 at both levels. The answer is **both**, the locks and the seeds, at both levels. The seed half of that answer is weak: the plan's standard error leaves out that the eight lock draws of a seed set share their studies, and against a standard error over studies the clock's shift is 1.1 standard errors at level 50 and 1.7 at 75 ([read after the results](#the-reading-rules)). *Hunt-number reference:* 28 of 32 cells hold and 4 are too generous. F is 5.116 and 5.926, over the line. *Matched reference:* 29 hold, 2 are too generous, 1 is too strict. F is 1.436 and 0.724, not shown. Against the same draws at 29 encounters, the clock and the hunt-number counts run the same way at level 75 (2 of 6 rank correlations, where 0.3 would by chance). At level 50 that is not shown.

**Wrong predictions: 22 of 46.** The plan said that F crosses for no reference. It crosses in four of six readings, and only the two of the matched reference were right. It said that no hunt-number and no matched cell is too generous. Four and two are. Both answers ("not separated") were wrong, and so was the mean seed difference being within two standard errors; its sign was right at both levels. The number of too generous draws was wrong in 7 of 12 places: right are matched at 50 on A, and matched and hunt number on B at both levels. One headline word of six was wrong, the clock at 75. The clock reference is above the matched one in all 32 cells and not in fewer; "at least 28" was right. F on that excess crosses at 75 for both references and not, as predicted, at 50. `In` is over the line at 50 as predicted and not at 75. One rank sign of six was wrong, matched at 50, and "p ≤ .05 in none" was wrong.

**The limits.** The two seed sets differ a lot at level 75: set A runs higher by 16.125 studies under the matched reference, 17.750 by the clock and 19.875 by hunt number. All four too generous hunt-number cells and both too generous matched cells are on set A. Two seed sets cannot say whether set A at 75 is an unusual batch. On the six lock draws that had not been run at this size before (`c` to `h`) alone, F is over its line of 5.050 only for the hunt-number reference at 75 (6.360); the clock reference has 3.827 and 2.983 and hunt number at 50 has 4.803, so the clock's crossing rests on all eight draws together. F says that a count differs between lock draws, not which property of a draw does it. Every study draws from the same 29 encounters of one extract. The unit is the made-up study. This is a check of methods and claims nothing about whales.

## Key

- **The made-up study.** Seven encounters are drawn from 29, with replacement. Each listener gets a stranger, a tag of another encounter, whose buzz starts are the cues. The listener cannot have heard it. Nothing is planted, so every study that is found is a false alarm.
- **`Rf`** draws, for each of the seven places, other strangers of the same list, 200 times, and asks where the observed score lies among those 200 scores. With `k` of them at or beyond it on the nearer side, p = 2(k + 1)/201, and at most 1. The study is found at p ≤ .05, which is 4 or fewer of 200.
- **W0** places a stranger's buzz by the clock. **W1** puts a buzz of the stranger's hunt number `k` at the same fraction of the listener's hunt number `k`.
- **`Lq`**, here `L50` and `L75`: each hunt of a stranger is locked with chance q of 100. A buzz of a locked hunt is placed as in W1, any other as in W0.
- **A lock draw** is one choice of which hunts are locked, for all pairs. There are eight, `a` to `h`, and they serve both levels. They are the draws of T-5737 and T-5805.
- **A seed set** is the 2,000 study seeds of a cell. The seed picks the encounters and the strangers.
- **A cell** is one level, one lock draw and one seed set: 2,000 studies.
- **The references.** *Matched*: the reference strangers are placed by the cue world itself. *Clock*: by W0. *Hunt-number*: by W1. The cues are the same in all three.
- **The bench's words** for a count of 2,000: 80 or fewer is **too strict**, 81 to 119 **holds**, 120 or more is **too generous**.
- **`D`** is the count on set A minus the count on set B, for one lock draw.
- **`F`** is the spread of the eight sums A + B over the spread of the eight differences. **The line** is 3.787.
- **The excess `E`** is the count under a reference minus the matched count of the same studies.

On this page **(a)** marks the plan's reading, **(b)** what was read after the results and is not in the plan, and **(c)** explanations, which are guesses about counts on made-up studies.

## What was run

Eight lock draws by two seed sets by two levels is 32 cells of 2,000 studies, size 7. Each study was built once and read under three references, which gives 96 readings of `Rf`. The fourteen other comparisons of the bench were read on the same studies. 68 of the 544 counts had been published by T-5690 and T-5734, and 476 are new. Level 25, other sizes and the other-locks reference of T-5734 were not run.

| Level | Seed set | Seeds | Lock draws | Published |
| --- | --- | --- | --- | --- |
| 50 | A | 308,000 to 309,999 | a to h | a |
| 50 | B | 312,000 to 313,999 | a to h | b |
| 75 | A | 316,000 to 317,999 | a to h | a |
| 75 | B | 320,000 to 321,999 | a to h | b |

"Published" names the lock draw whose cell was public before. None of these seeds is a seed of the cells at 29 encounters.

Five checks could have stopped the run. None did.

- **Check P:** the 96 counts at 29 encounters were read from T-5805's output, and the six F worked out from them are the published ones.
- **Check W:** the cue lists of the four published worlds are those of T-5690, 9,184 of 9,184 lists and 232 of 232 means.
- **Check B:** on the four published cells all fifteen comparisons gave T-5690's counts, 60 of 60.
- **Check A:** on the same cells `Rf` under the clock and the hunt-number reference gave T-5734's counts, 8 of 8.
- **Check S:** in every study the fourteen other comparisons give the same p under all three references, 896 of 896 lists. Only `Rf` read the change.

The work sits on four open pull requests: [#5690](https://github.com/DenisSergeevitch/whales2human/pull/5690), [#5734](https://github.com/DenisSergeevitch/whales2human/pull/5734), [#5737](https://github.com/DenisSergeevitch/whales2human/pull/5737) and [#5805](https://github.com/DenisSergeevitch/whales2human/pull/5805).

## The reading rules

They were fixed [in the plan](plan.md#how-it-is-read) before the run. The table, `D`, F, its line and the headline are [T-5737's](../tag-lock-draws/plan.md#how-it-is-read). The standard error, the answer and the excess are [T-5805's](../tag-ref-locks/plan.md#how-it-is-read). The reading beside 29 encounters is this plan's.

- **The locks.** F at or over 3.787: "the locks move this count". Below it: "not shown", never "the locks do nothing". The words mean that the count differs between lock draws by more than the difference between the two seed sets changes from one draw to the next. The shift that all eight draws share between the seed sets is taken out first, so a large shared shift does not lower F. For the hunt-number reference at 75 the eight `D` have a root mean square of 22.4 studies, two lock draws of one seed set differ by 20.8, and F is still over its line. They do not name the property of a lock draw that does it.
- **What the line assumes.** In the plan's words it needs "normal noise, of one size in the eight draws, and noise of the eight counts of a set that is independent between draws (or equally correlated between every two) once the shared part is out. The third is not given." The eight draws of a seed set share their strangers.
- **The share of orders** puts the lock draws of set B in each of the 40,320 orders and counts how often F is at least the observed one. It needs neither normal noise nor one size of noise. It does need the noise to be exchangeable between the lock draws when the locks have no effect. The plan says it needs none of the three assumptions; [a note](plan.md) corrects that. The draws were drawn independently by one rule, which is a reason to expect exchangeable noise and not a measurement of it. The share stands beside every F and decides nothing.
- **The seeds.** The mean of the eight `D` against its standard error, the standard deviation over the root of 8. That takes the eight differences as independent once their shared shift is out. With no shared shift the mean is beyond two standard errors with chance 8.6%. **(b)** For a question about the seed sets that standard error is too small. The eight lock draws of a seed set run on the same 2,000 studies, so a batch that runs high by chance moves all eight `D` together, and the spread of the eight `D` does not see that. The standard error of the mean `D` over studies, with each study's eight found flags from `recount.py` averaged, is 7.5, 8.8 and 7.7 studies at level 50 (matched, clock, hunt number) and 8.7, 10.4 and 9.3 at 75. That is 1.6 to 2.8 times the plan's. Against it the mean `D` is 0.4, 1.1 and 0.4 standard errors from 0 at level 50 and 1.9, 1.7 and 2.1 at 75. Two fair batches would pass the plan's line in about 2.0 of the 6 readings, not 0.5. The supervisor computed this after a review; it is not in the plan and no program in this folder prints it.
- **The answer**, for the clock reference only. F crosses and the mean is within two standard errors: "the lock draw". F does not cross and the mean is beyond two: "the seeds". Both: "both". Neither: "not separated".
- **The headline.** At least five of eight draws too generous on both seed sets: "mostly too generous". At least five on neither: "mostly not too generous". Otherwise "split".
- **Beside 29.** The rank correlation of the eight draw means at the two sizes, with an exact two-sided p over all orders. p ≤ .05 above 0 reads "runs the same way". p ≤ .05 below 0 reads "runs the opposite way". Otherwise "not shown". No reading here ran the opposite way.

How many readings of each kind are over their line, and how many would be by chance:

| Reading | Over its line | By chance |
| --- | --- | --- |
| F on the counts of Rf | 4 of 6 | 0.3 |
| F on the excess | 2 of 4 | 0.2 |
| F on the fourteen others | 8 of 28 | 1.4 |
| F on the counts of Rf, draws c to h | 1 of 6 | 0.3 |
| Mean of D on the counts of Rf, beyond two standard errors | 4 of 6 | 0.5, if the eight D were independent |
| Mean of D on the excess, beyond two standard errors | 0 of 4 | 0.3, if the eight D were independent |
| Rank correlation with 29, p ≤ .05 | 2 of 6 | 0.3 |
| Split of the excess, clock, p ≤ .05 | 20 of 32 | at most 1.6 |
| Split of the excess, hunt-number, p ≤ .05 | 8 of 32 | at most 1.6 |

The readings of a family are not independent. The levels share their lock draws, and the references and comparisons share their studies. **(b)** The plan gives the chance counts of F and of the rank correlation. The rows of the mean of `D` and of the splits, with their chance counts, are not in the plan. For the mean of `D` on the counts, 0.5 holds only without a shift shared by the eight draws; with the standard error over studies it is about 2.0 of 6 ([the seeds](#the-reading-rules)). For the splits, 1.6 is an upper bound: the exact p is discrete, and the sum of its null chances over the 32 cells is 1.26 for the clock and 1.20 for hunt number.

## The matched reference

**(a)** No lock draw is too generous on both seed sets. Two are on set A at level 75, `b` with 121 and `f` with 126. One cell is too strict, `h` on set B at level 50, with 79. F is 1.436 at 50 (share of orders 0.334375) and 0.724 at 75 (0.718552). That the locks move this count is not shown.

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 93 | holds | 95 | holds | -2 |
| b | 85 | holds | 109 | holds | -24 |
| c | 102 | holds | 101 | holds | +1 |
| d | 116 | holds | 114 | holds | +2 |
| e | 102 | holds | 106 | holds | -4 |
| f | 89 | holds | 105 | holds | -16 |
| g | 104 | holds | 108 | holds | -4 |
| h | 100 | holds | 79 | too strict | +21 |

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 86 | holds | 93 | holds | -7 |
| b | 121 | too generous | 85 | holds | +36 |
| c | 113 | holds | 100 | holds | +13 |
| d | 98 | holds | 93 | holds | +5 |
| e | 112 | holds | 90 | holds | +22 |
| f | 126 | too generous | 90 | holds | +36 |
| g | 103 | holds | 95 | holds | +8 |
| h | 102 | holds | 86 | holds | +16 |

**(b)** The bench's words are made for one cell. If each of 32 cells were independent, with a true rate of 5%, 0.80 would be too generous and 0.64 too strict by chance. The cells share their studies, so the count found can lie further from that than independent cells would allow. 2 and 1 give no sign that the matched reference fails at 7 encounters.

| Word | Chance for one cell at a true 5% | Expected of 32 cells | Matched | Clock | Hunt-number |
| --- | --- | --- | --- | --- | --- |
| too generous | 2.51% | 0.80 | 2 | 25 | 4 |
| too strict | 2.01% | 0.64 | 1 | 0 | 0 |
| either | 4.52% | 1.45 | 3 | 25 | 4 |

## The clock reference

**(a)** At 50 the count is too generous on both seed sets for `c`, `d` and `e`, and on set B only for the five others. No draw holds on both.

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 110 | holds | 126 | too generous | -16 |
| b | 107 | holds | 124 | too generous | -17 |
| c | 140 | too generous | 139 | too generous | +1 |
| d | 130 | too generous | 128 | too generous | +2 |
| e | 138 | too generous | 145 | too generous | -7 |
| f | 114 | holds | 137 | too generous | -23 |
| g | 117 | holds | 123 | too generous | -6 |
| h | 117 | holds | 128 | too generous | -11 |

At 75 it is too generous on both for `a`, `c`, `d`, `f`, `g` and `h`, and on set A only for `b` and `e`. Again no draw holds on both.

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 129 | too generous | 124 | too generous | +5 |
| b | 122 | too generous | 101 | holds | +21 |
| c | 143 | too generous | 128 | too generous | +15 |
| d | 148 | too generous | 140 | too generous | +8 |
| e | 127 | too generous | 103 | holds | +24 |
| f | 175 | too generous | 127 | too generous | +48 |
| g | 123 | too generous | 130 | too generous | -7 |
| h | 173 | too generous | 145 | too generous | +28 |

The headline of all three references:

| Reference | Level | Both sets | A only | B only | Neither | Word |
| --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 0 | 0 | 0 | 8 | mostly not too generous |
| matched | 75 | 0 | 2 | 0 | 6 | mostly not too generous |
| clock | 50 | 3 | 0 | 5 | 0 | split |
| clock | 75 | 6 | 2 | 0 | 0 | mostly too generous |
| hunt-number | 50 | 0 | 1 | 0 | 7 | mostly not too generous |
| hunt-number | 75 | 0 | 3 | 0 | 5 | mostly not too generous |

| Reference | Level | Too generous | Holds | Too strict |
| --- | --- | --- | --- | --- |
| matched | 50 | 0 | 15 | 1 |
| matched | 75 | 2 | 14 | 0 |
| matched | both | 2 | 29 | 1 |
| clock | 50 | 11 | 5 | 0 |
| clock | 75 | 14 | 2 | 0 |
| clock | both | 25 | 7 | 0 |
| hunt-number | 50 | 1 | 15 | 0 |
| hunt-number | 75 | 3 | 13 | 0 |
| hunt-number | both | 4 | 28 | 0 |

| Reference | Word | Cells |
| --- | --- | --- |
| matched | too generous | L75b on A, 121; L75f on A, 126 |
| matched | too strict | L50h on B, 79 |
| hunt-number | too generous | L50c on A, 126; L75d on A, 126; L75f on A, 135; L75h on A, 143 |
| hunt-number | too strict | none |

Four of the six F are over the line, where 0.3 would be by chance. All four belong to the two references that are placed another way than the cues.

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 1.436 | not shown | 0.334375 | 4.377 | 9.371 | 1.490 | 2.018 | under |
| matched | 75 | 0.724 | not shown | 0.718552 | 0.000 | 10.552 | 0.933 | 1.032 | under |
| clock | 50 | 4.801 | over | 0.026389 | 8.592 | 6.233 | 2.931 | 3.827 | under |
| clock | 75 | 4.097 | over | 0.029911 | 14.677 | 11.794 | 2.694 | 2.983 | under |
| hunt-number | 50 | 5.116 | over | 0.040179 | 9.249 | 6.447 | 3.031 | 4.803 | under |
| hunt-number | 75 | 5.926 | over | 0.011012 | 12.378 | 7.887 | 3.274 | 6.360 | over |

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors | Two samples |
| --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | -3.250 | 13.253 | 4.686 | within two | 13.817 |
| matched | 75 | +16.125 | 14.923 | 5.276 | more than two from 0 | 13.755 |
| clock | 50 | -9.625 | 8.815 | 3.116 | more than two from 0 | 15.391 |
| clock | 75 | +17.750 | 16.680 | 5.897 | more than two from 0 | 15.792 |
| hunt-number | 50 | -3.375 | 9.117 | 3.223 | within two | 13.788 |
| hunt-number | 75 | +19.875 | 11.154 | 3.944 | more than two from 0 | 14.141 |

| Reference | Level | Set | Mean | SD of the eight | Min | Max | One sample |
| --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | A | 98.875 | 9.746 | 85 | 116 | 9.695 |
| matched | 50 | B | 102.125 | 10.908 | 79 | 114 | 9.844 |
| matched | 75 | A | 107.625 | 12.972 | 86 | 126 | 10.091 |
| matched | 75 | B | 91.500 | 4.870 | 85 | 100 | 9.344 |
| clock | 50 | A | 121.625 | 12.682 | 107 | 140 | 10.688 |
| clock | 50 | B | 131.250 | 8.031 | 123 | 145 | 11.074 |
| clock | 75 | A | 142.500 | 21.514 | 122 | 175 | 11.504 |
| clock | 75 | B | 124.750 | 15.691 | 101 | 145 | 10.815 |
| hunt-number | 50 | A | 98.375 | 13.416 | 87 | 126 | 9.671 |
| hunt-number | 50 | B | 101.750 | 8.615 | 93 | 118 | 9.827 |
| hunt-number | 75 | A | 115.500 | 17.664 | 97 | 143 | 10.432 |
| hunt-number | 75 | B | 95.625 | 10.901 | 81 | 110 | 9.542 |

"One sample" is the spread that independent counts of one rate would have. "Two samples" is the same for the difference of two.

**What T-5734 left open.** At 7 encounters it found the clock reference too generous with `b` and not with `a` at level 50, and the other way round at 75. Locks and seeds changed together. By the plan's rule:

| Level | F | Mean of D | Answer | a on A and b on B | Gap | Part with the lock draw | Part with the seed set |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | crosses | more than two from 0 | both | 110 and 124 | -14 | +2.5 | -16.5 |
| 75 | crosses | more than two from 0 | both | 129 and 101 | +28 | +15.0 | +13.0 |

- **At 50, both.** Over eight draws the locks move the count. But draws `a` and `b` themselves are nearly alike on either seed set (110 and 107 on A, 126 and 124 on B). Of the published gap of −14, +2.5 goes with the lock draw and −16.5 with the seed set.
- **At 75, both.** Of the published gap of +28, +15.0 goes with the lock draw and +13.0 with the seed set.

Each part of a gap carries the noise of the four counts it is made from.

**What "both" rests on.** The lock half rests on F. The seed half rests on one shared shift of eight differences: −9.625 with a standard error of 3.116 at 50, and +17.750 with 5.897 at 75. That is one sign at each level and not eight, and the standard error takes the eight as independent. It says that these two batches of studies differ. It does not say that either is unusual.

**The shift at 75 is not special to the clock.** The matched reference has +16.125 and the hunt-number reference +19.875, each beyond two standard errors. With the matched count taken out the clock has +1.625 left, within two standard errors. **(b)** Against the standard error over studies ([the reading rules](#the-reading-rules)) the three shifts are 1.9, 1.7 and 2.1 standard errors from 0. For two fair batches the two-sided chance of a shift that large is about 6%, 9% and 3%. The three references share their studies, so this is one sign and not three. So set A at 75 can be an ordinary batch that runs high, or an unusual one. Two seed sets cannot tell.

## The hunt-number reference

**(a)** No lock draw is too generous on both seed sets. On set A only, one is at level 50 (`c`, 126) and three are at level 75 (`d` 126, `f` 135, `h` 143). On set B the same draws hold, with 112, 109, 101 and 110. No cell is too strict. The headline word is "mostly not too generous" at both levels. F is over the line at both, 5.116 (share of orders 0.040179) and 5.926 (0.011012), so the locks move this count.

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 87 | holds | 97 | holds | -10 |
| b | 95 | holds | 97 | holds | -2 |
| c | 126 | too generous | 112 | holds | +14 |
| d | 106 | holds | 101 | holds | +5 |
| e | 105 | holds | 118 | holds | -13 |
| f | 91 | holds | 98 | holds | -7 |
| g | 87 | holds | 98 | holds | -11 |
| h | 90 | holds | 93 | holds | -3 |

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 100 | holds | 90 | holds | +10 |
| b | 113 | holds | 83 | holds | +30 |
| c | 113 | holds | 98 | holds | +15 |
| d | 126 | too generous | 109 | holds | +17 |
| e | 97 | holds | 81 | holds | +16 |
| f | 135 | too generous | 101 | holds | +34 |
| g | 97 | holds | 93 | holds | +4 |
| h | 143 | too generous | 110 | holds | +33 |

**(b)** Four too generous cells of 32 are more than the 0.80 that independent cells at a true 5% would give. But three of the four are on the seed set that runs high under every reference, and the cells share their studies. So four cells are not four findings. What speaks for the locks is F, and not the number of cells.

**(b)** T-5734 found that all seven of its hunt-number cells at 7 encounters hold. Four of them are cells here, and came again. Over eight draws and two seed sets the same reference runs from 81 to 143.

| Reference | Level | T-5734, a on A | T-5734, b on B | The sixteen counts here | Too generous here |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | 110, holds | 124, too generous | 107 to 145 | 11 of 16 |
| clock | 75 | 129, too generous | 101, holds | 101 to 175 | 14 of 16 |
| hunt-number | 50 | 87, holds | 97, holds | 87 to 126 | 1 of 16 |
| hunt-number | 75 | 100, holds | 83, holds | 81 to 143 | 3 of 16 |

## The excess over the matched reference

**(a)** The clock reference finds more false alarms than the matched one in all 32 cells. The exact p of the split is .05 or less in 9 of 16 cells at 50 and in 11 of 16 at 75, always in that direction. Under the hunt-number reference the excess has no one direction: above 0 in 15 cells, at 0 in 1, below 0 in 16.

| Reference | Level | Above 0 | At 0 | Below 0 | p ≤ .05, more found | p ≤ .05, fewer found |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 16 | 0 | 0 | 9 | 0 |
| clock | 75 | 16 | 0 | 0 | 11 | 0 |
| hunt-number | 50 | 8 | 0 | 8 | 2 | 1 |
| hunt-number | 75 | 7 | 1 | 8 | 4 | 1 |

32 of 32 is not 32 independent signs. The cells of a seed set share their strangers, the eight draws serve both levels, and the two references share their studies. It is a statement about these eight lock draws on these two seed sets.

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | +17 | 49 against 32 | 0.0748 | +31 | 59 against 28 | 0.0012 |
| L50b | +22 | 44 against 22 | 0.0092 | +15 | 49 against 34 | 0.1239 |
| L50c | +38 | 66 against 28 | 0.0001 | +38 | 65 against 27 | under 0.0001 |
| L50d | +14 | 50 against 36 | 0.1606 | +14 | 44 against 30 | 0.1302 |
| L50e | +36 | 62 against 26 | 0.0002 | +39 | 64 against 25 | under 0.0001 |
| L50f | +25 | 50 against 25 | 0.0052 | +32 | 52 against 20 | 0.0002 |
| L50g | +13 | 53 against 40 | 0.2132 | +15 | 52 against 37 | 0.1374 |
| L50h | +17 | 43 against 26 | 0.0533 | +49 | 66 against 17 | under 0.0001 |
| L75a | +43 | 61 against 18 | under 0.0001 | +31 | 58 against 27 | 0.0010 |
| L75b | +1 | 45 against 44 | 1.0000 | +16 | 53 against 37 | 0.1133 |
| L75c | +30 | 67 against 37 | 0.0042 | +28 | 63 against 35 | 0.0061 |
| L75d | +50 | 72 against 22 | under 0.0001 | +47 | 71 against 24 | under 0.0001 |
| L75e | +15 | 55 against 40 | 0.1505 | +13 | 47 against 34 | 0.1821 |
| L75f | +49 | 78 against 29 | under 0.0001 | +37 | 64 against 27 | 0.0001 |
| L75g | +20 | 59 against 39 | 0.0544 | +35 | 65 against 30 | 0.0004 |
| L75h | +71 | 94 against 23 | under 0.0001 | +59 | 83 against 24 | under 0.0001 |

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | -6 | 25 against 31 | 0.5044 | +2 | 39 against 37 | 0.9088 |
| L50b | +10 | 36 against 26 | 0.2529 | -12 | 25 against 37 | 0.1619 |
| L50c | +24 | 42 against 18 | 0.0027 | +11 | 37 against 26 | 0.2074 |
| L50d | -10 | 22 against 32 | 0.2203 | -13 | 26 against 39 | 0.1360 |
| L50e | +3 | 36 against 33 | 0.8099 | +12 | 39 against 27 | 0.1753 |
| L50f | +2 | 30 against 28 | 0.8957 | -7 | 20 against 27 | 0.3817 |
| L50g | -17 | 22 against 39 | 0.0396 | -10 | 27 against 37 | 0.2604 |
| L50h | -10 | 19 against 29 | 0.1934 | +14 | 29 against 15 | 0.0488 |
| L75a | +14 | 33 against 19 | 0.0704 | -3 | 20 against 23 | 0.7608 |
| L75b | -8 | 27 against 35 | 0.3742 | -2 | 26 against 28 | 0.8919 |
| L75c | +0 | 22 against 22 | 1.0000 | -2 | 16 against 18 | 0.8642 |
| L75d | +28 | 42 against 14 | 0.0002 | +16 | 30 against 14 | 0.0226 |
| L75e | -15 | 17 against 32 | 0.0444 | -9 | 24 against 33 | 0.2892 |
| L75f | +9 | 30 against 21 | 0.2624 | +11 | 33 against 22 | 0.1770 |
| L75g | -6 | 22 against 28 | 0.4799 | -2 | 24 against 26 | 0.8877 |
| L75h | +41 | 52 against 11 | under 0.0001 | +24 | 38 against 14 | 0.0012 |

F on the excess is over the line at 75 for both references, and at 50 for neither: two of four, where 0.2 would be by chance. It is a second view of the same studies and no independent evidence. Here `D` is the excess on A minus the excess on B.

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 2.703 | not shown | 0.122222 | 7.822 | 8.476 | 2.149 | 3.176 | under |
| clock | 75 | 10.839 | over | 0.001761 | 17.563 | 7.919 | 4.475 | 13.390 | over |
| hunt-number | 50 | 1.826 | not shown | 0.243056 | 6.682 | 10.395 | 1.720 | 2.964 | under |
| hunt-number | 75 | 8.893 | over | 0.002976 | 14.102 | 7.099 | 4.042 | 13.171 | over |

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | -6.375 | 11.987 | 4.238 | within two |
| clock | 75 | +1.625 | 11.199 | 3.959 | within two |
| hunt-number | 50 | -0.125 | 14.701 | 5.198 | within two |
| hunt-number | 75 | +3.750 | 10.039 | 3.549 | within two |

At 50 the two views differ for both references. The locks move the count. That they move the excess is not shown.

## 7 encounters beside 29

**(a)** At both sizes F is over the line in the four readings of the clock and the hunt-number reference, and not shown in the two of the matched reference.

| Reference | Level | F at 7 | Against 3.787 | F at 29 | Against 3.787 | Rank correlation | Exact p | Word |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 1.436 | not shown | 1.112 | not shown | -0.3234 | 0.434425 | not shown |
| matched | 75 | 0.724 | not shown | 0.232 | not shown | +0.0737 | 0.868452 | not shown |
| clock | 50 | 4.801 | over | 4.783 | over | +0.4762 | 0.243056 | not shown |
| clock | 75 | 4.097 | over | 9.384 | over | +0.9222 | 0.002480 | runs the same way |
| hunt-number | 50 | 5.116 | over | 7.329 | over | +0.2143 | 0.619097 | not shown |
| hunt-number | 75 | 5.926 | over | 8.561 | over | +0.8024 | 0.021528 | runs the same way |

| Reference | Level | Encounters | a | b | c | d | e | f | g | h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matched | 50 | 7 | 94.0 | 97.0 | 101.5 | 115.0 | 104.0 | 97.0 | 106.0 | 89.5 |
| matched | 50 | 29 | 98.0 | 99.5 | 111.5 | 96.0 | 97.5 | 86.5 | 98.5 | 103.0 |
| matched | 75 | 7 | 89.5 | 103.0 | 106.5 | 95.5 | 101.0 | 108.0 | 99.0 | 94.0 |
| matched | 75 | 29 | 103.5 | 100.0 | 100.0 | 97.0 | 100.0 | 102.0 | 102.0 | 99.5 |
| clock | 50 | 7 | 118.0 | 115.5 | 139.5 | 129.0 | 141.5 | 125.5 | 120.0 | 122.5 |
| clock | 50 | 29 | 128.5 | 110.5 | 134.0 | 102.5 | 145.5 | 120.5 | 118.0 | 124.5 |
| clock | 75 | 7 | 126.5 | 111.5 | 135.5 | 144.0 | 115.0 | 151.0 | 126.5 | 159.0 |
| clock | 75 | 29 | 131.5 | 110.5 | 122.0 | 142.0 | 112.5 | 143.0 | 129.0 | 152.5 |
| hunt-number | 50 | 7 | 92.0 | 96.0 | 119.0 | 103.5 | 111.5 | 94.5 | 92.5 | 91.5 |
| hunt-number | 50 | 29 | 84.5 | 90.0 | 106.5 | 80.0 | 117.5 | 82.5 | 74.0 | 110.5 |
| hunt-number | 75 | 7 | 95.0 | 98.0 | 105.5 | 117.5 | 89.0 | 118.0 | 95.0 | 126.5 |
| hunt-number | 75 | 29 | 106.5 | 87.0 | 92.0 | 111.0 | 79.5 | 113.0 | 101.5 | 121.0 |

At level 75 the lock draws that run high at 29 encounters run high at 7, by the clock (rho = +0.9222, p = 0.002480) and by hunt number (+0.8024, p = 0.021528). That is two of six readings, where 0.3 would be by chance. The studies of the two sizes have different seeds. So a draw that runs high at both points to the draw itself and not to a batch of studies. The two readings share their studies and their lock draws and are not two independent signs. The two sizes share the 29 listeners and the strangers.

At level 50 the word is "not shown" for all three references, and nothing is claimed there. With eight draws the reading is blunt: the plan worked out that a true correlation of 0.7 is seen in 40% of tries.

**(b)** The plan's sketch expected the lock spread of the clock reference to be smaller at 7 than at 29. It is 8.592 against 11.967 at level 50 and 14.677 against 14.164 at 75 (29 encounters: [T-5805's page](../tag-ref-locks/README.md#the-clock-reference), the column "Lock spread"). Two such spreads from eight draws each are too rough to rank.

## The fourteen other comparisons

They do not read the reference, so they have one count per cell. [T-5737](../tag-lock-draws/README.md) ran them at 29 encounters only.

**(a)** None of the fourteen holds in all 32 cells. Nine are too generous in all 32, and `Zs` is too strict in all 32.

| Comparison | Too generous | Holds | Too strict | Too generous on both sets at 50 | The same at 75 | T-5632, W0 | T-5632, W1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Zb | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 288, too generous | 274, too generous |
| Zf | 0 | 18 | 14 | 0 of 8 | 0 of 8 | 79, too strict | 83, holds |
| Zs | 0 | 0 | 32 | 0 of 8 | 0 of 8 | 48, too strict | 36, too strict |
| Zt | 0 | 5 | 27 | 0 of 8 | 0 of 8 | 81, holds | 75, too strict |
| Ta | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 123, too generous | 182, too generous |
| Tn | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 123, too generous | 184, too generous |
| S2 | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 125, too generous | 188, too generous |
| S20 | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 119, holds | 194, too generous |
| Ck | 27 | 5 | 0 | 8 of 8 | 4 of 8 | 148, too generous | 103, holds |
| In | 27 | 5 | 0 | 5 of 8 | 7 of 8 | 120, too generous | 170, too generous |
| Me | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 268, too generous | 284, too generous |
| Mp | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 167, too generous | 247, too generous |
| Oh | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 189, too generous | 152, too generous |
| Mr | 32 | 0 | 0 | 8 of 8 | 8 of 8 | 256, too generous | 293, too generous |

The last two columns are the published nearer-side counts at 7 encounters with all cues by the clock (W0) or by hunt number (W1), from [T-5632's output](../tag-bench-runs/output.txt), cells `world=W0 size=7 gap=none` and `world=W1 size=7 gap=none`, score `buzz`. Of the nine comparisons that are too generous in all 32 cells here, eight were too generous in both, and `S20` in W1 only. So most of this was known for the two ends. It is now seen between them, under eight lock draws.

| Comparison | F at 50 | Against 3.787 | Share of orders | F at 75 | Against 3.787 | Share of orders |
| --- | --- | --- | --- | --- | --- | --- |
| Zb | 0.634 | not shown | 0.701935 | 1.436 | not shown | 0.259846 |
| Zf | 1.601 | not shown | 0.262351 | 0.350 | not shown | 0.888591 |
| Zs | 1.482 | not shown | 0.327927 | 0.325 | not shown | 0.917411 |
| Zt | 1.089 | not shown | 0.409524 | 0.686 | not shown | 0.676587 |
| Ta | 16.727 | over | 0.002431 | 1.580 | not shown | 0.338988 |
| Tn | 4.347 | over | 0.043304 | 1.471 | not shown | 0.321726 |
| S2 | 5.331 | over | 0.017510 | 1.892 | not shown | 0.201364 |
| S20 | 4.750 | over | 0.050446 | 0.984 | not shown | 0.515377 |
| Ck | 2.144 | not shown | 0.183681 | 0.743 | not shown | 0.642510 |
| In | 5.915 | over | 0.019717 | 2.871 | not shown | 0.103125 |
| Me | 3.473 | not shown | 0.086706 | 2.095 | not shown | 0.181647 |
| Mp | 3.193 | not shown | 0.078323 | 1.033 | not shown | 0.478075 |
| Oh | 14.952 | over | 0.000298 | 1.852 | not shown | 0.220437 |
| Mr | 9.212 | over | 0.009226 | 5.108 | over | 0.016791 |

| Level | Crossed | By chance | Mean over the orders | Share of orders with as many | Which |
| --- | --- | --- | --- | --- | --- |
| 50 | 7 of 14 | 0.7 | 0.8104 | 0.002505 | Ta at 50, Tn at 50, S2 at 50, S20 at 50, In at 50, Oh at 50, Mr at 50 |
| 75 | 1 of 14 | 0.7 | 0.6273 | 0.414732 | Mr at 75 |
| 50 and 75 | 8 of 28 | 1.4 | 1.4377 | 0.003720 | Ta at 50, Tn at 50, S2 at 50, S20 at 50, In at 50, Oh at 50, Mr at 50, Mr at 75 |

At 50 the locks move 7 of 14 counts, where 0.7 would cross by chance. As many cross in a share of 0.002505 of the orders. At 75 they move 1 of 14, which is not more than chance gives (share 0.414732). The crossings at 50 include all four turns, `Ta`, `Tn`, `S2` and `S20`. They nearly repeat one another, and T-5737 counts them over the line together as one sign. That leaves the turns, `In`, `Oh` and `Mr`.

**(b)** `S20` at 50 is over the line, and its own share of orders is 0.050446. At 29 encounters 10 of these fourteen crossed at each level ([`locks.txt`](../tag-lock-draws/locks.txt), lines `CROSS`), the four turns at both. Why the turns cross at 50 and not at 75 at this size is not explained by this run.

## What the F line can and cannot see

- The plan quotes T-5737's numbers. If the lock spread equals the seed spread left, F crosses in 38% of tries. At half of it, 12%. At one and a half times, 68%. At twice, 86%. So "not shown" for the matched reference at 50 still allows a lock spread of up to 1.490 times the seed spread left, and at 75 up to 0.933 times.
- Over the line, F says that the lock draws that run high on one batch of studies run high on the other. The two batches share no study.
- It does not say what it is about a lock draw that does it.
- F on draws `c` to `h` alone, which had not been run at 7 encounters before, is over its own line of 5.050 in one of the six readings of `Rf`, hunt number at 75 (6.360). The clock reference has 3.827 and 2.983, under it. By the plan this decides nothing. So on the six new draws alone, where the line is higher, the clock result is not seen again.
- **(b)** The line assumes one size of noise. Under the matched reference at 75 the eight counts spread by 12.972 on set A and by 4.870 on set B. The plan has no rule for comparing the two, and this run does not explain it.

**(c) Explanations, not tested.**

- Under the clock reference a seed gives the same 200 chance scores whatever the locks, and only the observed score moves. A lock draw that shifts the average score of the cue lists, or widens their spread, would move the count, and the reference would not follow. The matched reference would follow. Neither the average nor the spread was measured for draws `c` to `h`.
- Set A at 75 may hold strangers that score far from the average more often. That would lift the counts under every reference, as seen.

## Predictions one by one

F comes first, then the hunt-number and the matched cells. The plan's words are quoted.

| Prediction | The plan's words | Found | Verdict |
| --- | --- | --- | --- |
| Matched, 50, F | does not cross | F = 1.436 | right |
| Matched, 75, F | does not cross | F = 0.724 | right |
| Clock, 50, F | does not cross | F = 4.801 | wrong |
| Clock, 75, F | does not cross | F = 4.097 | wrong |
| Hunt number, 50, F | does not cross | F = 5.116 | wrong |
| Hunt number, 75, F | does not cross | F = 5.926 | wrong |
| Hunt number cells | Too generous in 0 of 32. | 4 of 32: L50c on A, 126; L75d on A, 126; L75f on A, 135; L75h on A, 143 | wrong |
| Matched cells | Too generous in 0 of 32. | 2 of 32: L75b on A, 121; L75f on A, 126 | wrong |
| Matched, 50, draws too generous on A | 0 of 8 | 0 of 8: none | right |
| Matched, 75, draws too generous on A | 0 of 8 | 2 of 8: b, f | wrong |
| Clock, 50, draws too generous on A | 2 of 8 | 3 of 8: c, d, e | wrong |
| Clock, 75, draws too generous on A | 5 of 8 | 8 of 8: a, b, c, d, e, f, g, h | wrong |
| Hunt number, 50, draws too generous on A | 0 of 8 | 1 of 8: c | wrong |
| Hunt number, 75, draws too generous on A | 0 of 8 | 3 of 8: d, f, h | wrong |
| Matched, 50, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Matched, 75, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Clock, 50, draws too generous on B | 4 of 8 | 8 of 8: a, b, c, d, e, f, g, h | wrong |
| Clock, 75, draws too generous on B | 3 of 8 | 6 of 8: a, c, d, f, g, h | wrong |
| Hunt number, 50, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Hunt number, 75, draws too generous on B | 0 of 8 | 0 of 8: none | right |
| Matched, 50, headline word | mostly not too generous | mostly not too generous | right |
| Matched, 75, headline word | mostly not too generous | mostly not too generous | right |
| Clock, 50, headline word | split | split | right |
| Clock, 75, headline word | split | mostly too generous | wrong |
| Hunt number, 50, headline word | mostly not too generous | mostly not too generous | right |
| Hunt number, 75, headline word | mostly not too generous | mostly not too generous | right |
| Matched, 50, sign of the rank correlation with 29 | above 0 | rho = -0.3234 | wrong |
| Matched, 75, sign of the rank correlation with 29 | above 0 | rho = +0.0737 | right |
| Clock, 50, sign of the rank correlation with 29 | above 0 | rho = +0.4762 | right |
| Clock, 75, sign of the rank correlation with 29 | above 0 | rho = +0.9222 | right |
| Hunt number, 50, sign of the rank correlation with 29 | above 0 | rho = +0.2143 | right |
| Hunt number, 75, sign of the rank correlation with 29 | above 0 | rho = +0.8024 | right |
| Rank correlations, p | p ≤ .05 in none | 2 of 6: clock at 75, p = 0.002480; hunt-number at 75, p = 0.021528 | wrong |
| Clock, 50, answer | At 50 **not separated** | both | wrong |
| Clock, 75, answer | at 75 **not separated** | both | wrong |
| Clock, 50, sign of the mean of D | below 0 at 50 | -9.625 | right |
| Clock, 75, sign of the mean of D | above 0 at 75 | +17.750 | right |
| Clock, mean of D against two standard errors | within two standard errors at both | -9.625 at 50, two standard errors are 6.233; +17.750 at 75, two standard errors are 11.794 | wrong |
| Excess, clock, not in every cell | **Not** above 0 in all 32 cells | above 0 in 32 of 32 | wrong |
| Excess, clock, most cells | but in at least 28 | above 0 in 32 of 32 | right |
| Excess, F | Crosses in none of the four readings | 2 of 4: clock at 75, F = 10.839; hunt-number at 75, F = 8.893 | wrong |
| The fourteen others, crossings | 5 of the 28 readings cross, and a number from 2 to 9 counts as right. | 8 of 28 | right |
| The fourteen others, In | `In` is over the line at both levels | F = 5.915 at 50 and F = 2.871 at 75 | wrong |
| The fourteen others, holding | None of the fourteen holds in all 32 cells. | none does | right |
| The fourteen others, too generous | `Zb`, `Me`, `Mp` and `Mr` are too generous in all 32 | Zb 32, Me 32, Mp 32, Mr 32 | right |
| The fourteen others, too strict | `Zs` is too strict in all 32 | Zs 32 | right |

| Predictions | Right | Wrong | Cannot be told |
| --- | --- | --- | --- |
| 46 | 24 | 22 | 0 |

The plan also gave a size without a tolerance, so it is not judged: "a lock spread of about 5 to 8 studies for the clock reference, against a seed spread left of about 9". Found: 8.592 against 6.233 at 50, and 14.677 against 11.794 at 75.

## What this shows and does not show

**For an analyst with a real pair and few encounters.** In these made-up worlds, at 7 encounters and levels 50 and 75, with nothing planted:

- The clock placement is too generous in most lock draws: on both seed sets in 3 of 8 at 50 and 6 of 8 at 75, and on at least one in all 8 at each level.
- The hunt-number placement mostly holds, in 28 of 32 cells. It does not hold on every draw and seed set.
- The matched placement gives no sign of failing, but it needs to know which hunts are shared. For a real pair nobody knows that.

**For the planted studies.** #5741 and #5754 read these references on planted studies at 7 encounters, with lock draws `a` and `b` only. #5821 kept the side of p there and found the false alarms of a mismatched reference leaning to one side with `L50a` and `L75a`, and not with `L50b` and `L75b`. The false-alarm counts behind those readings are two draws of a quantity that moves with the draw. How much the planted counts move was not run here.

**It does not show** why a lock draw moves the count. It says nothing about how often a reference finds a real response. It says nothing about other levels, other sizes or another extract. Real companions may share parts of every hunt instead of whole hunts. A reference that holds here is not shown to be safe on a real pair.

It is exploratory: the question came from counts already seen. It cannot move the progress bar. No row of the discovery table changes.

## Counted once more

- **The checks:** P, W, B, A and S passed, as above.
- **The recount.** The supervisor wrote [`recount.py`](recount.py) from the plan and committed it before the full command was run. It builds the lock worlds with its own placement and lock rule, draws the 7 encounters and their strangers itself, and makes the reference sets, the nearer-side count and the paired split again. It is independent of `seven.py`, and not of the bench. It takes from the bench the loaded tags with their hunts, the grouping into encounters with the listener of each, the stranger pools, the per-second buzz score of each listener, and the finished W0 and W1 cue lists. A fault in any of those, the splitting into hunts and the pool rule included, would be in the run and in the recount alike. [`recount.txt`](recount.txt) ends "recount: 96 of 96 readings the same". `Rf` is the one comparison recounted. The fourteen others were held against published counts in four of 32 cells, by check B.
- **The reading.** `table.py` works out the lines of `seven.txt` again from the counts and the splits, the shares of the 40,320 orders and the exact p included. It stops at the first line that does not follow. None did. It takes as given the counts and the splits, and for the reading beside 29 encounters the eight draw means at 29 and F at 29 as check P printed it in `checks.txt`. `test_table.py` holds those two to T-5805's `reflocks.txt`.

## How to repeat it

No manual step. `seven.py` and `test_seven.py` need `numpy` and `scipy`. `recount.py` needs `numpy` only. `table.py` and `test_table.py` need neither. The full command was run once, on 9 processes, in about 19 minutes. `checks.txt` and `seven.txt` hold no time and no job count. Only the first 10 studies of each cell were compared between two job counts.

```sh
python3 -I -B experiments/tag-draws-seven/test_seven.py
python3 -I -B experiments/tag-draws-seven/seven.py --jobs 9
python3 -I -B experiments/tag-draws-seven/recount.py experiments/tag-draws-seven/seven.txt | diff experiments/tag-draws-seven/recount.txt -
python3 -I -B experiments/tag-draws-seven/test_table.py
python3 -I -B experiments/tag-draws-seven/table.py --check
```

The `diff` line prints nothing when the recount agrees. `table.py` without `--check` writes `tables.md`.

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256 before using it.

The parents are [T-5605](../../tools/tag-onset-bench.md), the bench; [T-5632](../tag-bench-runs/README.md), the nearer-side count; [T-5690](../tag-world-between/README.md), the worlds; [T-5734](../tag-ref-mismatch/README.md), the two references and the question at 7 encounters; [T-5737](../tag-lock-draws/README.md), the eight lock draws and the table reading; and [T-5805](../tag-ref-locks/README.md), the same table at 29 encounters.

## Next steps

- Planted studies on the eight lock draws at 7 encounters. #5741, #5754 and #5821 read two of them.
- More seed sets. Two cannot say whether set A at level 75 is unusual.
- Which property of a lock draw moves the count: the average score of its cue lists, their spread, or something else.
- A reference placed by the measured overlap of the real pair.
