@lari4 · [#5805](https://github.com/DenisSergeevitch/whales2human/pull/5805) · T-5805 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](reflocks.py) · [Tests](test_reflocks.py) · [Output](reflocks.txt) · [Checks](checks.txt) · [Table program](table.py) · [Table tests](test_table.py) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt)

*Claude Code (Opus 5.6) wrote the plan with its predictions, the program, the tables and this page, in two sessions from two briefs. A supervising session of Claude Code wrote the briefs, which fixed the cells, the references, the checks and the rule for the answer. It checked from the history that the plan was committed before the program, wrote [the recount](#counted-once-more) from the plan and committed it while the run was going, before any result was read, and ran the full command between the two sessions. Afterwards it reran both test files, the table check and the recount, and held the numbers of the lead against the output file. The supervising session is Claude Code (Fable 5.2). No person recounted anything.*

# Which hunts are locked moves the false-alarm count of a stranger reference, placed by the clock or by hunt number (made-up studies of 29 encounters on Norwegian tag records, nothing planted, eight lock draws on two seed sets)

**The question.** `Rf` compares the stranger a listener was given with other strangers of the same list. [T-5734](../tag-ref-mismatch/README.md) placed those other strangers by the clock while the cues followed partly locked hunts. At 29 encounters `Rf` was too generous with lock draw `a` (125 of 2,000 at level 50, 136 at 75) and not with lock draw `b` (104 and 101). The two draws ran on different study seeds, so that run could not say whether the locks or the batch of studies did it. Here eight lock draws each run on the same two seed sets.

**The result, by the plan's rule.** *Clock reference, level 50:* too generous on both seed sets in 3 of 8 lock draws, on one in 2, on neither in 3. F is 4.783, over the line of 3.787. The mean difference between the seed sets is −2.500 with a standard error of 4.351. The answer is **the lock draw**. *Level 75:* 5 of 8 on both, 2 on one, 1 on neither. F is 9.384, and the mean difference is +8.500 with a standard error of 3.459. The answer is **both**, the locks and the seeds. The seed half of that answer does not stand outside the plan's rule: its standard error leaves out that the eight lock draws of a seed set share their studies, and against a standard error over studies the shift is 0.8 standard errors from 0 ([note of 2 January 2027](#the-reading-rules), found in the review of T-5827). In all 16 cells of each level the clock reference finds more false alarms than the matched reference does in the same studies. *Hunt-number reference:* of its 32 cells 2 are too generous, 4 are too strict and 26 hold. F is 7.329 at 50 and 8.561 at 75, both over the line. The headline word is "mostly not too generous" at both levels.

**Wrong predictions: 13 of 31.** The plan said that no hunt-number cell would be too generous and that F would cross at neither level for that reference, on the counts or on the excess. All three are wrong. For the clock reference it was wrong that F does not cross at 50, on both answers ("not separated" at 50, "the lock draw" at 75), and on the mean difference at 75 being within two standard errors. It was wrong on the three numbers of draws on both sets, on one and on neither taken together at each level (2, 2, 4 predicted and 3, 2, 3 found at 50; 5, 1, 2 predicted and 5, 2, 1 found at 75; the 2 on one set at 50 and the 5 on both sets at 75 were right), on the number of draws on set B at 50 and on set A at 75, and on which draws those are.

**The limits.** F over the line says that a count differs between lock draws by more than the seeds account for. It does not say which property of a lock draw does it. These are eight lock draws, two seed sets, one extract, 29 encounters, and whole hunts locked. The unit is the made-up study, and all studies draw from the same 29 encounters. This is a check of methods. It claims nothing about whales.

## Key

- **The made-up study.** Each of 29 listeners gets a stranger, a tag of another encounter, whose buzz starts are the cues. The listener cannot have heard it. Nothing is planted, so every study that is found is a false alarm.
- **`Rf`** draws, for each listener, other strangers of the same list, 200 times, and asks where the observed score lies among those 200 scores. With `k` of them at or beyond it on the nearer side, p = 2(k + 1)/201, and the study is found at p ≤ .05, which is 4 or fewer of 200 on the nearer side. The score need not lie outside all 200.
- **W0** places a stranger's buzz by the clock. **W1** puts a buzz of the stranger's hunt `k` at the same fraction of the listener's hunt `k`.
- **`Lq`**, here `L50` and `L75`: each hunt of a stranger is locked with chance q of 100. A buzz of a locked hunt is placed as in W1, any other as in W0.
- **A lock draw** is one choice of which hunts are locked, for all pairs. There are eight per level, `a` to `h`. The same draws serve both levels.
- **A seed set** is the 2,000 study seeds of a cell. The seed picks the strangers.
- **The references.** *Matched*: the reference strangers are placed by the cue world itself. *Clock*: by W0. *Hunt-number*: by W1. The cues are the same in all three.
- **The bench's words** for a count of 2,000: 80 or fewer is **too strict**, 81 to 119 **holds**, 120 or more is **too generous**.
- **`D`** is the count on set A minus the count on set B, for one lock draw.
- **`F`** is the spread of the eight sums A + B over the spread of the eight differences. **The line** is 3.787.
- **The excess `E`** is the count under a reference minus the matched count of the same studies.

On this page **(a)** marks the plan's reading, **(b)** what was read after the results and is not in the plan, and **(c)** explanations, which are guesses about counts on made-up studies.

## What was run

Eight lock draws by two seed sets by two levels is 32 cue cells of 2,000 studies, size 29. Each study was built once and read under three references. Two of the references are placed another way than the cues, which makes 64 readings of `Rf` under them. T-5734 had published eight of those, and 56 are new. Both references are T-5734's. Size 7, level 25 and the other-locks reference of T-5734 were not run.

| Level | Seed set | Seeds | Lock draws | Published in T-5734 |
| --- | --- | --- | --- | --- |
| 50 | A | 310,000 to 311,999 | a to h | a |
| 50 | B | 314,000 to 315,999 | a to h | b |
| 75 | A | 318,000 to 319,999 | a to h | a |
| 75 | B | 322,000 to 323,999 | a to h | b |

Four checks could have stopped the run. None did.

- **Check W:** the cue lists of the four published worlds are those of T-5690, 9,184 of 9,184 lists and 232 of 232 blocks of means.
- **Check M:** in all 32 cells the matched `Rf` count and the fourteen other comparisons are the counts of [T-5737](../tag-lock-draws/README.md), 480 of 480.
- **Check S:** in every study the fourteen other comparisons give the same p under all three references, 896 of 896 lists. Only `Rf` read the change.
- **Check A:** the eight counts of T-5734 came again, 8 of 8.

The work sits on three open pull requests: [#5690](https://github.com/DenisSergeevitch/whales2human/pull/5690), [#5734](https://github.com/DenisSergeevitch/whales2human/pull/5734) and [#5737](https://github.com/DenisSergeevitch/whales2human/pull/5737).

## The reading rules

They were fixed before the run. The table, `D`, F, its line and the headline are [T-5737's rules](../tag-lock-draws/plan.md#how-it-is-read). The standard error, the answer and the excess are this plan's.

- **The locks.** F at or over 3.787: "the locks move this count". Below it: "not shown", never "the locks do nothing". The line is the upper 5% point of F with 7 and 7 degrees of freedom.
- **What the line assumes.** The noise of a count is normal and of one size. Once the part shared by a seed set is out, it is also independent between the eight lock draws. T-5737 named that last one in a later note. It is not given, because the eight draws of a seed set share their strangers. **The share of orders** puts the lock draws of set B in each of the 40,320 orders and counts how often F is at least the observed one. It needs neither normal noise nor one size of noise. It does need a weaker form of the third assumption: with no effect of the locks, the noise must be exchangeable between the lock draws. If some lock draws resembled each other more than others, their counts would run together on both seed sets, and the true order would give a large F more often than its share says. *Changed after review: the plan and the first version of this page said the share needs none of this.* What speaks for exchangeable noise here is the design and not a count: the eight draws were drawn independently by one rule, so any two of them are expected to agree on the same share of hunts (a half at level 50, five eighths at level 75). How far the realized draws depart from that was not measured. The share is printed beside every F and decides nothing.
- **The seeds.** The mean of the eight `D` against its standard error, the standard deviation over the root of 8. That takes the eight differences as independent once their shared shift is out. With no shared shift the mean is more than two standard errors from 0 with chance 8.6%. *Note of 2 January 2027, read after the results, from the review of [T-5827](https://github.com/DenisSergeevitch/whales2human/pull/5827).* For a question about the seed sets that standard error is too small. The eight lock draws of a seed set run on the same 2,000 studies, so a batch that runs high by chance moves all eight `D` together, and the spread of the eight `D` does not see that. The standard error of the mean `D` over studies, with each study's eight found flags from `recount.py` averaged, is 6.9, 8.0 and 6.8 studies at level 50 (matched, clock, hunt number) and 8.4, 10.1 and 8.7 at 75. That is 1.5 to 2.9 times the plan's. Against it the mean `D` is 1.3, 0.3 and 0.6 standard errors from 0 at level 50 and 0.7, 0.8 and 0.6 at 75. Two fair batches would pass the plan's line in about 2.1 of the 6 readings. The supervisor computed this; it is not in the plan and no program in this folder prints it.
- **The answer**, for the clock reference only. F crosses and the mean is within two standard errors: "the lock draw". F does not cross and the mean is beyond two: "the seeds". Both: "both". Neither: "not separated".
- **The headline.** At least five of eight draws too generous on both seed sets: "mostly too generous". At least five on neither: "mostly not too generous". Otherwise "split".

## The clock reference

**(a)** At 50 the count is too generous on both seed sets for draws `a`, `c` and `e`, on B only for `f` and `h`, and on neither for `b`, `d` and `g`.

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 125 | too generous | 132 | too generous | -7 |
| b | 117 | holds | 104 | holds | +13 |
| c | 135 | too generous | 133 | too generous | +2 |
| d | 96 | holds | 109 | holds | -13 |
| e | 153 | too generous | 138 | too generous | +15 |
| f | 117 | holds | 124 | too generous | -7 |
| g | 117 | holds | 119 | holds | -2 |
| h | 114 | holds | 135 | too generous | -21 |

At 75 it is too generous on both for `a`, `d`, `f`, `g` and `h`, on A only for `b` and `c`, and on neither for `e`.

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 136 | too generous | 127 | too generous | +9 |
| b | 120 | too generous | 101 | holds | +19 |
| c | 130 | too generous | 114 | holds | +16 |
| d | 153 | too generous | 131 | too generous | +22 |
| e | 110 | holds | 115 | holds | -5 |
| f | 144 | too generous | 142 | too generous | +2 |
| g | 132 | too generous | 126 | too generous | +6 |
| h | 152 | too generous | 153 | too generous | -1 |

| Reference | Level | Both sets | A only | B only | Neither | Word |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 3 | 0 | 2 | 3 | split |
| clock | 75 | 5 | 2 | 0 | 1 | mostly too generous |
| hunt-number | 50 | 0 | 1 | 0 | 7 | mostly not too generous |
| hunt-number | 75 | 0 | 1 | 0 | 7 | mostly not too generous |

All four readings of counts are over the line, two references by two levels. By chance 0.2 of four would be. They are not four independent looks: the two levels share their lock draws, and the two references share their studies.

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 4.783 | over | 0.022173 | 11.967 | 8.701 | 2.925 | 5.506 | over |
| clock | 75 | 9.384 | over | 0.007490 | 14.164 | 6.918 | 4.156 | 8.284 | over |
| hunt-number | 50 | 7.329 | over | 0.002976 | 14.943 | 8.400 | 3.657 | 7.131 | over |
| hunt-number | 75 | 8.561 | over | 0.006002 | 13.348 | 6.865 | 3.964 | 7.435 | over |

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors | Two samples |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | -2.500 | 12.306 | 4.351 | within two | 15.194 |
| clock | 75 | +8.500 | 9.783 | 3.459 | more than two from 0 | 15.613 |
| hunt-number | 50 | -4.375 | 11.880 | 4.200 | within two | 13.330 |
| hunt-number | 75 | +5.375 | 9.709 | 3.433 | within two | 13.878 |

"Two samples" is the spread that the difference of two independent counts of one rate would have. All four mean differences are smaller than that. So the shift at 75 is shared by the lock draws, but it is not larger than two batches of studies can differ by chance.

| Reference | Level | Set | Mean | SD of the eight | Min | Max | One sample |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | A | 121.750 | 16.705 | 96 | 153 | 10.693 |
| clock | 50 | B | 124.250 | 12.601 | 104 | 138 | 10.795 |
| clock | 75 | A | 134.625 | 15.014 | 110 | 153 | 11.205 |
| clock | 75 | B | 126.125 | 16.479 | 101 | 153 | 10.871 |
| hunt-number | 50 | A | 91.000 | 21.448 | 65 | 126 | 9.320 |
| hunt-number | 50 | B | 95.375 | 11.300 | 83 | 111 | 9.530 |
| hunt-number | 75 | A | 104.125 | 16.453 | 83 | 134 | 9.935 |
| hunt-number | 75 | B | 98.750 | 13.414 | 76 | 117 | 9.689 |

"One sample" is the spread that independent counts of one rate would have.

## The answer to T-5734's open point

**(a)** T-5734 could not say whether the lock draw or the batch of studies made the difference between its draws `a` and `b`. By the plan's rule:

| Level | F | Mean of D | Answer | a on A and b on B | Gap | Part with the lock draw | Part with the seed set |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | crosses | within two | the lock draw | 125 and 104 | +21 | +18.0 | +3.0 |
| 75 | crosses | more than two from 0 | both | 136 and 101 | +35 | +21.0 | +14.0 |

- **At 50, the lock draw.** F is 4.783 and the mean of `D` is −2.500, within two standard errors (4.351 each). Of the published gap of 21 studies, 18 go with the lock draw and 3 with the seed set.
- **At 75, both.** The lock part rests on F = 9.384. The seed part rests on one shared shift of eight differences, +8.500 against a standard error of 3.459, and that standard error takes the eight as independent. It is one sign and not eight. Against the standard error over studies (10.1) the shift is 0.8 standard errors from 0, so nothing here shows that the seed sets differ at 75. "Both" is the word of the plan's rule. Of the published gap of 35 studies, 21 go with the lock draw and 14 with the seed set.

Each part of a gap carries the noise of the four counts it is made from.

The shift at 75 is not special to the clock reference. The matched counts of the same studies lean the same way: their mean `D` is +6.000 in T-5737 ([`locks.txt`](../tag-lock-draws/locks.txt), level 75, line `SEEDS Rf`). With the matched count taken out, the mean difference of the excess is +2.500 with a standard error of 3.703, within two.

## The excess over the matched reference

**(a)** The clock reference finds more false alarms than the matched one in all 16 cells at 50 and in all 16 at 75. The exact p of the split is .05 or less in 10 of 16 cells at 50 and in 13 of 16 at 75, always in that direction.

| Reference | Level | Above 0 | At 0 | Below 0 | p ≤ .05, more found | p ≤ .05, fewer found |
| --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 16 | 0 | 0 | 10 | 0 |
| clock | 75 | 16 | 0 | 0 | 13 | 0 |
| hunt-number | 50 | 6 | 0 | 10 | 2 | 5 |
| hunt-number | 75 | 8 | 0 | 8 | 3 | 3 |

This is a statement about these studies, under these eight lock draws and two seed sets. The cells of a seed set share their strangers, and the two references share their studies. So 16 of 16 is not 16 independent signs.

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | +31 | 57 against 26 | 0.0009 | +30 | 59 against 29 | 0.0018 |
| L50b | +21 | 33 against 12 | 0.0025 | +1 | 28 against 27 | 1.0000 |
| L50c | +31 | 46 against 15 | under 0.0001 | +14 | 38 against 24 | 0.0980 |
| L50d | +10 | 35 against 25 | 0.2451 | +3 | 22 against 19 | 0.7552 |
| L50e | +52 | 67 against 15 | under 0.0001 | +44 | 58 against 14 | under 0.0001 |
| L50f | +31 | 56 against 25 | 0.0008 | +37 | 66 against 29 | 0.0002 |
| L50g | +35 | 56 against 21 | under 0.0001 | +4 | 38 against 34 | 0.7239 |
| L50h | +9 | 25 against 16 | 0.2110 | +34 | 52 against 18 | under 0.0001 |
| L75a | +34 | 52 against 18 | under 0.0001 | +22 | 45 against 23 | 0.0103 |
| L75b | +16 | 38 against 22 | 0.0519 | +5 | 38 against 33 | 0.6353 |
| L75c | +26 | 45 against 19 | 0.0016 | +18 | 39 against 21 | 0.0273 |
| L75d | +47 | 54 against 7 | under 0.0001 | +43 | 55 against 12 | under 0.0001 |
| L75e | +5 | 33 against 28 | 0.6089 | +20 | 43 against 23 | 0.0187 |
| L75f | +46 | 67 against 21 | under 0.0001 | +36 | 59 against 23 | under 0.0001 |
| L75g | +28 | 41 against 13 | 0.0002 | +26 | 44 against 18 | 0.0013 |
| L75h | +47 | 59 against 12 | under 0.0001 | +59 | 67 against 8 | under 0.0001 |

| Cue world | E on A | Split | p | E on B | Split | p |
| --- | --- | --- | --- | --- | --- | --- |
| L50a | -9 | 18 against 27 | 0.2327 | -18 | 19 against 37 | 0.0222 |
| L50b | -9 | 13 against 22 | 0.1755 | -10 | 13 against 23 | 0.1325 |
| L50c | +4 | 24 against 20 | 0.6516 | -14 | 20 against 34 | 0.0759 |
| L50d | -14 | 11 against 25 | 0.0288 | -18 | 9 against 27 | 0.0039 |
| L50e | +25 | 36 against 11 | 0.0003 | +15 | 29 against 14 | 0.0315 |
| L50f | -11 | 17 against 28 | 0.1352 | +3 | 32 against 29 | 0.7982 |
| L50g | -17 | 12 against 29 | 0.0115 | -32 | 14 against 46 | under 0.0001 |
| L50h | +5 | 25 against 20 | 0.5515 | +10 | 35 against 25 | 0.2451 |
| L75a | +8 | 27 against 19 | 0.3020 | -2 | 18 against 20 | 0.8714 |
| L75b | -17 | 12 against 29 | 0.0115 | -9 | 15 against 24 | 0.1996 |
| L75c | -10 | 13 against 23 | 0.1325 | -6 | 14 against 20 | 0.3915 |
| L75d | +8 | 25 against 17 | 0.2800 | +20 | 34 against 14 | 0.0055 |
| L75e | -22 | 9 against 31 | 0.0007 | -19 | 8 against 27 | 0.0019 |
| L75f | +11 | 31 against 20 | 0.1608 | +11 | 31 against 20 | 0.1608 |
| L75g | -2 | 17 against 19 | 0.8679 | +1 | 21 against 20 | 1.0000 |
| L75h | +29 | 36 against 7 | under 0.0001 | +14 | 24 against 10 | 0.0243 |

Under the hunt-number reference the excess has no one direction: above 0 in 6 of 16 cells at 50 and in 8 of 16 at 75.

Three of the four F on the excess are over the line. By chance 0.2 of four would be. They read the same studies as the four F on the counts and add no independent evidence. Here `D` is the excess on A minus the excess on B.

| Reference | Level | F | Against 3.787 | Share of orders | Lock spread | Seed spread left | Lock over seed at most | F, draws c to h | Against 5.050 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clock | 50 | 2.357 | not shown | 0.152530 | 10.025 | 12.171 | 1.991 | 2.159 | under |
| clock | 75 | 8.533 | over | 0.005754 | 14.374 | 7.407 | 3.957 | 8.589 | over |
| hunt-number | 50 | 6.973 | over | 0.013542 | 12.961 | 7.500 | 3.564 | 6.741 | over |
| hunt-number | 75 | 10.178 | over | 0.003720 | 13.595 | 6.346 | 4.333 | 12.286 | over |

| Reference | Level | Mean of D | SD of D | Standard error | Against 0, in standard errors |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | +6.625 | 17.212 | 6.086 | within two |
| clock | 75 | +2.500 | 10.474 | 3.703 | within two |
| hunt-number | 50 | +4.750 | 10.607 | 3.750 | within two |
| hunt-number | 75 | -0.625 | 8.975 | 3.173 | within two |

At 50 the two views of the clock reference differ. The locks move its count (F = 4.783, share of orders 0.022173). That they move its excess is not shown (F = 2.357, share 0.152530).

## The hunt-number reference

**(a)** No lock draw is too generous on both seed sets, at 50 or at 75. One is on set A only at each level: `e` at 50 with 126 of 2,000, and `h` at 75 with 134. On set B the same two draws hold, with 109 and 108. The headline word is "mostly not too generous" at both levels. F is over the line at both, 7.329 and 8.561, with shares of orders 0.002976 and 0.006002. So the locks move this count as well.

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 85 | holds | 84 | holds | +1 |
| b | 87 | holds | 93 | holds | -6 |
| c | 108 | holds | 105 | holds | +3 |
| d | 72 | too strict | 88 | holds | -16 |
| e | 126 | too generous | 109 | holds | +17 |
| f | 75 | too strict | 90 | holds | -15 |
| g | 65 | too strict | 83 | holds | -18 |
| h | 110 | holds | 111 | holds | -1 |

| Lock draw | Set A | Word | Set B | Word | D = A − B |
| --- | --- | --- | --- | --- | --- |
| a | 110 | holds | 103 | holds | +7 |
| b | 87 | holds | 87 | holds | +0 |
| c | 94 | holds | 90 | holds | +4 |
| d | 114 | holds | 108 | holds | +6 |
| e | 83 | holds | 76 | too strict | +7 |
| f | 109 | holds | 117 | holds | -8 |
| g | 102 | holds | 101 | holds | +1 |
| h | 134 | too generous | 108 | holds | +26 |

**(b) Read after the results: the words of all 32 cells of each reference, and T-5734's counts beside them.** The plan does not ask for these two tallies.

| Reference | Level | Too generous | Holds | Too strict | The too strict cells |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | 8 | 8 | 0 | none |
| clock | 75 | 12 | 4 | 0 | none |
| clock | both | 20 | 12 | 0 | none |
| hunt-number | 50 | 1 | 12 | 3 | L50d on A, 72; L50f on A, 75; L50g on A, 65 |
| hunt-number | 75 | 1 | 14 | 1 | L75e on B, 76 |
| hunt-number | both | 2 | 26 | 4 | L50d on A, 72; L50f on A, 75; L50g on A, 65; L75e on B, 76 |

| Reference | Level | T-5734, a on A | T-5734, b on B | The sixteen counts here | Too generous here |
| --- | --- | --- | --- | --- | --- |
| clock | 50 | 125, too generous | 104, holds | 96 to 153 | 8 of 16 |
| clock | 75 | 136, too generous | 101, holds | 101 to 153 | 12 of 16 |
| hunt-number | 50 | 85, holds | 93, holds | 65 to 126 | 1 of 16 |
| hunt-number | 75 | 110, holds | 87, holds | 76 to 134 | 1 of 16 |

T-5734 found the hunt-number reference "not too generous in any of its 14 cells": 13 held and one was too strict. Its partly locked cells had two lock draws, each on its own seeds. Four of its 14 cells are cells here, and all four counts came again. What is now known beyond them, at 29 encounters and levels 50 and 75: all 8 cells of T-5734's own draws `a` and `b` hold here, on either seed set, and in the 24 cells of the six other lock draws the same reference is too generous in 2 and too strict in 4. Of all 32 cells that is 2 and 4. Which draw it meets moves its count.

T-5734 found the clock reference too generous in two of the four cells it shares with this run. Here it is too generous in 8 of 16 cells at 50 and in 12 of 16 at 75, and too strict in none. Its counts run from 96 to 153.

## What the F line can and cannot see

- T-5737's numbers: if the lock spread equals the seed spread left, F crosses in 38% of tries. At half of it, 12%. At one and a half times, 68%. At twice, 86%. So "not shown" for the excess of the clock reference at 50 still allows a lock spread of up to 1.991 times the seed spread left.
- Over the line, F says that the lock draws that run high on one batch of studies run high on the other. The two batches share no study.
- It does not say what it is about a lock draw that does it.
- F on draws `c` to `h` alone, which T-5734 had not seen, is over its own line of 5.050 in all four readings of counts and in three of the four of the excess. It decides nothing.
- **(b)** One of the assumptions looks strained. This was read after the results, and the plan has no rule for it: it prints the spread of each seed set and does not compare them. Under the hunt-number reference at 50 the eight counts spread by 21.448 on set A and by 11.300 on set B. This run does not explain that.

**(c) Explanations, not tested.**

- Under a fixed reference a seed gives the same 200 chance scores whatever the locks, and only the observed score moves. A lock draw that shifts the average score of the cue lists, or widens their spread, would then move the count, and the reference would not follow. A matched reference would follow. Its F was 1.112 at 50 and 0.232 at 75 in T-5737 (`locks.txt`, lines `TWOWAY Rf`). Neither the average nor the spread was measured for draws `c` to `h`.
- The excess carries the noise of the matched count as well. That may be why its F at 50 is under the line while that of the count is over it.

## Predictions one by one

The plan's words are quoted. The hunt-number reference comes first.

| Prediction | The plan's words | Found | Verdict |
| --- | --- | --- | --- |
| Hunt number, the 32 cells | None of its 32 cells is too generous. | 2 of 32: L50e on A, 126; L75h on A, 134 | wrong |
| Hunt number, F | F crosses at neither level. | F = 7.329 at 50 and 8.561 at 75 | wrong |
| Hunt number, headline word | The headline word is "mostly not too generous" at both | mostly-not-too-generous at 50, mostly-not-too-generous at 75 | right |
| Hunt number, both sets | with 0 of 8 on both sets | 0 of 8 at 50, 0 of 8 at 75 | right |
| Clock, 50, too generous on set A | 3 of 8 | 3 of 8: a, c, e | right |
| Clock, 75, too generous on set A | 6 of 8 | 7 of 8: a, b, c, d, f, g, h | wrong |
| Clock, 50, too generous on set B | 3 of 8 | 5 of 8: a, c, e, f, h | wrong |
| Clock, 75, too generous on set B | 5 of 8 | 5 of 8: a, d, f, g, h | right |
| Clock, 50, on both, on one, on neither | 2, 2, 4 | 3, 2, 3 | wrong |
| Clock, 75, on both, on one, on neither | 5, 1, 2 | 5, 2, 1 | wrong |
| Clock, 50, headline word | split | split | right |
| Clock, 75, headline word | mostly too generous | mostly-too-generous | right |
| Clock, 50, sign of the mean of D | below 0 | -2.500 | right |
| Clock, 75, sign of the mean of D | above 0 | +8.500 | right |
| Clock, 50, mean of D against two standard errors | within | -2.500, two standard errors are 8.701 | right |
| Clock, 75, mean of D against two standard errors | within | +8.500, two standard errors are 6.918 | wrong |
| Clock, 50, F | does not cross | F = 4.783 | wrong |
| Clock, 75, F | crosses | F = 9.384 | right |
| Clock, 50, answer | not separated | the-lock-draw | wrong |
| Clock, 75, answer | the lock draw | both | wrong |
| Clock, 50, the draws on A | on A at 50 `a` (known, 125), `c` and `e` | a, c, e | right |
| Clock, 50, the draws on B | on B `c`, `e` and `g` | a, c, e, f, h | wrong |
| Clock, 75, the draws on A | At 75 all but `b` and `e` | a, b, c, d, f, g, h | wrong |
| Clock, 75, the draws on B | less one on B for noise around 120 | a, d, f, g, h | right |
| Excess, clock, 50 | at least 13 of 16 at 50 | above 0 in 16 of 16 | right |
| Excess, clock, 75 | at least 14 of 16 at 75 | above 0 in 16 of 16 | right |
| Excess, clock, 50, F | F on `E` does not cross at 50 | F = 2.357 | right |
| Excess, clock, 75, F | and crosses at 75 | F = 8.533 | right |
| Excess, hunt number, 50 | in at most 8 of 16 at each level | above 0 in 6 of 16 | right |
| Excess, hunt number, 75 | in at most 8 of 16 at each level | above 0 in 8 of 16 | right |
| Excess, hunt number, F | F on `E` crosses at neither. | F = 6.973 at 50 and 10.178 at 75 | wrong |

| Predictions | Right | Wrong | Cannot be told |
| --- | --- | --- | --- |
| 31 | 18 | 13 | 0 |

Four of the lines judge which draws the plan named in its reasons.

## What this shows and does not show

It shows that in these made-up worlds, at 29 encounters and levels 50 and 75, the false-alarm count of a stranger reference placed by the clock or by hunt number depends on which hunts are shared. For a real pair of tagged whales nobody knows which hunts those are. An analyst who places the reference by one of these two rules cannot read the false-alarm rate off the level alone. The clock reference is above the matched one in every one of the 32 cells. The hunt-number reference is too generous on both seed sets for none of the 16 draws and levels, but single cells fall on both sides of "holds".

It does not show why. It says nothing about how often a reference finds a real response, because nothing is planted. It says nothing about 7 encounters, other levels or another extract. Real companions may share parts of every hunt instead of whole hunts. A reference that holds here is not shown to be safe on a real pair.

It is exploratory: the question came from four of the 32 clock counts. It cannot move the progress bar. No row of the discovery table changes.

## Counted once more

- **The checks:** W, M, S and A passed, as above.
- **The recount.** The supervisor wrote [`recount.py`](recount.py) from the plan while the run was going. It builds the lock worlds with its own placement and lock rule, and makes the draw of strangers, the reference sets, the nearer-side count and the paired split again. Two things it takes from the bench and does not make again: the per-second buzz score of each listener, which it only averages at the cue seconds, and the finished W0 and W1 cue lists behind the clock and the hunt-number reference. A fault in the bench's score or in its W0 or W1 placement would be in the run and in the recount alike. The recount is independent of `reflocks.py`, `locks.py` and `mismatch.py`, not of the bench. *The first version of this page said it makes the score again.* `recount.txt` ends "recount: 96 of 96 readings the same". `Rf` is the one comparison recounted.
- **The reading.** `table.py` works out every line of `reflocks.txt` again from the counts and the splits, the share of the 40,320 orders included, and stops at the first line that does not follow. None did. It takes the counts and the splits themselves as given.

## How to repeat it

No manual step. `reflocks.py` and its tests need `numpy` and `scipy`. `recount.py` needs `numpy` only. `table.py` and its tests need neither. The full run was made once, in about 58 minutes on 12 processes. `checks.txt` and `reflocks.txt` hold no time and no job count. Only the first 10 studies of each cell were compared between two job counts.

```sh
python3 -I experiments/tag-ref-locks/test_reflocks.py
python3 -I experiments/tag-ref-locks/reflocks.py --jobs 12
python3 -I -B experiments/tag-ref-locks/recount.py experiments/tag-ref-locks/reflocks.txt | diff experiments/tag-ref-locks/recount.txt -
python3 -I experiments/tag-ref-locks/test_table.py
python3 -I experiments/tag-ref-locks/table.py --check
```

The `diff` line prints nothing when the recount agrees. `table.py` without `--check` writes `tables.md`.

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256 before using it.

The parents are [T-5605](../../tools/tag-onset-bench.md), the bench; [T-5632](../tag-bench-runs/README.md), the nearer-side count; [T-5690](../tag-world-between/README.md), the worlds; [T-5734](../tag-ref-mismatch/README.md), the question and the two references; and [T-5737](../tag-lock-draws/README.md), the eight lock draws, the seed sets and the reading.

## Next steps

- The same table at 7 encounters. #5741 (how often the references find a planted silence at the nominal cut) and #5754 (the same at an equal false-alarm rate) are about planted studies.
- Which property of a lock draw moves the count: the average score of its cue lists, their spread, or something else.
- A reference placed by the measured overlap of the real pair.
- More seed sets. Two batches give one shared shift.
