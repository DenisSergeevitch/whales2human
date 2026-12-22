# A check on the apparent threefold difference

Post hoc, after the [planned](plan.md) S01 score of 0.060890 baseline,
0.062086 warning and 0.063998 one-place rotation. The plan stands.
The raw break counts were 21/107 flagged and 10/154 unflagged.
Both ratios share B's first gap. Could the raw difference persist
without correctly pairing A, even though the real pairing beat one shift?

Keep all S01 forecasts, eligibility, training and weights fixed. Compare
breaks with summed baseline expectations in each class. Replace the
single rotation by the exact average over all cyclic offsets within
each REC and ordered roles, including identity. For each B this weights
each possible A in its group equally, including singletons. Report the
expected contingency counts and equal-day loss (average losses, not
probabilities). Also show the share of 9,999 draws with loss no greater
than the real warning, sampling one uniform offset per group per draw
(seed 1305, groups in sorted order). This offline diagnostic assumes
interchangeability within a group and can break local trends. It is
neither a second decision rule nor an independent test.
