@lari4 · [#5821](https://github.com/DenisSergeevitch/whales2human/pull/5821) · T-5821 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](side.py) · [Tests](test_side.py) · [Output](side.txt) · [Checks](checks.txt) · [Kept counts](sides.txt) · [Table program](table.py) · [Table tests](test_table.py) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt)

# On the silence side alone, 2 of 12 deficits of a mismatched stranger reference are still told apart, and the side of the false alarms is neither the main story nor ruled out (made-up studies on these Norwegian tag records, 7 encounters, a planted silence)

[T-5754](../tag-ref-roc/README.md) planted a silence in made-up studies and held each way of placing the strangers of `Rf` to the same false-alarm rate. In 12 of 21 pairs the reference placed another way than the cues (mismatched) found fewer planted silences than the one placed as the cues are (matched). Its page guessed at a cause. The p is two-sided, and a silence is a fall. A reference centred too low could spend its false alarms on rises, which leaves a stricter cut for falls. That page kept no side. This one keeps it, on the same studies, and asks two things: are the false alarms lopsided, and is the deficit still there when each reference is held to 50 false alarms of 2,000 on the silence side alone?

**(a) By the plan's rule the answer is "neither".** In 10 of the 12 pairs the difference on the silence side is not told apart from 0, and in 2 it is still "fewer": W1 cues under the clock reference, at both shares. In 7 of the 12 the null studies of the mismatched reference lean to the rise side. The rival explains 7 pairs, fails in 2 and cannot be told in 3. The plan set "main story" at 9 or more explained with at most 1 failed, and "wrong" at 6 or more failed. The 7 explained pairs all come from two made-up worlds, `L50a` and `L75a`. The 12 pairs rest on only 7 null cells, because the two shares of a world use the same null studies. **(b) "Not told apart" is weak evidence here.** The difference is still below 0 in 11 of the 12 pairs. In 7 of the 10 pairs not told apart, T-5754's difference lies inside the new interval. Those 7 have not been shown to differ from T-5754's reading.

**Wrong predictions.** 21 of 54 rows were wrong, 32 right, and 1 cannot be told. The plan said the hunt-number reference would lean to the rise side in none of its null cells; it does in 2. It said the clock would lean in 3; it does in 2, and not with W1 cues, and in `L50b` it has more falls than rises. With W0 cues at 7 encounters the plan had the hunt number leaning to the fall side, which it does not, and its two differences there were too low. In the test below it gave the wrong word for the difference in pairs 4, 8 and 11, a value too far off in pair 1, and the wrong verdict in pairs 1, 4, 6, 8 and 11. Its headline of 5, 3 and 4 is right only by its own margin of 2: the run gave 7, 2 and 3. The reason it gave was wrong. It said the deficit of the hunt number needs another cause, and the rival explains 3 of those 4 pairs.

**Limits.** All 12 pairs are at 7 encounters, with two lock draws per level. The leans to the rise side are in `L50a` and `L75a` and not in `L50b` and `L75b`, so they may belong to those two draws. #5805 found at 29 encounters that the false-alarm count of either reference moves with the lock draw. A lean is read at one cut. It does not show what caused it. The program plants the silence, and the unit is the made-up study, so nothing here is about whales. This is an exploratory check of methods. It cannot move the progress bar, and no row of the discovery table changes.

## Key

- **`Rf`**: for each encounter it draws a stranger from that listener's own list and scores the stranger's cues on the listener's record. 200 such chance sets are the comparison. [The bench](../../tools/tag-onset-bench.md) defines it.
- **W0**: a stranger's buzz is placed by the UTC time of day. **W1**: it is placed at the same fraction of the listener's hunt with the same number. **`Lq`**: a share q/100 of the stranger's hunts is placed as in W1 and the rest as in W0 ([T-5690](../tag-world-between/README.md)). **A lock draw**, `a` or `b`, is one random choice of which hunts are locked.
- **Cue world**: how the cues are placed. **Reference**: how the strangers of `Rf` are placed. **Matched**: as the cues are. **Hunt number**: W1. **Clock**: W0. **Mismatched**: not matched.
- **The planted silence**: each cue is kept with probability `share`, and a kept cue deletes every buzz start of the listener in the next 120 s. A **null study** has nothing planted.
- **`low`** and **`high`**: of the 200 chance sets, those at or below the observed score, and those at or above it. A tie counts in both.
- **Fall**: `low` is the smaller. This is the silence side. **Rise**: `high` is the smaller.
- **The two-sided step `t`**: the smaller of `low` and `high`, plus 1, and at most 101. p = 2t/201, and at most 1: a study with 100 on each side has step 101 and p = 1. The nominal cut p ≤ .05 is step 5. On one side alone, p = (`low` + 1)/201 for a fall.
- **`F100`** and **`D`** (T-5754): the planted studies found, of 1,000, when a reference finds 100 of 2,000 null studies on both sides together; and a reference's `F100` minus the matched one's.
- **`G50`** and **`Dg`** (this page): the planted studies found, of 1,000, when a reference finds 50 of 2,000 null studies as falls; and a reference's `G50` minus the matched one's. Both `F100` and `G50` are read between two steps.
- **A lean**: the false alarms of a null cell at the nominal cut split unevenly between falls and rises, with an exact two-sided binomial p at or below .05.
- **The rival**: T-5754's guess that the side of the false alarms makes the deficit.

## What was run

The cells of T-5754 and no others: 7 null groups of 2,000 made-up studies and 13 planted groups of 1,000, each read under two or three references. That is 18 null cells, 34 planted cells and 21 pairs of a mismatched reference with the matched one. The seeds are T-5754's, and [the plan](plan.md) lists them. No study seed is new. These studies have now been read three times, so this is not an independent check of T-5754.

What is new is that `low` and `high` are kept for every study under every reference, in [`sides.txt`](sides.txt).

Three checks can stop the run, and all passed. Check B: between the references of one study nothing but the two p values of `Rf` differs. Check P: the two-sided step of every study is the one T-5754 published. Check C: the counts at p ≤ .05 are the published null and found counts.

This work sits on four open pull requests: [#5754](https://github.com/DenisSergeevitch/whales2human/pull/5754), [#5741](https://github.com/DenisSergeevitch/whales2human/pull/5741), [#5734](https://github.com/DenisSergeevitch/whales2human/pull/5734) and [#5690](https://github.com/DenisSergeevitch/whales2human/pull/5690).

## Which side is the silence side

The plan took the side from the code, before the run. A kept cue deletes the buzz starts that its own score counts with a plus, so the observed score goes down and `low` becomes small. The plan also said what would void the readings: a planted cell with more rises than falls. There is none. The table gives falls and rises among the planted studies found at the nominal cut.

| Cue world | Share | Size | Matched | Hunt number | Clock |
| --- | --- | --- | --- | --- | --- |
| W0 | 0.2 | 7 | 382 and 2 | 360 and 1 | the matched cell |
| W0 | 0.5 | 7 | 839 and 0 | 865 and 0 | the matched cell |
| L50a | 0.2 | 7 | 573 and 0 | 508 and 0 | 532 and 0 |
| L50a | 0.5 | 7 | 953 and 0 | 937 and 0 | 931 and 0 |
| L50b | 0.2 | 7 | 561 and 0 | 550 and 0 | 577 and 0 |
| L50b | 0.5 | 7 | 939 and 0 | 939 and 0 | 945 and 0 |
| L75a | 0.2 | 7 | 621 and 0 | 590 and 1 | 648 and 1 |
| L75a | 0.5 | 7 | 965 and 0 | 959 and 0 | 960 and 0 |
| L75b | 0.2 | 7 | 671 and 0 | 603 and 0 | 648 and 0 |
| L75b | 0.5 | 7 | 973 and 0 | 969 and 0 | 964 and 0 |
| W1 | 0.2 | 7 | 683 and 0 | the matched cell | 699 and 0 |
| W1 | 0.5 | 7 | 994 and 0 | the matched cell | 987 and 0 |
| W0 | 0.2 | 29 | 944 and 0 | 958 and 0 | the matched cell |

## Reading 1: the side of the false alarms

**(a) The plan's reading.** The matched reference leans in 0 of 7 null cells. The hunt number leans to the rise side in 2 of 6, `L50a` and `L75a`, and to the fall side in 1, W0 cues at 29 encounters. The clock leans to the rise side in 2 of 5, `L50a` and `L75a`.

| Cue world | Size | Reference | Found of 2,000 | Falls | Rises | Split p | Lean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 7 | matched | 109 | 60 | 49 | 0.338185 | no lean |
| W0 | 7 | hunt number | 113 | 62 | 51 | 0.346893 | no lean |
| L50a | 7 | matched | 93 | 44 | 49 | 0.678532 | no lean |
| L50a | 7 | hunt number | 87 | 32 | 55 | 0.017828 | leans to the rise side |
| L50a | 7 | clock | 110 | 37 | 73 | 0.000769 | leans to the rise side |
| L50b | 7 | matched | 109 | 65 | 44 | 0.054909 | no lean |
| L50b | 7 | hunt number | 97 | 53 | 44 | 0.416775 | no lean |
| L50b | 7 | clock | 124 | 67 | 57 | 0.419074 | no lean |
| L75a | 7 | matched | 86 | 41 | 45 | 0.746534 | no lean |
| L75a | 7 | hunt number | 100 | 38 | 62 | 0.020979 | leans to the rise side |
| L75a | 7 | clock | 129 | 52 | 77 | 0.034187 | leans to the rise side |
| L75b | 7 | matched | 85 | 44 | 41 | 0.828423 | no lean |
| L75b | 7 | hunt number | 83 | 38 | 45 | 0.510410 | no lean |
| L75b | 7 | clock | 101 | 46 | 55 | 0.426160 | no lean |
| W1 | 7 | matched | 83 | 43 | 40 | 0.826405 | no lean |
| W1 | 7 | clock | 144 | 67 | 77 | 0.453372 | no lean |
| W0 | 29 | matched | 105 | 57 | 48 | 0.435114 | no lean |
| W0 | 29 | hunt number | 93 | 66 | 27 | 0.000065 | leans to the fall side |

| Reference | Null cells | Lean to the rise side | Lean to the fall side | No lean | More rises than falls |
| --- | --- | --- | --- | --- | --- |
| matched | 7 | 0 | 0 | 7 | 2 |
| hunt number | 6 | 2 | 1 | 3 | 3 |
| clock | 5 | 2 | 0 | 3 | 4 |

**(b) Read after the results.** 5 of 11 mismatched cells lean. If every split were fair, at most 0.55 of 11 would lean by chance at .05. The cells are not separate tests: the two references of one cue world are read on the same studies. So the two leans of `L50a` are not independent of each other, and neither are the two of `L75a`.

| Null cells | Cells | Lean to the rise side | Lean to the fall side | No lean | Expected by chance, at most |
| --- | --- | --- | --- | --- | --- |
| matched | 7 | 0 | 0 | 7 | 0.35 |
| mismatched | 11 | 4 | 1 | 6 | 0.55 |
| mismatched, used by the 12 pairs | 7 | 4 | 0 | 3 | 0.35 |

## Reading 2: an equal false-alarm rate on the silence side

The plan's rule: the lower cut is the largest step with at most 50 null falls, the upper cut is the next step, and `G50` lies on the straight line between them where the null count is 50. The interval is the 2.5th to the 97.5th percentile of `Dg` over 2,000 resamples of the studies. The words: "**fewer** when the upper end is below 0, **more** when the lower end is above 0, otherwise **not told apart**, also when an end is exactly 0. "Not told apart" does not say that the two are equal."

**(a) The plan's reading.** `Dg` is "fewer" in 2 of the 21 pairs and not told apart in the other 19. T-5754 had "fewer" in 12, "more" in 1 and not told apart in 8.

| Cue world | Share | Size | Reference | G50 | G50 matched | Dg | 95% interval | Word | D of T-5754 | 95% interval | Word | Dg-D |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 0.2 | 7 | hunt number | 330.00 | 350.33 | -20.33 | -81.28 to +30.52 | not told apart | -28.27 | -70.14 to +7.08 | not told apart | +7.94 |
| W0 | 0.5 | 7 | hunt number | 834.00 | 821.50 | +12.50 | -25.69 to +49.43 | not told apart | +13.01 | -17.88 to +43.03 | not told apart | -0.51 |
| L50a | 0.2 | 7 | hunt number | 606.00 | 594.27 | +11.73 | -37.63 to +58.91 | not told apart | -46.87 | -86.00 to -3.01 | fewer | +58.60 |
| L50a | 0.2 | 7 | clock | 585.00 | 594.27 | -9.27 | -59.26 to +49.17 | not told apart | -94.54 | -137.41 to -37.61 | fewer | +85.27 |
| L50a | 0.5 | 7 | hunt number | 964.00 | 956.82 | +7.18 | -9.77 to +20.40 | not told apart | -9.29 | -25.23 to +5.89 | not told apart | +16.47 |
| L50a | 0.5 | 7 | clock | 947.50 | 956.82 | -9.32 | -25.55 to +8.98 | not told apart | -36.25 | -54.72 to -15.91 | fewer | +26.93 |
| L50b | 0.2 | 7 | hunt number | 541.75 | 512.12 | +29.63 | -10.78 to +73.78 | not told apart | +14.61 | -19.02 to +52.84 | not told apart | +15.02 |
| L50b | 0.2 | 7 | clock | 521.64 | 512.12 | +9.53 | -35.52 to +50.75 | not told apart | -13.00 | -55.34 to +29.59 | not told apart | +22.53 |
| L50b | 0.5 | 7 | hunt number | 936.00 | 918.65 | +17.35 | -1.89 to +35.33 | not told apart | +10.40 | -4.79 to +27.12 | not told apart | +6.95 |
| L50b | 0.5 | 7 | clock | 927.57 | 918.65 | +8.92 | -8.71 to +24.92 | not told apart | -0.81 | -17.37 to +17.36 | not told apart | +9.73 |
| L75a | 0.2 | 7 | hunt number | 642.92 | 662.40 | -19.48 | -63.80 to +23.20 | not told apart | -61.33 | -95.76 to -26.69 | fewer | +41.85 |
| L75a | 0.2 | 7 | clock | 639.83 | 662.40 | -22.57 | -73.05 to +35.00 | not told apart | -65.98 | -103.65 to -23.46 | fewer | +43.41 |
| L75a | 0.5 | 7 | hunt number | 967.38 | 973.10 | -5.72 | -16.40 to +4.93 | not told apart | -12.00 | -25.34 to -3.20 | fewer | +6.28 |
| L75a | 0.5 | 7 | clock | 957.50 | 973.10 | -15.60 | -33.41 to +0.04 | not told apart | -30.90 | -47.89 to -13.34 | fewer | +15.30 |
| L75b | 0.2 | 7 | hunt number | 665.00 | 693.50 | -28.50 | -65.34 to +11.80 | not told apart | -48.92 | -85.98 to -15.11 | fewer | +20.42 |
| L75b | 0.2 | 7 | clock | 659.56 | 693.50 | -33.94 | -69.01 to +21.63 | not told apart | -56.67 | -86.48 to -18.71 | fewer | +22.73 |
| L75b | 0.5 | 7 | hunt number | 979.43 | 976.75 | +2.68 | -5.82 to +11.43 | not told apart | +0.37 | -8.79 to +7.88 | not told apart | +2.31 |
| L75b | 0.5 | 7 | clock | 967.11 | 976.75 | -9.64 | -22.00 to +1.61 | not told apart | -14.76 | -26.00 to -4.28 | fewer | +5.12 |
| W1 | 0.2 | 7 | clock | 640.40 | 699.92 | -59.52 | -111.69 to -6.80 | fewer | -68.55 | -109.50 to -29.21 | fewer | +9.03 |
| W1 | 0.5 | 7 | clock | 975.80 | 994.58 | -18.78 | -32.22 to -6.50 | fewer | -19.39 | -31.60 to -9.14 | fewer | +0.61 |
| W0 | 0.2 | 29 | hunt number | 939.82 | 934.90 | +4.92 | -10.40 to +43.12 | not told apart | +22.49 | +9.61 to +37.83 | more | -17.57 |

## The test of the rival

The plan's rule for one of the 12 pairs: the rival **fails** if `Dg` is still "fewer". It **explains** the pair if `Dg` is not told apart or "more" and the null cell of that reference leans to the rise side. Otherwise it **cannot be told**.

**(a) The plan's reading.**

| # | Cue world | Share | Reference | Dg | 95% interval | Word of Dg | D of T-5754 | 95% interval | Falls and rises, null cell | Lean | The rival |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | L50a | 0.2 | hunt number | +11.73 | -37.63 to +58.91 | not told apart | -46.87 | -86.00 to -3.01 | 32 and 55 | leans to the rise side | explains |
| 2 | L50a | 0.2 | clock | -9.27 | -59.26 to +49.17 | not told apart | -94.54 | -137.41 to -37.61 | 37 and 73 | leans to the rise side | explains |
| 3 | L50a | 0.5 | clock | -9.32 | -25.55 to +8.98 | not told apart | -36.25 | -54.72 to -15.91 | 37 and 73 | leans to the rise side | explains |
| 4 | L75a | 0.2 | hunt number | -19.48 | -63.80 to +23.20 | not told apart | -61.33 | -95.76 to -26.69 | 38 and 62 | leans to the rise side | explains |
| 5 | L75a | 0.2 | clock | -22.57 | -73.05 to +35.00 | not told apart | -65.98 | -103.65 to -23.46 | 52 and 77 | leans to the rise side | explains |
| 6 | L75a | 0.5 | hunt number | -5.72 | -16.40 to +4.93 | not told apart | -12.00 | -25.34 to -3.20 | 38 and 62 | leans to the rise side | explains |
| 7 | L75a | 0.5 | clock | -15.60 | -33.41 to +0.04 | not told apart | -30.90 | -47.89 to -13.34 | 52 and 77 | leans to the rise side | explains |
| 8 | L75b | 0.2 | hunt number | -28.50 | -65.34 to +11.80 | not told apart | -48.92 | -85.98 to -15.11 | 38 and 45 | no lean | cannot be told |
| 9 | L75b | 0.2 | clock | -33.94 | -69.01 to +21.63 | not told apart | -56.67 | -86.48 to -18.71 | 46 and 55 | no lean | cannot be told |
| 10 | L75b | 0.5 | clock | -9.64 | -22.00 to +1.61 | not told apart | -14.76 | -26.00 to -4.28 | 46 and 55 | no lean | cannot be told |
| 11 | W1 | 0.2 | clock | -59.52 | -111.69 to -6.80 | fewer | -68.55 | -109.50 to -29.21 | 67 and 77 | no lean | fails |
| 12 | W1 | 0.5 | clock | -18.78 | -32.22 to -6.50 | fewer | -19.39 | -31.60 to -9.14 | 67 and 77 | no lean | fails |

| Pairs with | All 12 | Hunt number | Clock |
| --- | --- | --- | --- |
| Dg: fewer | 2 of 12 | 0 of 4 | 2 of 8 |
| Dg: not told apart | 10 of 12 | 4 of 4 | 6 of 8 |
| Dg: more | 0 of 12 | 0 of 4 | 0 of 8 |
| the null cell: leans to the rise side | 7 of 12 | 3 of 4 | 4 of 8 |
| the null cell: no lean | 5 of 12 | 1 of 4 | 4 of 8 |
| the null cell: leans to the fall side | 0 of 12 | 0 of 4 | 0 of 8 |
| the rival: explains | 7 of 12 | 3 of 4 | 4 of 8 |
| the rival: fails | 2 of 12 | 0 of 4 | 2 of 8 |
| the rival: cannot be told | 3 of 12 | 1 of 4 | 2 of 8 |

| The rival | Pairs of 12 | Main story needs | Wrong as the main story needs |
| --- | --- | --- | --- |
| explains | 7 | at least 9 | - |
| fails | 2 | at most 1 | at least 6 |
| cannot be told | 3 | - | - |
| the word | neither | - | - |

- **Explained, 7 pairs.** The three pairs of `L50a` among the 12 and all four of `L75a`. They rest on four null cells.
- **Cannot be told, 3 pairs.** All are in `L75b`. `Dg` is not told apart, but the false alarms do not lean: 38 falls and 45 rises for the hunt number, 46 and 55 for the clock. The lean that the rival needs is not seen, so the rule gives no verdict.
- **Failed, 2 pairs.** W1 cues under the clock reference, at both shares. `Dg` is −59.52 and −18.78, and both intervals lie below 0. The false alarms do not lean: 67 falls and 77 rises. The plan says what such a pair leaves: "a reference whose chance scores follow the study's own listeners less closely: it sets a cut that fits some studies and not others. This task does not count that."

The plan also named what speaks against the rival whatever its numbers say: "a mismatched reference with `D` below 0 whose false alarms are balanced, or lean to the fall side". The null cells of `L75b` and W1 in this table do not lean. They are 3 of the 7 null cells behind the 12 pairs. The plan did not limit that sentence to the 12 pairs. Two more null cells of a mismatched reference have a `D` below 0 and no lean, both with more falls than rises: W0 cues under the hunt-number reference at 7 encounters (62 falls and 51 rises; `D` is −28.27 at share 0.2 and +13.01 at share 0.5, so it counts at one share only) and `L50b` under the clock reference (67 and 57; `D` is −13.00 and −0.81). None of those `D` was told apart from 0, so they weigh little. They are in [the other 9 pairs](#the-other-9-pairs).

**(b) Read after the results: how much "not told apart" is worth.** 50 null studies on one side fix the cut here, where T-5754 had 100 on two sides. The plan expected wider intervals for that reason. They are wider in 9 of the 12 pairs. In the other 3, all at share 0.5, they are a little narrower.

| Pairs with | All 12 | Explained | Cannot be told | Failed |
| --- | --- | --- | --- | --- |
| Dg below 0 | 11 of 12 | 6 of 7 | 3 of 3 | 2 of 2 |
| Dg below 0 at 40, at 50 and at 60 null studies | 10 of 12 | 5 of 7 | 3 of 3 | 2 of 2 |
| published D inside the interval of Dg | 9 of 12 | 4 of 7 | 3 of 3 | 2 of 2 |
| not told apart, and published D inside the interval of Dg | 7 of 12 | 4 of 7 | 3 of 3 | 0 of 2 |
| Dg above the published D | 12 of 12 | 7 of 7 | 3 of 3 | 2 of 2 |
| interval of Dg wider than that of D | 9 of 12 | 4 of 7 | 3 of 3 | 2 of 2 |

- `Dg` is still below 0 in 11 of the 12 pairs. The exception is the hunt number in `L50a`, +11.73.
- T-5754's `D` lies inside the interval of `Dg` in 9 of the 12. Two of these are the pairs that fail. The other 7 are pairs 4 to 10. A pair whose `Dg` is not told apart and whose published `D` lies inside the interval of `Dg` has not been shown to differ from T-5754's reading. This holds for all four explained pairs of `L75a` and for the three pairs of `L75b`.
- Only the three pairs of `L50a` have a `Dg` that is not told apart from 0 and a `D` outside its interval.
- These tallies are not tests. `D` and `Dg` come from the same studies, and no interval was made for their difference.
- `Dg` lies above `D` in all 12 pairs. Part of that is expected from the choice: the 12 were picked because their `D` was low.
- Pair 7 is at the edge. Its interval ends at +0.04. With an end just below 0 its word would be "fewer" and the rival would fail there. The headline would still be "neither".

`G40` and `G60` are the plan's sensitivity and decide nothing. They have no interval and no second count. `Dg` keeps its sign at all three targets in 11 of the pairs; the clock in `L50a` at share 0.2 is the one that changes.

| # | Cue world | Share | Reference | Dg at 40 | Dg at 50 | Dg at 60 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | L50a | 0.2 | hunt number | +1.40 | +11.73 | +12.22 |
| 2 | L50a | 0.2 | clock | -3.29 | -9.27 | +1.38 |
| 3 | L50a | 0.5 | clock | -8.36 | -9.32 | -7.08 |
| 4 | L75a | 0.2 | hunt number | -16.88 | -19.48 | -34.20 |
| 5 | L75a | 0.2 | clock | -18.10 | -22.57 | -15.00 |
| 6 | L75a | 0.5 | hunt number | -3.84 | -5.72 | -8.00 |
| 7 | L75a | 0.5 | clock | -19.40 | -15.60 | -12.40 |
| 8 | L75b | 0.2 | hunt number | -26.67 | -28.50 | -15.73 |
| 9 | L75b | 0.2 | clock | -10.74 | -33.94 | -24.78 |
| 10 | L75b | 0.5 | clock | -10.54 | -9.64 | -7.11 |
| 11 | W1 | 0.2 | clock | -75.33 | -59.52 | -45.64 |
| 12 | W1 | 0.5 | clock | -24.80 | -18.78 | -12.87 |

## The other 9 pairs

**(a) The plan's reading.** None of the nine is told apart.

| Cue world | Share | Size | Reference | D of T-5754 | Word | Dg | Word | Falls and rises, null cell | Lean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 0.2 | 7 | hunt number | -28.27 | not told apart | -20.33 | not told apart | 62 and 51 | no lean |
| W0 | 0.5 | 7 | hunt number | +13.01 | not told apart | +12.50 | not told apart | 62 and 51 | no lean |
| L50a | 0.5 | 7 | hunt number | -9.29 | not told apart | +7.18 | not told apart | 32 and 55 | leans to the rise side |
| L50b | 0.2 | 7 | hunt number | +14.61 | not told apart | +29.63 | not told apart | 53 and 44 | no lean |
| L50b | 0.2 | 7 | clock | -13.00 | not told apart | +9.53 | not told apart | 67 and 57 | no lean |
| L50b | 0.5 | 7 | hunt number | +10.40 | not told apart | +17.35 | not told apart | 53 and 44 | no lean |
| L50b | 0.5 | 7 | clock | -0.81 | not told apart | +8.92 | not told apart | 67 and 57 | no lean |
| L75b | 0.5 | 7 | hunt number | +0.37 | not told apart | +2.68 | not told apart | 38 and 45 | no lean |
| W0 | 0.2 | 29 | hunt number | +22.49 | more | +4.92 | not told apart | 66 and 27 | leans to the fall side |

With W0 cues at 29 encounters, share 0.2, T-5754 had "more" for the hunt number (+22.49). On the silence side `Dg` is +4.92 and not told apart, and the null cell leans to the fall side, 66 falls to 27 rises.

**(c) What the rival would say about it.** It is the same guess the other way round: false alarms on the fall side give a looser cut where the silence lies, so the reference looks better than it is. The lean and the smaller difference fit that. It is one pair, it is not one of the 12, and the old `D` of +22.49 lies inside the new interval, −10.40 to +43.12. So this pair, too, has not been shown to differ from T-5754's reading.

## Explanations

**(c) Guesses. No count here isolates a cause.** A lean says that more false alarms lie on one side. A reference centred too low would do that. So would a band of another shape, or a few listeners with large and uneven offsets. The split does not tell them apart. For the two pairs that fail, the plan named one more rival: the matched reference may by chance have a loose cut on the fall side, which would show as more rises among its own null studies. The matched W1 cell has 43 falls and 40 rises, so the split at the nominal cut gives no sign of it.

Why `L50a` and `L75a` lean and `L50b` and `L75b` do not is open. The draws differ in which hunts are locked and in the study seeds. This run does not separate the two.

## Predictions one by one

The plan's rule: "In 1: one cell above 2%. In 2: one lean. In 3 and 4: another sign, side or number of leans than written, and each lean of the table is scored by itself. In 5 and 7: a word that is not the one written, or a `Dg` more than 30 away at share 0.2 and size 7, or more than 12 away elsewhere. In 6: another verdict, or a count of 12 that is more than 2 away from the one written."

The plan's predictions are split here into 54 rows, and some overlap. In the rows of the table of leans only the lean is scored. The sign is scored in the sentence on the clock. The plan set no rule for its column "The rival"; a row is right when the verdict is the same. Its reason in prediction 6 has no rule either; it is scored wrong because the rival explains pairs of the hunt number.

| In the plan | Subject | The plan's words | Printed | Verdict |
| --- | --- | --- | --- | --- |
| 1 | The silence side | In each of the 34 planted cells at most 2% of the studies with `t ≤ 5` are rises. | the largest share is 2 of 384, 0.52% | right |
| 2 | Matched, leans | leans in none of its 7 null cells. | 0 of 7 | right |
| 3 | Clock, more rises than falls | has more rises than falls in all 5 of its null cells. | 4 of 5 | wrong |
| 3 | Clock, leans to the rise side | It leans to the rise side in 3: `L50a`, `L75a` and W1. | 2 of 5: L50a at 7, L75a at 7 | wrong |
| 4 | Hunt number, leans to the rise side | leans to the rise side in none of its 6 null cells. | 2 of 6: L50a at 7, L75a at 7 | wrong |
| 4 | Hunt number, leans to the fall side | It leans to the fall side in 2, both with W0 cues | 1 of 6: W0 at 29 | wrong |
| 4 | W0, size 7, hunt number | table: rises and falls 44 and 69, lean fall | 51 and 62, no lean | wrong |
| 4 | L50a, size 7, hunt number | table: rises and falls 48 and 39, lean none | 55 and 32, leans to the rise side | wrong |
| 4 | L50b, size 7, hunt number | table: rises and falls 40 and 57, lean none | 44 and 53, no lean | right |
| 4 | L75a, size 7, hunt number | table: rises and falls 53 and 47, lean none | 62 and 38, leans to the rise side | wrong |
| 4 | L75b, size 7, hunt number | table: rises and falls 42 and 41, lean none | 45 and 38, no lean | right |
| 4 | W0, size 29, hunt number | table: rises and falls 27 and 66, lean fall | 27 and 66, leans to the fall side | right |
| 3 | L50a, size 7, clock | table: rises and falls 71 and 39, lean rise | 73 and 37, leans to the rise side | right |
| 3 | L50b, size 7, clock | table: rises and falls 63 and 61, lean none | 57 and 67, no lean | right |
| 3 | L75a, size 7, clock | table: rises and falls 80 and 49, lean rise | 77 and 52, leans to the rise side | right |
| 3 | L75b, size 7, clock | table: rises and falls 61 and 40, lean none (toss-up) | 55 and 46, no lean | right |
| 3 | W1, size 7, clock | table: rises and falls 85 and 59, lean rise | 77 and 67, no lean | wrong |
| 5 | Pair 1: L50a, 0.2, hunt number | table: -20 ± 48, not told apart | Dg +11.73, 31.73 from it (limit 30), not told apart | wrong |
| 5 | Pair 2: L50a, 0.2, clock | table: -10 ± 58, not told apart | Dg -9.27, 0.73 from it (limit 30), not told apart | right |
| 5 | Pair 3: L50a, 0.5, clock | table: -10 ± 21, not told apart | Dg -9.32, 0.68 from it (limit 12), not told apart | right |
| 5 | Pair 4: L75a, 0.2, hunt number | table: -48 ± 41, fewer | Dg -19.48, 28.52 from it (limit 30), not told apart | wrong |
| 5 | Pair 5: L75a, 0.2, clock | table: +4 ± 49, not told apart | Dg -22.57, 26.57 from it (limit 30), not told apart | right |
| 5 | Pair 6: L75a, 0.5, hunt number | table: -10 ± 12, not told apart | Dg -5.72, 4.28 from it (limit 12), not told apart | right |
| 5 | Pair 7: L75a, 0.5, clock | table: -9 ± 18, not told apart | Dg -15.60, 6.60 from it (limit 12), not told apart | right |
| 5 | Pair 8: L75b, 0.2, hunt number | table: -47 ± 41, fewer | Dg -28.50, 18.50 from it (limit 30), not told apart | wrong |
| 5 | Pair 9: L75b, 0.2, clock | table: -26 ± 44, not told apart | Dg -33.94, 7.94 from it (limit 30), not told apart | right |
| 5 | Pair 10: L75b, 0.5, clock | table: -7 ± 12, not told apart | Dg -9.64, 2.64 from it (limit 12), not told apart | right |
| 5 | Pair 11: W1, 0.2, clock | table: -32 ± 50, not told apart | Dg -59.52, 27.52 from it (limit 30), fewer | wrong |
| 5 | Pair 12: W1, 0.5, clock | table: -13 ± 11, fewer | Dg -18.78, 5.78 from it (limit 12), fewer | right |
| 5 | Pair 1: the rival | table: cannot be told | explains | wrong |
| 5 | Pair 2: the rival | table: explains | explains | right |
| 5 | Pair 3: the rival | table: explains | explains | right |
| 5 | Pair 4: the rival | table: fails | explains | wrong |
| 5 | Pair 5: the rival | table: explains | explains | right |
| 5 | Pair 6: the rival | table: cannot be told | explains | wrong |
| 5 | Pair 7: the rival | table: explains | explains | right |
| 5 | Pair 8: the rival | table: fails | cannot be told | wrong |
| 5 | Pair 9: the rival | table: cannot be told | cannot be told | right |
| 5 | Pair 10: the rival | table: cannot be told | cannot be told | right |
| 5 | Pair 11: the rival | table: explains | fails | wrong |
| 5 | Pair 12: the rival | table: fails | fails | right |
| 5 | The 12 half widths | the numbers after ± in the table | at most 5.0 from the printed half widths; the plan gives no distance at which this fails | cannot be told |
| 6 | The headline | The rival explains 5 of 12, fails in 3 and cannot be told in 4. It is **not the main story** and is not wrong as the main story either: **neither**. | 7, 2 and 3: neither; the largest distance is 2 (limit 2) | right |
| 6 | The reason, hunt number | The hunt number lies close to them, so its deficit needs another cause. | the rival explains 3 of its 4 pairs | wrong |
| 7 | W0 cues, hunt number | With W0 cues the lean of the hunt number helped it in T-5754, so its `Dg` lies below its `D` | Dg-D +7.94, -0.51, -17.57: below in 2 of 3 | wrong |
| 7 | W0, 0.2, size 7, hunt number | -74 ± 48 at share 0.2 and size 7 ("fewer", where `D` was not told apart) | Dg -20.33, 53.67 from it (limit 30), not told apart | wrong |
| 7 | W0, 0.5, size 7, hunt number | -19 ± 36 at share 0.5 (not told apart) | Dg +12.50, 31.50 from it (limit 12), not told apart | wrong |
| 7 | W0, 0.2, size 29, hunt number | 0 ± 16 at size 29 (not told apart, where `D` was "more") | Dg +4.92, 4.92 from it (limit 12), not told apart | right |
| 7 | L50a, 0.5, hunt number | one of "the other six": not told apart | Dg +7.18, not told apart | right |
| 7 | L50b, 0.2, hunt number | one of "the other six": not told apart | Dg +29.63, not told apart | right |
| 7 | L50b, 0.2, clock | one of "the other six": not told apart | Dg +9.53, not told apart | right |
| 7 | L50b, 0.5, hunt number | one of "the other six": not told apart | Dg +17.35, not told apart | right |
| 7 | L50b, 0.5, clock | one of "the other six": not told apart | Dg +8.92, not told apart | right |
| 7 | L75b, 0.5, hunt number | one of "the other six": not told apart | Dg +2.68, not told apart | right |

| In the plan | Rows | Right | Wrong | Cannot be told |
| --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 0 | 0 |
| 2 | 1 | 1 | 0 | 0 |
| 3 | 7 | 4 | 3 | 0 |
| 4 | 8 | 3 | 5 | 0 |
| 5 | 25 | 15 | 9 | 1 |
| 6 | 2 | 1 | 1 | 0 |
| 7 | 10 | 7 | 3 | 0 |
| all | 54 | 32 | 21 | 1 |

- **The leans of the hunt number.** The plan took the gap between the published mean scores of two worlds as the centre of a reference. By that arithmetic the hunt number should have split 48 to 39 in `L50a` and 53 to 47 in `L75a`. The run gave 55 to 32 and 62 to 38. The published means did not predict these leans.
- **W1 cues under the clock.** The same arithmetic gave 85 rises and 59 falls. The run gave 77 and 67.
- **The headline is right by its margin, not by its parts.** 5 of the 12 verdicts behind it are wrong.
- **The one that cannot be told.** The plan gave half widths for `Dg` and no distance at which they fail.

## What this shows and does not show

For an analyst: at 7 encounters in these made-up worlds, holding each reference to an equal false-alarm rate on the silence side leaves 2 of the 12 deficits told apart. So part of what T-5754 saw may come from counting both sides together. How much was not measured.

It does not show:

- that the references are equally able. `Dg` is below 0 in 11 of the 12 pairs, and some intervals reach below −60 studies of 1,000;
- that a shifted band is the cause in `L50a` and `L75a`. A lean is what the rival needs, and other causes give one too;
- on which side a real response lies. The silence side is known here because the program planted a silence;
- a procedure for a real pair. `G50` needs the null rate of a known made-up world and the matched reference, and an analyst has neither;
- what other lock draws would give. There were two for each level. #5737 has eight, and #5805 found at 29 encounters that the false-alarm count of either reference moves with the draw. Neither is on this branch;
- anything about 29 encounters beyond one pair with W0 cues, other responses than a silence, other shares than 0.2 and 0.5, or other records than this extract of 29 encounters;
- how often the interval covers the true value. That was not simulated;
- anything about whales.

## Counted once more

| What | Result |
| --- | --- |
| Check B, groups where only Rf differs | 20 of 20 |
| Check B, records compared | 1,204,000, 0 differ |
| Check P, two-sided steps equal to those of T-5754 | 70,000 of 70,000 |
| Check C, null counts of 2,000 at the nominal cut | 18 of 18 cells the same |
| Check C, found counts of 1,000 at the nominal cut | 34 of 34 cells the same |
| recount.txt, low and high | 52 of 52 cells the same |
| recount.txt, null cells | 18 of 18 the same |
| recount.txt, pairs | 21 of 21 the same |
| recount.txt, verdicts | 12 of 12 the same |
| recount.txt, headline | the same |

[`recount.py`](recount.py) is a second count by the supervisor, written from the plan and committed before the full command was run. It makes `low` and `high` of every study again, with its own draw of listeners and strangers and its own reference sets and counts. The random stream, the plant, the score of every second, the mean of a list and the table of planted seeds are those of the supervisor's second count of T-5741 ([`tag-ref-power/recount.py`](../tag-ref-power/recount.py)), which this one loads. So it is independent of `side.py`, `roc.py` and `power.py`, and not of that earlier second count: an error there would be in both second counts. From those it makes the splits, `G50`, `Dg`, the intervals, the 12 verdicts and the headline again. It takes the loaded tags, the stranger lists and the cue lists from the bench, so an error there would be in both. It does not count `G40` and `G60`. Its summary lines are: "recount of sides: 52 of 52 cells the same", "recount of null cells: 18 of 18 the same", "recount of pairs: 21 of 21 the same", "recount of verdicts: 12 of 12 the same".

[`table.py`](table.py) makes each split p, lean, tally, `G`, `Dg`, word and verdict and the headline of `side.txt` again from the printed counts, and stops if one does not follow. It cannot make the intervals again, or choose the two steps around a target. `recount.py` does both for `G50`.

## How to repeat it

No manual step. `test_side.py`, `side.py` and `recount.py` need numpy and scipy. `table.py` and `test_table.py` use the standard library only.

```sh
python3 -I experiments/tag-ref-side/test_side.py
python3 -I experiments/tag-ref-side/side.py --jobs 8
python3 -I -B experiments/tag-ref-side/recount.py experiments/tag-ref-side/sides.txt experiments/tag-ref-side/side.txt | diff experiments/tag-ref-side/recount.txt -
python3 -I experiments/tag-ref-side/test_table.py
python3 -I experiments/tag-ref-side/table.py
python3 -I experiments/tag-ref-side/table.py --check
```

`side.py` writes `checks.txt`, `side.txt` and `sides.txt`, and is written to give the same bytes for any number of processes. The one full run took about 11 minutes on 8 processes. `diff` should print nothing. `table.py` writes `tables.md`. `--check` writes nothing and returns an error if `tables.md` is not the print.

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256.

Parents: [T-5605](../../tools/tag-onset-bench.md), the bench and its planted silence; [T-5632](../tag-bench-runs/README.md), the nearer-side p and the null counts of W0 and W1; [T-5690](../tag-world-between/README.md), the worlds between; [T-5734](../tag-ref-mismatch/README.md), the null counts of the other references; [T-5741](../tag-ref-power/README.md), the planted groups; [T-5754](../tag-ref-roc/README.md), the equal false-alarm rate, its 21 pairs and the guess tested here.

Claude Code (Opus 5.6) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. The supervisor, Claude Code (Fable 5.2), wrote the briefs and the recount and ran the full command between the two sessions. The page was written from the outputs, and no study was run for it. No person recounted anything.

## Next steps

- The eight lock draws of #5737 at 7 encounters, so that a lean does not rest on two draws.
- A one-sided `Rf` as a comparison of its own on the bench, with its false-alarm count under each reference.
- The pairs that fail: what W1 cues lose under the clock reference, when the side of the false alarms does not explain it.
