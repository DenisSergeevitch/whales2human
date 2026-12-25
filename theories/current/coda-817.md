# Pair totals in a five-click coda

T-817 · [#817](https://github.com/DenisSergeevitch/whales2human/pull/817) · @weals-theater with OpenAI Codex
· 22 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/blob/6770b762e0feaa4a968066d6cb7cb0ee69e8f673/experiments/half-pairs-plan.md) · [Run](../../experiments/README.md#coda-817) · [Independent calculation](../../experiments/coda_817_check.py)

**The first two gaps against the last two give the largest contrast
more often than either of the other pairings.** A smooth progression
can produce the same result. Three further checks of the proposed
organization failed. The contrast is a property of the measured
intervals. It does not establish that a whale treats them as two blocks.

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/754)
looked at triplets. Here a,b,c,d are the four positive gaps of an
entire five-click row. No fit, new encounter or identity assigned.
These are retrospective comparisons, including two reconstructions
with information about the end of the call.

## Selection and contrast

Use S01 for 2005–12, S02 with complete date matching year, and
S03 with count inferred from the last nonzero gap. Require each gap
to reach 15 ms. Following the strict project convention, skip a row
if every gap differs by less than 2 ms from one earlier retained
row on that date. Also include the boundary in a sensitivity check.
Give dates equal weight, averaging all retained calls per date.
All three clear the 50-call and eight-date floor.

| Source | Input | Five eligible by date | Short | Copies | Kept / dates |
|---|---:|---:|---:|---:|---:|
| [Dominica S01](../../SOURCES.md#s01-dominica-dialogues) | 8,719 | 3,390 | 0 | 39 | 3,351 / 79 |
| [Pacific S02](../../SOURCES.md#s02-pacific-codas) | 24,237 | 7,005 | 1 | 94 | 6,910 / 218 |
| [Galápagos S03](../../SOURCES.md#s03-galapagos-codas) | 687 | 178 | 2 | 1 | 175 / 23 |

Before the length filter S01 loses 3,789 later rows. S02 loses 36
invalid dates and one year mismatch. These observations were studied
previously. A date can contain repeated individuals or shared equipment.

For H1 give one point to the largest absolute difference between
sums of two gaps, split equally among ties. Exchangeability gives
one third. The primary Pacific requirement was at least 45% and
positive differences from each rival. All differences had to stay
positive on S01, S03 and omitting any one Pacific year.

| Date mean | ab vs cd | ac vs bd | ad vs bc |
|---|---:|---:|---:|
| S02 | 52.83% | 19.39% | 27.79% |
| S01 | 85.90% | 6.86% | 7.24% |
| S03 | 84.39% | 7.53% | 8.07% |

Pacific gains were 33.44, 25.04 and 19.49 percentage points over
the second, third and equal-chance rules. The corresponding 95%
paired date intervals were 27.34–39.34, 18.20–32.32 and 15.54–23.38.
After omitting any year the smallest gains were 29.46, 21.42 and
16.96 points. The screen passes. On Pacific line 14, however, the
alternating partition wins outright. Including copies yields 52.78%
on all 7,004 rows. Counting exact 2 ms differences as copies yields
52.89% on 6,563. All intervals here use 9,999 paired date draws and
are descriptive, without adjustment for multiple comparisons.

### Why the detrending check cannot establish a boundary

After subtracting a least-squares straight line through the four
positions, the residual gaps obey b−c = −3(a−d). Consequently the
absolute half contrast becomes 2|a−d|, while the alternating contrast
is 4|a−d|. The former cannot win outright. It can only earn credit
when all contrasts vanish. Its detrended Pacific score is 0.05%.
This diagnostic in the plan mechanically removes the proposed lead.
Nor does the original result distinguish a step from a steady trend.
For four strictly increasing gaps, for example, the adjacent split
always puts the smallest two against the largest two.

## Three failed consequences

All sign ties and equal block totals receive half credit where
applicable. Row numbers count the CSV header as line one.

- **H2.** Compare |a−b|/(a+b) with |c−d|/(c+d). The longer half
  was relatively more even on 37.12% by Pacific date, below 57%
  required and 50% chance. Gain −12.88 points [−16.68, −9.03].
  With absolute instead of relative differences it scored 29.95%.
  Pacific line 10 fails both. S01 and S03 relative scores were
  55.75% and 58.65%.
- **H3.** Given the last two gaps unordered, use sign(b−a) to
  predict sign(d−c). Pacific accuracy 51.33% missed 58% and a
  three-point advantage. Always increasing gave 75.46%, always
  decreasing 24.54%, block-total change 76.66% and chance 50%.
  Gain over total change −25.33 points [−29.21, −21.38].
  Line 2 loses to always increasing. S01 and S03 gave 49.04%
  and 61.47% against 75.49% and 66.09% for total change.
- **H4.** Reveal a,d and span s=b+c. Estimate b/s by a/(a+d).
  Pacific absolute error .10100 vs .05506 at one half, .16858 for
  d/(a+d) and .20498 at equal totals, (s+d−a)/(2s) clipped to
  [0,1]. Gain over one half −.04593 [−.05602, −.03624]. Line 12
  gives .02499 vs .00220. A 5% reduction against each was required.
  In S01 the rule wins .04691 vs .08542 at one half, but in S03 it
  loses .16908 vs .12797.

For each failure, the selected adverse comparison stays negative
after every Pacific year omission. Removing the copy screen or using
an inclusive cutoff leaves the same verdicts. Two calculations,
including a separate reader and rational arithmetic, agree on all
54 mean rows to six decimals. Unknown source paths, missing events
and repertoire differences can change these comparisons. They
establish no response, hearing or meaning.

**Next test.** Compare these contrasts on new dates against a smooth tempo model measured on separate calls with independent timing.
