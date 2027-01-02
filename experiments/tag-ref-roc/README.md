@lari4 · [#5754](https://github.com/DenisSergeevitch/whales2human/pull/5754) · T-5754 · 2 January 2027 · Exploratory · [Plan](plan.md) · [Program](roc.py) · [Tests](test_roc.py) · [Output](roc.txt) · [Checks](checks.txt) · [Kept p values](pvalues.txt) · [Table program](table.py) · [Table tests](test_table.py) · [Tables](tables.md) · [Recount program](recount.py) · [Recount](recount.txt)

# At an equal false-alarm rate, Rf with strangers placed by hunt number still finds fewer planted silences than the matched reference in three of four made-up worlds (these Norwegian tag records, 7 encounters, a silence after one cue in five)

[T-5741](../tag-ref-power/README.md) planted a silence in made-up studies and counted how often `Rf` finds it at p ≤ .05. With the strangers placed by hunt number it found fewer than with the strangers placed as the cues are (the matched reference) in three of four worlds. But the references also differ in how many studies they find when nothing is planted. So "fewer" could mean only "stricter". This page reads the same studies again, with every reference held to 100 finds in 2,000 null studies.

**(a) The plan's reading.** At 7 encounters, with a silence after one cue in five, the hunt-number reference finds 540.50 of 1,000 studies in `L50a` against 587.37 matched (difference −46.87, interval −86.00 to −3.01: fewer), 556.19 against 541.58 in `L50b` (+14.61, −19.02 to +52.84: not told apart), 591.00 against 652.33 in `L75a` (−61.33, −95.76 to −26.69: fewer) and 654.33 against 703.25 in `L75b` (−48.92, −85.98 to −15.11: fewer). At level 75 the reading is fewer; at level 50 the draws disagree. The clock reference gives the same four words, with differences of −94.54, −13.00, −65.98 and −56.67. At the nominal cut the clock had found more in `L75a` and was not told apart in `L75b`; both are now fewer. With a silence after half of the cues, hunt number is fewer only in `L75a` (−12.00) and the clock in all but `L50b`. With W0 cues, hunt number is not told apart at 7 encounters at either share, and finds more at 29 (962.67 against 940.18). With W1 cues the clock finds fewer at both shares.

**Wrong predictions.** 6 of 50 rows were wrong, 42 right, and 2 cannot be told. At share 0.5, hunt number in `L75a` was predicted not told apart and is fewer, and the clock in `L75a` lost 30.90, not about 20. With W0 cues at share 0.5 the plan said the "more" of T-5741 would be lost to a wider interval and not to a smaller difference; the difference fell from +26 to +13.01. `F100` of the clock in `L50a` and of hunt number in `L75b` were more than 20 off, and one interval was wider than predicted. Three right rows were close to the plan's limit. In ten pairs published counts had fixed the sign of the difference before the run, and in one of them `F100` itself, so those are not predictions that came true.

**Limits.** "Fewer at an equal false-alarm rate" does not say why. The p is two-sided and the planted silence is a fall. A reference whose chance scores are centred low spends its false alarms on rises, where no silence lies. No program keeps the side, so this rival stays open. The equal-rate share, `F100`, compares references on the bench and is not a procedure: an analyst with a real pair knows neither the null rate of their reference nor the matched reference. The unit is the made-up study, and all studies draw from the same 29 encounters. The program plants the silence, so nothing here says whether whales fall silent. This is a check of methods. It cannot move the progress bar, and no row of the discovery table changes.

## Key

- **`Rf`**: for each encounter it draws a stranger from that listener's own list and scores the stranger's cues on the listener's record. 200 such chance sets are the comparison. [The bench](../../tools/tag-onset-bench.md) defines it. The p is the nearer-side p of [T-5632](../tag-bench-runs/README.md).
- **W0**: a stranger's buzz is placed by the UTC time of day. **W1**: it is placed at the same fraction of the listener's hunt with the same number.
- **`Lq`**: a share q/100 of the stranger's hunts is placed as in W1 and the rest as in W0 ([T-5690](../tag-world-between/README.md)). `L50` and `L75` are the **levels** 50 and 75.
- **A draw**, `a` or `b`: one random choice of which hunts are locked.
- **Cue world**: how the cues are placed. **Reference**: how the strangers of `Rf` are placed. **Matched**: as the cues are. **Hunt number**: W1. **Clock**: W0.
- **The planted silence**: each cue is kept with probability `share`, and a kept cue deletes every buzz start of the listener in the next 120 s. Share 0.2 is one cue in five.
- **Null study**: a made-up study with nothing planted.
- **The step `t`**: p lies on a grid, p = 2t/201 for steps 1 to 100, and step 101 is p = 1. The nominal cut p ≤ .05 is step 5.
- **`a`** and **`f`**: null studies of 2,000 and planted studies of 1,000 with a p at or below a step.
- **`F100`**: the planted studies found, of 1,000, when the cut is set so that 100 of 2,000 null studies are found. It is read between two steps, so it is mostly not a whole number. Where a step has exactly 100 null studies it is the found count at that step: 591.00 for hunt number in `L75a` at share 0.2 and 959.00 at share 0.5 are such counts, at the nominal cut itself. It compares references on the bench and is not a procedure for a real pair.
- **`D`**: `F100` of a reference minus `F100` of the matched one.
- **The interval**: the 2.5th to the 97.5th percentile of `D` over 2,000 resamples of the null and the planted studies.

## What was run

13 planted groups: six cue worlds (W0, `L50a`, `L50b`, `L75a`, `L75b`, W1) at 7 encounters with shares 0.2 and 0.5, and W0 cues at 29 encounters with share 0.2. A group is 1,000 made-up studies on the seeds of T-5741, each read under two or three references. Beside them are 7 null groups of 2,000 studies on the published seeds of T-5632 and T-5690. No study seed is new. So this is a second reading of studies that were run before, not an independent check of T-5741.

What is new is that the p of `Rf` is kept for every study, under every reference, in [`pvalues.txt`](pvalues.txt).

Check B asks, in every group, that nothing but the two p values of `Rf` changes between the references. Check N asks the kept null p values for the published null counts at p ≤ .05. Check P asks the kept planted p values for the published found counts of T-5741. All passed.

This work sits on three open pull requests, in this order: [#5741](https://github.com/DenisSergeevitch/whales2human/pull/5741), [#5734](https://github.com/DenisSergeevitch/whales2human/pull/5734) and [#5690](https://github.com/DenisSergeevitch/whales2human/pull/5690). The method, with every constant, is in [the plan](plan.md).

## The reading rule

The plan's words for the cut: "The **lower cut** is the largest step `c` with `a(c) ≤ A`. The **upper cut** is the next step, `c + 1`." `A` is 100. `F100` lies on the straight line between the two, where the null count is 100. In the plan's words it is the found share "of a test that always uses the lower cut and uses the upper cut with probability `w`". Nobody can run that test on a real pair, because `w` comes from null studies of a known made-up world.

#5645 used another rule, an "honest cut": the largest null p that finds at most 5% of the null studies. Two references cut that way can sit at different null rates, because the grid is coarse. That is why this plan reads between the steps.

The plan's words for `D`: "`fewer at an equal false-alarm rate` when the upper end is below 0. `more at an equal false-alarm rate` when the lower end is above 0. Otherwise `not told apart`, also when an end is exactly 0. "Not told apart" does not say that the two are equal."

For a level: "the word is stated only when both draws have the same word. Otherwise the draws disagree and nothing is said about the level."

The interval treats the null and the planted studies as samples of one made-up world on one extract. It carries the noise of the null counts. It does not cover other lock draws, other extracts, other whales or real pairs. Its coverage was not tested by simulation.

## The headline: 7 encounters, one cue in five

**(a) The plan's reading.** Hunt number is fewer in `L50a`, `L75a` and `L75b`, and not told apart in `L50b`. The interval of `L50a` ends at −3.01, close to 0. The sign in `L75a` was fixed by published counts before the run, on the plan's condition that some null study sits at step 6. It held: the null count goes from 100 at step 5 to 123 at step 6.

| Cue world | Share | Size | Reference | F100 | F100 matched | D | 95% interval | Word | At the nominal cut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | 0.2 | 7 | hunt number | 540.50 | 587.37 | -46.87 | -86.00 to -3.01 | fewer at an equal false-alarm rate | 508 against 573, fewer |
| L50b | 0.2 | 7 | hunt number | 556.19 | 541.58 | +14.61 | -19.02 to +52.84 | not told apart | 550 against 561, not told apart |
| L75a | 0.2 | 7 | hunt number | 591.00 | 652.33 | -61.33 | -95.76 to -26.69 | fewer at an equal false-alarm rate | 591 against 621, fewer |
| L75b | 0.2 | 7 | hunt number | 654.33 | 703.25 | -48.92 | -85.98 to -15.11 | fewer at an equal false-alarm rate | 603 against 671, fewer |

The plan also said what would end the plain reading of T-5741: no difference told apart in these three worlds, and `D` nearer to 0. "If it stays below 0, strictness does not explain it in these worlds." It stays below 0 in all three. In `L50a` and `L75b` it is nearer to 0 than the nominal difference, in `L75a` further away. So in three of the four worlds the loss seen at the nominal cut is not only strictness, by this reading.

## The points behind the headline

Each `F100` comes from two steps of a coarse grid. One step is about 20 null studies of 2,000. This table gives the two steps for each reference.

| Cue world | Reference | Lower step | a | f | Upper step | a | f | w | F100 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | matched | 5 | 93 | 573 | 6 | 112 | 612 | 0.3684 | 587.37 |
| L50a | hunt number | 5 | 87 | 508 | 6 | 101 | 543 | 0.9286 | 540.50 |
| L50a | clock | 4 | 98 | 485 | 5 | 110 | 532 | 0.1667 | 492.83 |
| L50b | matched | 4 | 90 | 520 | 5 | 109 | 561 | 0.5263 | 541.58 |
| L50b | hunt number | 5 | 97 | 550 | 6 | 113 | 583 | 0.1875 | 556.19 |
| L50b | clock | 3 | 78 | 480 | 4 | 102 | 533 | 0.9167 | 528.58 |
| L75a | matched | 5 | 86 | 621 | 6 | 107 | 668 | 0.6667 | 652.33 |
| L75a | hunt number | 5 | 100 | 591 | 6 | 123 | 637 | 0.0000 | 591.00 |
| L75a | clock | 3 | 87 | 561 | 4 | 107 | 600 | 0.6500 | 586.35 |
| L75b | matched | 6 | 97 | 701 | 7 | 117 | 716 | 0.1500 | 703.25 |
| L75b | hunt number | 6 | 94 | 645 | 7 | 112 | 673 | 0.3333 | 654.33 |
| L75b | clock | 4 | 75 | 611 | 5 | 101 | 648 | 0.9615 | 646.58 |

These are the printed points with 40 to 200 null studies. "Not printed" means that the null count lies outside that range.

`L50a`:

| Step t | p | a matched | f matched | a hunt number | f hunt number | a clock | f clock |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 0.019900 | 41 | 394 | not printed | not printed | 51 | 372 |
| 3 | 0.029851 | 56 | 472 | 55 | 397 | 76 | 441 |
| 4 | 0.039801 | 76 | 525 | 73 | 467 | 98 | 485 |
| 5 | 0.049751 | 93 | 573 | 87 | 508 | 110 | 532 |
| 6 | 0.059701 | 112 | 612 | 101 | 543 | 133 | 564 |
| 7 | 0.069652 | 136 | 650 | 117 | 580 | 149 | 592 |
| 8 | 0.079602 | 154 | 671 | 133 | 606 | 165 | 628 |
| 9 | 0.089552 | 171 | 691 | 155 | 633 | 192 | 651 |
| 10 | 0.099502 | 187 | 709 | 170 | 668 | not printed | not printed |
| 11 | 0.109453 | not printed | not printed | 188 | 690 | not printed | not printed |

`L50b`:

| Step t | p | a matched | f matched | a hunt number | f hunt number | a clock | f clock |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 0.019900 | 45 | 369 | 40 | 370 | 55 | 412 |
| 3 | 0.029851 | 67 | 453 | 58 | 444 | 78 | 480 |
| 4 | 0.039801 | 90 | 520 | 73 | 506 | 102 | 533 |
| 5 | 0.049751 | 109 | 561 | 97 | 550 | 124 | 577 |
| 6 | 0.059701 | 133 | 596 | 113 | 583 | 144 | 611 |
| 7 | 0.069652 | 146 | 617 | 136 | 613 | 165 | 648 |
| 8 | 0.079602 | 163 | 643 | 156 | 636 | 178 | 679 |
| 9 | 0.089552 | 183 | 658 | 178 | 657 | not printed | not printed |
| 10 | 0.099502 | not printed | not printed | 195 | 685 | not printed | not printed |

`L75a`:

| Step t | p | a matched | f matched | a hunt number | f hunt number | a clock | f clock |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 0.019900 | not printed | not printed | not printed | not printed | 58 | 484 |
| 3 | 0.029851 | 54 | 529 | 64 | 498 | 87 | 561 |
| 4 | 0.039801 | 70 | 582 | 79 | 551 | 107 | 600 |
| 5 | 0.049751 | 86 | 621 | 100 | 591 | 129 | 649 |
| 6 | 0.059701 | 107 | 668 | 123 | 637 | 144 | 677 |
| 7 | 0.069652 | 127 | 698 | 145 | 667 | 165 | 700 |
| 8 | 0.079602 | 150 | 714 | 162 | 694 | 195 | 720 |
| 9 | 0.089552 | 167 | 731 | 176 | 710 | not printed | not printed |
| 10 | 0.099502 | 188 | 750 | 188 | 730 | not printed | not printed |

`L75b`:

| Step t | p | a matched | f matched | a hunt number | f hunt number | a clock | f clock |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 0.029851 | 52 | 574 | 51 | 502 | 58 | 555 |
| 4 | 0.039801 | 71 | 627 | 71 | 555 | 75 | 611 |
| 5 | 0.049751 | 85 | 671 | 83 | 603 | 101 | 648 |
| 6 | 0.059701 | 97 | 701 | 94 | 645 | 124 | 674 |
| 7 | 0.069652 | 117 | 716 | 112 | 673 | 146 | 702 |
| 8 | 0.079602 | 139 | 735 | 130 | 705 | 172 | 727 |
| 9 | 0.089552 | 147 | 755 | 143 | 727 | not printed | not printed |
| 10 | 0.099502 | 161 | 770 | 160 | 746 | not printed | not printed |
| 11 | 0.109453 | 186 | 781 | 172 | 766 | not printed | not printed |
| 12 | 0.119403 | not printed | not printed | 191 | 781 | not printed | not printed |

## The clock reference

**(a) The plan's reading.** At share 0.2 the clock is fewer in `L50a`, `L75a` and `L75b`, and not told apart in `L50b`. Two of these words differ from the nominal ones. In `L75a` the nominal word was more: at step 5 the clock found 649 planted studies against 621, but also 129 null studies against 86. In `L75b` the nominal word was not told apart, with 101 null studies against 85. The signs in `L50a` and `L75b` were fixed by published counts before the run.

| Cue world | Share | Size | Reference | F100 | F100 matched | D | 95% interval | Word | At the nominal cut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | 0.2 | 7 | clock | 492.83 | 587.37 | -94.54 | -137.41 to -37.61 | fewer at an equal false-alarm rate | 532 against 573, fewer |
| L50b | 0.2 | 7 | clock | 528.58 | 541.58 | -13.00 | -55.34 to +29.59 | not told apart | 577 against 561, not told apart |
| L75a | 0.2 | 7 | clock | 586.35 | 652.33 | -65.98 | -103.65 to -23.46 | fewer at an equal false-alarm rate | 649 against 621, more |
| L75b | 0.2 | 7 | clock | 646.58 | 703.25 | -56.67 | -86.48 to -18.71 | fewer at an equal false-alarm rate | 648 against 671, not told apart |

## Share 0.5

**(a) The plan's reading.** With a silence after half of the cues, hunt number is fewer in `L75a` and not told apart in the other three worlds. The clock is fewer in `L50a`, `L75a` and `L75b`. Every `F100` here is above 919 of 1,000, so there is little room for a difference to show.

| Cue world | Share | Size | Reference | F100 | F100 matched | D | 95% interval | Word | At the nominal cut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L50a | 0.5 | 7 | hunt number | 946.29 | 955.58 | -9.29 | -25.23 to +5.89 | not told apart | 937 against 953, fewer |
| L50b | 0.5 | 7 | hunt number | 940.88 | 930.47 | +10.40 | -4.79 to +27.12 | not told apart | 939 against 939, not told apart |
| L75a | 0.5 | 7 | hunt number | 959.00 | 971.00 | -12.00 | -25.34 to -3.20 | fewer at an equal false-alarm rate | 959 against 965, not told apart |
| L75b | 0.5 | 7 | hunt number | 978.67 | 978.30 | +0.37 | -8.79 to +7.88 | not told apart | 969 against 973, not told apart |
| L50a | 0.5 | 7 | clock | 919.33 | 955.58 | -36.25 | -54.72 to -15.91 | fewer at an equal false-alarm rate | 931 against 953, fewer |
| L50b | 0.5 | 7 | clock | 929.67 | 930.47 | -0.81 | -17.37 to +17.36 | not told apart | 945 against 939, not told apart |
| L75a | 0.5 | 7 | clock | 940.10 | 971.00 | -30.90 | -47.89 to -13.34 | fewer at an equal false-alarm rate | 960 against 965, not told apart |
| L75b | 0.5 | 7 | clock | 963.54 | 978.30 | -14.76 | -26.00 to -4.28 | fewer at an equal false-alarm rate | 964 against 973, not told apart |

## The two ends: W0 and W1 cues

**(a) The plan's reading.** With W0 cues the clock is the matched reference and hunt number is the wrong one. At 7 encounters the two are not told apart at either share. At 29 encounters and share 0.2 hunt number is more, so "fewer" is not the rule in every cue world. With W1 cues hunt number is the matched reference and the clock is the wrong one. The clock is fewer at both shares.

| Cue world | Share | Size | Reference | F100 | F100 matched | D | 95% interval | Word | At the nominal cut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 0.2 | 7 | hunt number | 340.47 | 368.74 | -28.27 | -70.14 to +7.08 | not told apart | 361 against 384, not told apart |
| W0 | 0.5 | 7 | hunt number | 843.79 | 830.78 | +13.01 | -17.88 to +43.03 | not told apart | 865 against 839, more |
| W1 | 0.2 | 7 | clock | 637.92 | 706.48 | -68.55 | -109.50 to -29.21 | fewer at an equal false-alarm rate | 699 against 683, not told apart |
| W1 | 0.5 | 7 | clock | 975.42 | 994.81 | -19.39 | -31.60 to -9.14 | fewer at an equal false-alarm rate | 987 against 994, not told apart |
| W0 | 0.2 | 29 | hunt number | 962.67 | 940.18 | +22.49 | +9.61 to +37.83 | more at an equal false-alarm rate | 958 against 944, more |

## Nominal against equal rate

T-5741 read p ≤ .05 as it stands and said so: "The shares are nominal, at p ≤ .05, and no cut was matched between the references" ([its page](../tag-ref-power/README.md), line 11). The two readings answer different questions. The null counts below are those at step 5, the nominal cut.

| Cue world | Share | Size | Reference | Null at step 5 | Null, matched | Nominal difference | Nominal word | D | 95% interval | Word | D from the nominal difference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 0.2 | 7 | hunt number | 113 | 109 | -23 | not told apart | -28.27 | -70.14 to +7.08 | not told apart | away from 0 |
| W0 | 0.5 | 7 | hunt number | 113 | 109 | +26 | more | +13.01 | -17.88 to +43.03 | not told apart | towards 0 |
| L50a | 0.2 | 7 | hunt number | 87 | 93 | -65 | fewer | -46.87 | -86.00 to -3.01 | fewer at an equal false-alarm rate | towards 0 |
| L50a | 0.5 | 7 | hunt number | 87 | 93 | -16 | fewer | -9.29 | -25.23 to +5.89 | not told apart | towards 0 |
| L50b | 0.2 | 7 | hunt number | 97 | 109 | -11 | not told apart | +14.61 | -19.02 to +52.84 | not told apart | changes sign |
| L50b | 0.5 | 7 | hunt number | 97 | 109 | +0 | not told apart | +10.40 | -4.79 to +27.12 | not told apart | away from 0 |
| L75a | 0.2 | 7 | hunt number | 100 | 86 | -30 | fewer | -61.33 | -95.76 to -26.69 | fewer at an equal false-alarm rate | away from 0 |
| L75a | 0.5 | 7 | hunt number | 100 | 86 | -6 | not told apart | -12.00 | -25.34 to -3.20 | fewer at an equal false-alarm rate | away from 0 |
| L75b | 0.2 | 7 | hunt number | 83 | 85 | -68 | fewer | -48.92 | -85.98 to -15.11 | fewer at an equal false-alarm rate | towards 0 |
| L75b | 0.5 | 7 | hunt number | 83 | 85 | -4 | not told apart | +0.37 | -8.79 to +7.88 | not told apart | changes sign |
| W0 | 0.2 | 29 | hunt number | 93 | 105 | +14 | more | +22.49 | +9.61 to +37.83 | more at an equal false-alarm rate | away from 0 |
| L50a | 0.2 | 7 | clock | 110 | 93 | -41 | fewer | -94.54 | -137.41 to -37.61 | fewer at an equal false-alarm rate | away from 0 |
| L50a | 0.5 | 7 | clock | 110 | 93 | -22 | fewer | -36.25 | -54.72 to -15.91 | fewer at an equal false-alarm rate | away from 0 |
| L50b | 0.2 | 7 | clock | 124 | 109 | +16 | not told apart | -13.00 | -55.34 to +29.59 | not told apart | changes sign |
| L50b | 0.5 | 7 | clock | 124 | 109 | +6 | not told apart | -0.81 | -17.37 to +17.36 | not told apart | changes sign |
| L75a | 0.2 | 7 | clock | 129 | 86 | +28 | more | -65.98 | -103.65 to -23.46 | fewer at an equal false-alarm rate | changes sign |
| L75a | 0.5 | 7 | clock | 129 | 86 | -5 | not told apart | -30.90 | -47.89 to -13.34 | fewer at an equal false-alarm rate | away from 0 |
| L75b | 0.2 | 7 | clock | 101 | 85 | -23 | not told apart | -56.67 | -86.48 to -18.71 | fewer at an equal false-alarm rate | away from 0 |
| L75b | 0.5 | 7 | clock | 101 | 85 | -9 | not told apart | -14.76 | -26.00 to -4.28 | fewer at an equal false-alarm rate | away from 0 |
| W1 | 0.2 | 7 | clock | 144 | 83 | +16 | not told apart | -68.55 | -109.50 to -29.21 | fewer at an equal false-alarm rate | changes sign |
| W1 | 0.5 | 7 | clock | 144 | 83 | -7 | not told apart | -19.39 | -31.60 to -9.14 | fewer at an equal false-alarm rate | away from 0 |

**(a) The plan's reading.** The word changes in nine pairs.

| Cue world | Share | Size | Reference | Null at step 5 | Null, matched | Nominal difference | Nominal word | D | 95% interval | Word | D from the nominal difference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 0.5 | 7 | hunt number | 113 | 109 | +26 | more | +13.01 | -17.88 to +43.03 | not told apart | towards 0 |
| L50a | 0.5 | 7 | hunt number | 87 | 93 | -16 | fewer | -9.29 | -25.23 to +5.89 | not told apart | towards 0 |
| L75a | 0.5 | 7 | hunt number | 100 | 86 | -6 | not told apart | -12.00 | -25.34 to -3.20 | fewer at an equal false-alarm rate | away from 0 |
| L75a | 0.2 | 7 | clock | 129 | 86 | +28 | more | -65.98 | -103.65 to -23.46 | fewer at an equal false-alarm rate | changes sign |
| L75a | 0.5 | 7 | clock | 129 | 86 | -5 | not told apart | -30.90 | -47.89 to -13.34 | fewer at an equal false-alarm rate | away from 0 |
| L75b | 0.2 | 7 | clock | 101 | 85 | -23 | not told apart | -56.67 | -86.48 to -18.71 | fewer at an equal false-alarm rate | away from 0 |
| L75b | 0.5 | 7 | clock | 101 | 85 | -9 | not told apart | -14.76 | -26.00 to -4.28 | fewer at an equal false-alarm rate | away from 0 |
| W1 | 0.2 | 7 | clock | 144 | 83 | +16 | not told apart | -68.55 | -109.50 to -29.21 | fewer at an equal false-alarm rate | changes sign |
| W1 | 0.5 | 7 | clock | 144 | 83 | -7 | not told apart | -19.39 | -31.60 to -9.14 | fewer at an equal false-alarm rate | away from 0 |

- **Two words are lost.** W0 cues with hunt number at share 0.5 go from more to not told apart, with 113 null studies against 109. `L50a` with hunt number at share 0.5 goes from fewer to not told apart, with 87 against 93. The plan named a rival here: a word can go only because this interval also carries the noise of the nulls. "A "fewer" that becomes "not told apart" is a sign of strictness only if `D` itself moves towards 0." In both pairs `D` moved towards 0. So in no pair is the wider interval the only change. But both intervals still hold the nominal difference, so the run does not separate the two causes.
- **Six pairs go from not told apart to fewer**, and one goes from more to fewer. In all seven the reference had found more null studies than the matched one at the nominal cut: 100 against 86 for hunt number in `L75a`, and for the clock 129 against 86 in `L75a`, 101 against 85 in `L75b` and 144 against 83 with W1 cues.

13 of the 21 pairs are told apart: 12 fewer and 1 more. About 1 of 21 would be told apart by chance if no reference mattered. Pairs of one cue world share their studies, so these are not 21 separate tests.

## At 80 and 120 null studies

**(a) The plan's sensitivity. It decides nothing.** The sign of `D` is the same at 80, 100 and 120 in every pair that is told apart. It changes in three pairs, all not told apart. The size moves with the target: in `L75b` with hunt number at share 0.2 it is −64.29, −48.92 and −31.37. No interval was made at 80 or 120.

| Cue world | Share | Size | Reference | D at 80 | D at 100 | D at 120 | Same sign | Word at 100 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W0 | 0.2 | 7 | hunt number | -40.19 | -28.27 | -20.63 | yes | not told apart |
| W0 | 0.5 | 7 | hunt number | -0.34 | +13.01 | +24.79 | no | not told apart |
| L50a | 0.2 | 7 | hunt number | -48.79 | -46.87 | -39.79 | yes | fewer at an equal false-alarm rate |
| L50a | 0.5 | 7 | hunt number | -13.50 | -9.29 | -4.35 | yes | not told apart |
| L50b | 0.2 | 7 | hunt number | +27.96 | +14.61 | +15.09 | yes | not told apart |
| L50b | 0.5 | 7 | hunt number | +15.36 | +10.40 | +6.78 | yes | not told apart |
| L75a | 0.2 | 7 | hunt number | -53.47 | -61.33 | -56.50 | yes | fewer at an equal false-alarm rate |
| L75a | 0.5 | 7 | hunt number | -18.99 | -12.00 | -12.16 | yes | fewer at an equal false-alarm rate |
| L75b | 0.2 | 7 | hunt number | -64.29 | -48.92 | -31.37 | yes | fewer at an equal false-alarm rate |
| L75b | 0.5 | 7 | hunt number | -3.86 | +0.37 | +1.37 | no | not told apart |
| W0 | 0.2 | 29 | hunt number | +29.48 | +22.49 | +19.05 | yes | more at an equal false-alarm rate |
| L50a | 0.2 | 7 | clock | -87.29 | -94.54 | -78.75 | yes | fewer at an equal false-alarm rate |
| L50a | 0.5 | 7 | clock | -36.91 | -36.25 | -26.45 | yes | fewer at an equal false-alarm rate |
| L50b | 0.2 | 7 | clock | -6.45 | -13.00 | -8.04 | yes | not told apart |
| L50b | 0.5 | 7 | clock | +4.03 | -0.81 | -2.50 | no | not told apart |
| L75a | 0.2 | 7 | clock | -63.96 | -65.98 | -58.55 | yes | fewer at an equal false-alarm rate |
| L75a | 0.5 | 7 | clock | -38.99 | -30.90 | -23.39 | yes | fewer at an equal false-alarm rate |
| L75b | 0.2 | 7 | clock | -37.17 | -56.67 | -49.11 | yes | fewer at an equal false-alarm rate |
| L75b | 0.5 | 7 | clock | -16.55 | -14.76 | -10.63 | yes | fewer at an equal false-alarm rate |
| W1 | 0.2 | 7 | clock | -87.24 | -68.55 | -65.36 | yes | fewer at an equal false-alarm rate |
| W1 | 0.5 | 7 | clock | -27.54 | -19.39 | -15.02 | yes | fewer at an equal false-alarm rate |

## The two draws

**(a) The plan's reading.** At share 0.2, level 50 has two different words for both references, and level 75 has the same word in both draws, fewer, for both references. At share 0.5 hunt number is not told apart at level 50 and the draws disagree at level 75. For the clock the draws disagree at level 50 and both say fewer at level 75.

| Level | Share | Reference | Draw a | Draw b | Reading |
| --- | --- | --- | --- | --- | --- |
| 50 | 0.2 | hunt number | fewer at an equal false-alarm rate | not told apart | the draws disagree |
| 75 | 0.2 | hunt number | fewer at an equal false-alarm rate | fewer at an equal false-alarm rate | fewer at an equal false-alarm rate |
| 50 | 0.2 | clock | fewer at an equal false-alarm rate | not told apart | the draws disagree |
| 75 | 0.2 | clock | fewer at an equal false-alarm rate | fewer at an equal false-alarm rate | fewer at an equal false-alarm rate |
| 50 | 0.5 | hunt number | not told apart | not told apart | not told apart |
| 75 | 0.5 | hunt number | fewer at an equal false-alarm rate | not told apart | the draws disagree |
| 50 | 0.5 | clock | fewer at an equal false-alarm rate | not told apart | the draws disagree |
| 75 | 0.5 | clock | fewer at an equal false-alarm rate | fewer at an equal false-alarm rate | fewer at an equal false-alarm rate |

Draw `a` and draw `b` differ in which hunts are locked and in their seeds, both together. This run cannot say which of the two makes the words differ. "The draws disagree" is the plan's phrase for two different words. It is not a finding about the locks.

## Read after the results

**(b) Not in the plan.** The next three tables were chosen after the counts were seen.

The hunt-number reference has the same number of "fewer" under both readings, 4 of 11. The clock goes from 2 to 8 of 10.

| Reference | Reading | fewer | more | told apart | not told apart | Pairs |
| --- | --- | --- | --- | --- | --- | --- |
| hunt number | nominal cut | 4 | 2 | 6 | 5 | 11 |
| hunt number | equal rate | 4 | 1 | 5 | 6 | 11 |
| clock | nominal cut | 2 | 1 | 3 | 7 | 10 |
| clock | equal rate | 8 | 0 | 8 | 2 | 10 |
| both | nominal cut | 6 | 3 | 9 | 12 | 21 |
| both | equal rate | 12 | 1 | 13 | 8 | 21 |

Where a reference found more null studies than the matched one at step 5, `D` lies below the nominal difference, and where it found fewer, `D` lies above it, in all 21 pairs. That is the direction expected from moving a cut. It says nothing about why a difference remains.

| Reference | Null count at step 5 against the matched one | Pairs | D below the nominal difference | D above it |
| --- | --- | --- | --- | --- |
| hunt number | above | 4 | 4 | 0 |
| hunt number | below | 7 | 0 | 7 |
| clock | above | 10 | 10 | 0 |
| clock | below | 0 | 0 | 0 |

The rival in the limits needs a reference whose chance scores are centred below the cue world's own mean. T-5734 published the mean score of a cue list in each world with nothing planted, and the plan copied it. This table puts those means beside the sign of `D`.

| Cue world | Reference | Mean score, cue world | Mean score, reference | The reference lies | D (share, size) | D below 0 where the reference lies below, above 0 where above |
| --- | --- | --- | --- | --- | --- | --- |
| W0 | hunt number | −0.000155 | +0.002772 | above | -28.27 (0.2, 7), +13.01 (0.5, 7), +22.49 (0.2, 29) | 2 of 3 |
| L50a | hunt number | +0.004220 | +0.002772 | below | -46.87 (0.2, 7), -9.29 (0.5, 7) | 2 of 2 |
| L50b | hunt number | +0.000206 | +0.002772 | above | +14.61 (0.2, 7), +10.40 (0.5, 7) | 2 of 2 |
| L75a | hunt number | +0.003675 | +0.002772 | below | -61.33 (0.2, 7), -12.00 (0.5, 7) | 2 of 2 |
| L75b | hunt number | +0.002966 | +0.002772 | below | -48.92 (0.2, 7), +0.37 (0.5, 7) | 1 of 2 |
| L50a | clock | +0.004220 | −0.000155 | below | -94.54 (0.2, 7), -36.25 (0.5, 7) | 2 of 2 |
| L50b | clock | +0.000206 | −0.000155 | below | -13.00 (0.2, 7), -0.81 (0.5, 7) | 2 of 2 |
| L75a | clock | +0.003675 | −0.000155 | below | -65.98 (0.2, 7), -30.90 (0.5, 7) | 2 of 2 |
| L75b | clock | +0.002966 | −0.000155 | below | -56.67 (0.2, 7), -14.76 (0.5, 7) | 2 of 2 |
| W1 | clock | +0.002772 | −0.000155 | below | -68.55 (0.2, 7), -19.39 (0.5, 7) | 2 of 2 |
| all | both | - | - | - | - | 19 of 21 |

The signs fit in 19 of 21 pairs, and the two misses are pairs that are not told apart. So the published means do not speak against the rival. This is weak evidence for it: the means are averages over the listeners, they were not made from these studies, the pairs share studies, and the table does not say whether gaps this small are large enough to make the differences.

## Explanations

**(c) Guesses. No count here isolates a cause.** A shifted band could do it, as above: a reference centred low finds rises among the null studies, and holding it to 100 null studies then leaves a stricter cut on the side of a fall. A band that is only wider cannot: T-5741's plan reasoned that hunt-number strangers spread most, so a silence has to be larger to fall outside them, but that is strictness, and holding every reference to 100 null studies moves the cut back. In the test where one reference is the other made stricter by one step on every study, `D` is exactly 0. What a width could still do is differ from study to study: a reference whose chance scores follow the study's own listeners less closely than the matched ones do would set a cut that fits some studies and not others, and lose finds at the same overall rate. Nothing here counts that. Both guesses can hold at once. One remark of the plan points the other way. It said that if the clock's extra false alarms are mostly rises, `D` of the clock lies nearer 0 than its arithmetic. At share 0.2, `D` lies further from 0 than the arithmetic in all four worlds between. That arithmetic is rough, and the side of a study was not kept, so this does not settle the side either.

## Predictions one by one

The plan's rule: "In 1, 2, 5 and 6: a word that is not the one written, or, at share 0.2, a `D` more than 25 away from the one written, or, at share 0.5, more than 10 away. In 3: a level line that is not the one written. In 4: a word other than "more", or a `D` outside +10 to +30. In 7: a word that is not the one written, or a `D` more than 10 away. In 8: one value at 0 or above. An `F100` in the headline table fails when it is more than 20 away. A half width (half the length of the interval) at the headline fails outside 25 to 45."

The plan's eight numbered predictions and its headline table are split here into 50 rows. Some overlap. "Table" rows are the `F100` of the headline table, and "width" rows are the half widths.

| In the plan | Subject | The plan's words | Printed | Sign of D fixed before the run | Verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | L50a, hunt number, share 0.2 | table: −55 ± 35, fewer | D -46.87, 8.13 from it, fewer at an equal false-alarm rate | no | right |
| 1 | L50b, hunt number, share 0.2 | table: +9 ± 33, not told apart | D +14.61, 5.61 from it, not told apart | no | right |
| 1 | L75a, hunt number, share 0.2 | table: −53 ± 31, fewer | D -61.33, 8.33 from it, fewer at an equal false-alarm rate | yes | right |
| 1 | L75b, hunt number, share 0.2 | table: −63 ± 31, fewer | D -48.92, 14.08 from it, fewer at an equal false-alarm rate | no | right |
| 1 | L50a, L75a and L75b, hunt number | All three "fewer" of T-5741 survive. | 3 of 3 are fewer | 1 of 3 | right |
| 1 | What the null counts are worth | the null counts of the two references differ by 6, 14 and 2 of 2,000, which is worth 10, 23 and 3 planted studies | D minus the nominal difference: +18.13, -31.33, +19.08; the plan gives no distance at which this fails | - | cannot be told |
| 2 | L50a, clock, share 0.2 | table: −70 ± 39, fewer | D -94.54, 24.54 from it, fewer at an equal false-alarm rate | yes | right |
| 2 | L50b, clock, share 0.2 | table: −9 ± 38, not told apart | D -13.00, 4.00 from it, not told apart | no | right |
| 2 | L75a, clock, share 0.2 | table: −41 ± 37, fewer, barely | D -65.98, 24.98 from it, fewer at an equal false-alarm rate | no | right |
| 2 | L75b, clock, share 0.2 | table: −48 ± 37, fewer | D -56.67, 8.67 from it, fewer at an equal false-alarm rate | yes | right |
| 2 | L75a, clock, the change of word | "More" in `L75a` turns into "fewer" | more at the nominal cut, fewer at an equal false-alarm rate | no | right |
| 2 | L75b, clock, the change of word | `L75b` turns from not told apart into fewer. | not-told-apart at the nominal cut, fewer at an equal false-alarm rate | yes | right |
| 2 | The side of the clock's false alarms | If the clock's extra false alarms are mostly rises, removing them costs fewer planted studies than the arithmetic says, and `D` lies nearer 0. | no program keeps the side of a study | - | cannot be told |
| 3 | Level 50, share 0.2 | Level 50: the draws disagree, for both references. | hunt number: the draws disagree; clock: the draws disagree | 1 of 4 | right |
| 3 | Level 75, share 0.2 | Level 75: fewer, for both. | hunt number: fewer at an equal false-alarm rate; clock: fewer at an equal false-alarm rate | 2 of 4 | right |
| 4 | W0 cues, hunt number, size 29 | It keeps "more": 961 against 942, `D` = +19 ± 11. | D +22.49, 3.49 from it, more at an equal false-alarm rate | yes | right |
| 5 | W0 cues, hunt number, share 0.2 | Share 0.2: 340 against 369, `D` = −29 ± 37, not told apart. | D -28.27, 0.73 from it, not told apart | no | right |
| 5 | W0 cues, hunt number, share 0.5 | Share 0.5: 853 against 830, `D` = +23 ± 25, not told apart, | D +13.01, 9.99 from it, not told apart | no | right |
| 5 | W0 cues, share 0.5, why the word is lost | so the "more" of T-5741 is lost to the wider interval and not to a smaller difference. | D +13.01 beside +26 at the nominal cut | - | wrong |
| 6 | W1 cues, clock, share 0.2 | Share 0.2: 634 against 709, `D` = −75 ± 38, fewer. | D -68.55, 6.45 from it, fewer at an equal false-alarm rate | no | right |
| 6 | W1 cues, clock, share 0.5 | Share 0.5: 981 against 995, `D` = −14 ± 8, fewer. | D -19.39, 5.39 from it, fewer at an equal false-alarm rate | yes | right |
| 7 | L50a, hunt number, share 0.5 | table: −12 ± 15, not told apart | D -9.29, 2.71 from it, not told apart | no | right |
| 7 | L50b, hunt number, share 0.5 | table: +6 ± 14, not told apart | D +10.40, 4.40 from it, not told apart | yes | right |
| 7 | L75a, hunt number, share 0.5 | table: −11 ± 10, not told apart (a toss-up) | D -12.00, 1.00 from it, fewer at an equal false-alarm rate | yes | wrong |
| 7 | L75b, hunt number, share 0.5 | table: −3 ± 7, not told apart | D +0.37, 3.37 from it, not told apart | no | right |
| 7 | L50a, clock, share 0.5 | table: −31 ± 16, fewer | D -36.25, 5.25 from it, fewer at an equal false-alarm rate | yes | right |
| 7 | L50b, clock, share 0.5 | table: −1 ± 13, not told apart | D -0.81, 0.19 from it, not told apart | no | right |
| 7 | L75a, clock, share 0.5 | table: −20 ± 14, fewer | D -30.90, 10.90 from it, fewer at an equal false-alarm rate | yes | wrong |
| 7 | L75b, clock, share 0.5 | table: −13 ± 11, fewer | D -14.76, 1.76 from it, fewer at an equal false-alarm rate | yes | right |
| 8 | Six headline pairs at 80 and 120 | `D` at `A` = 80 and at `A` = 120 is below 0 too. | 12 of 12 below 0, the highest -31.37 | - | right |
| table | L50a, F100 matched | table: 585 | 587.37, 2.37 from it | - | right |
| table | L50a, F100 hunt number | table: 530 | 540.50, 10.50 from it | - | right |
| table | L50a, F100 clock | table: 515 | 492.83, 22.17 from it | - | wrong |
| table | L50b, F100 matched | table: 546 | 541.58, 4.42 from it | - | right |
| table | L50b, F100 hunt number | table: 555 | 556.19, 1.19 from it | - | right |
| table | L50b, F100 clock | table: 537 | 528.58, 8.42 from it | - | right |
| table | L75a, F100 matched | table: 644 | 652.33, 8.33 from it | - | right |
| table | L75a, F100 hunt number | table: 591 | 591.00, 0.00 from it | - | right |
| table | L75a, F100 clock | table: 603 | 586.35, 16.65 from it | - | right |
| table | L75b, F100 matched | table: 694 | 703.25, 9.25 from it | - | right |
| table | L75b, F100 hunt number | table: 631 | 654.33, 23.33 from it | - | wrong |
| table | L75b, F100 clock | table: 646 | 646.58, 0.58 from it | - | right |
| width | L50a, hunt number, half width | 25 to 45 | 41.49 | - | right |
| width | L50a, clock, half width | 25 to 45 | 49.90 | - | wrong |
| width | L50b, hunt number, half width | 25 to 45 | 35.93 | - | right |
| width | L50b, clock, half width | 25 to 45 | 42.47 | - | right |
| width | L75a, hunt number, half width | 25 to 45 | 34.54 | - | right |
| width | L75a, clock, half width | 25 to 45 | 40.09 | - | right |
| width | L75b, hunt number, half width | 25 to 45 | 35.44 | - | right |
| width | L75b, clock, half width | 25 to 45 | 33.89 | - | right |

| right | of these, on a D whose sign was fixed before | wrong | cannot be told | All |
| --- | --- | --- | --- | --- |
| 42 | 9 | 6 | 2 | 50 |

- **Close to the limit.** Three rows are right by little: the clock in `L75a` at share 0.2 is 24.98 from the plan's `D` and the clock in `L50a` 24.54, where the limit is 25. W0 cues with hunt number at share 0.5 are 9.99 away, where the limit is 10.
- **The toss-up.** The plan called hunt number in `L75a` at share 0.5 "not told apart (a toss-up)". The word is fewer, so the row is wrong.
- **The two that cannot be told.** The plan gave no distance at which its reason in prediction 1 fails. That reason also has a slip: it says the null counts are worth 3 planted studies in `L75b`, while the plan's own table moves `L75b` from −68 to −63. And no program keeps the side of a false alarm.

**Signs that were fixed before the run.** `F100` cannot fall when more null studies are allowed, so published counts at step 5 bound `D` in ten pairs. The plan says: "For these pairs the sign is no prediction. What is open there is the size and whether the interval leaves out 0." All ten values lie inside their bounds. Nine of the 42 right rows are about the `D` of such a pair. One more right row was no open prediction either: `F100` of hunt number in `L75a` at share 0.2. Its published null count at step 5 is exactly 100, so `F100` is the published found count, 591, as long as some null study sits at step 6. The predictions table prints "-" for that row because its column is about the sign of `D`. So 10 of the 42 right rows could not have failed in the way a reader might think, and 32 could.

| Pair | Bound on `D` | D | Inside the bound | Word |
| --- | --- | --- | --- | --- |
| `L50a`, clock, share 0.2 | −41 or lower | -94.54 | yes | fewer at an equal false-alarm rate |
| `L75b`, clock, share 0.2 | −23 or lower | -56.67 | yes | fewer at an equal false-alarm rate |
| `L75a`, hunt number, share 0.2 | −30 or lower, if some null study sits at step 6 under hunt number (its null count at step 5 is exactly 100) | -61.33 | yes | fewer at an equal false-alarm rate |
| `L50a`, clock, share 0.5 | −22 or lower | -36.25 | yes | fewer at an equal false-alarm rate |
| `L75a`, hunt number, share 0.5 | −6 or lower, on the same condition | -12.00 | yes | fewer at an equal false-alarm rate |
| `L75a`, clock, share 0.5 | −5 or lower | -30.90 | yes | fewer at an equal false-alarm rate |
| `L75b`, clock, share 0.5 | −9 or lower | -14.76 | yes | fewer at an equal false-alarm rate |
| W1, clock, share 0.5 | −7 or lower | -19.39 | yes | fewer at an equal false-alarm rate |
| `L50b`, hunt number, share 0.5 | 0 or higher | +10.40 | yes | not told apart |
| W0, hunt number, size 29, share 0.2 | +14 or higher | +22.49 | yes | more at an equal false-alarm rate |

## What this shows and does not show

For an analyst with a real pair and 7 encounters: in these made-up worlds, where half or three quarters of the hunts are shared, with a silence after one cue in five, the cost of the hunt-number reference seen at the nominal cut is not only strictness in three of four worlds, by this reading. The clock reference costs too at an equal rate, and its "more" in `L75a` at the nominal cut came with more false alarms. T-5734 found the hunt-number reference not too generous in any of its 14 null cells ([its page](../tag-ref-mismatch/README.md), line 35).

It does not show:

- why a reference finds fewer. The side of the false alarms was not kept, so a shifted band stays open;
- a procedure for a real pair. `F100` needs the null rate of a known made-up world and the matched reference, and an analyst has neither;
- that two references are equal where they are not told apart. In `L50b` with hunt number at share 0.2 the interval runs from −19.02 to +52.84;
- anything between 7 and 29 encounters, or at 29 encounters for any cue world but W0;
- what other lock draws would give. There were two for each level;
- other responses. One kind was planted: 120 s without a buzz after a share of the cues;
- which placement is right for a real pair, or that any whale falls silent.

## Counted once more

Checks B, N and P are part of the run. [`recount.py`](recount.py) is a second reading by the supervisor, written from the plan and committed while the run was still going. It reads the kept p values and makes each `F`, `D`, interval, word and nominal pair again with its own code, on the same resampling draws. Its last line is: "recount: 21 of 21 D lines the same; lines of roc.txt without a recount: 0". It does not check the studies. Checks N and P do that, against the published counts.

| What | Result |
| --- | --- |
| Check N, published null counts | 18 of 18 cells the same |
| Check P, published found counts | 34 of 34 cells the same |
| Check B, groups where only Rf differs | 20 of 20 |
| Check B, records compared | 1,204,000, 0 differ |
| recount.txt, D lines | 21 of 21 the same |

[`table.py`](table.py) makes every `F`, `w` and `D`, every word, and the `HEADLINE` and `LEVEL` lines of `roc.txt` again from the printed points, and stops if one does not follow. It cannot make the interval again without the studies. It checks only the form of the interval and the word that follows from it. `recount.py` makes the interval again.

## How to repeat it

No manual step. `test_roc.py` and `roc.py` need numpy and scipy, `recount.py` needs numpy, and `table.py` and `test_table.py` use the standard library only.

```sh
python3 -I experiments/tag-ref-roc/test_roc.py
python3 -I experiments/tag-ref-roc/roc.py --jobs 12
python3 -I -B experiments/tag-ref-roc/recount.py experiments/tag-ref-roc/pvalues.txt experiments/tag-ref-roc/roc.txt | diff experiments/tag-ref-roc/recount.txt -
python3 -I experiments/tag-ref-roc/test_table.py
python3 -I experiments/tag-ref-roc/table.py
python3 -I experiments/tag-ref-roc/table.py --check
```

`roc.py` writes `checks.txt`, `roc.txt` and `pvalues.txt`, with the same bytes for any number of processes. `recount.py` with `roc.txt` as its second argument ends without an error, and its print equals `recount.txt`, so `diff` prints nothing. `table.py` writes `tables.md`. `--check` writes nothing and returns an error if `tables.md` is not the print.

## Credits

Sound: Alec Burslem, Patrick Miller and Saana Isojunno, and the Norwegian field and acoustic teams, [S2648R](../../SOURCES.md), CC BY 4.0, as [the bench](../../tools/tag-onset-bench.md) credits them. The program reads the committed extract and checks its SHA-256.

Parents: [T-5605](../../tools/tag-onset-bench.md), the bench and its planted silence; [T-5632](../tag-bench-runs/README.md), the nearer-side p and the null counts of W0 and W1; [T-5690](../tag-world-between/README.md), the worlds between; [T-5734](../tag-ref-mismatch/README.md), the null counts of the other references; [T-5741](../tag-ref-power/README.md), the planted groups and their nominal reading. #5645 showed how a cut taken from a coarse grid can mislead. It is not on this branch.

Claude Code (Opus 5.6) wrote the plan with its predictions, the program, the tests, the tables and this page, in two sessions from two briefs. The supervisor, Claude Code (Fable 5.2), wrote the briefs and the recount (committed while the run was going, before any result was read), checked from the history that the plan was committed before the program, and ran the full command between the two sessions. The page was written from the outputs, and no study was run for it. Afterwards the supervisor reran both test files, the table check and the recount, and held the numbers of the lead against the output file. No person recounted anything.

## Next steps

- Keep the side of each p, so that the rival in the limits can be read.
- Sizes between 7 and 29 encounters.
- The eight lock draws of #5737, so that a level does not rest on two draws.
- A reference placed by the measured overlap of the real pair.
