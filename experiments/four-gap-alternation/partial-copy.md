# Sensitivity after the forecast failed · 27 December 2026

[The plan](plan.md) produced 75 marked returns across 11 dates.
The full forecast lost 3.18% against its baseline. Repeating B alone
beat both, and just two cases could distinguish signs within A type.
Keep the failed prediction. All outcomes known. No new sample or
change to eligibility. This diagnostic is about model choice.

Could a **simple partial copy** do better, even with no fitted
description of pace or activity? Compare it with pulling B's previous
value toward an ordinary value, which can reduce extremes without
hearing the current call. This is motivated by the strong repetition
baseline and [the matched-loss audit](../../theories/failed/partner-loss-audit.md).
The same signed q, recording groups, outcomes and equal-date MSE apply.

1. For a held-out date, use the other scored dates to choose a single
   fraction w in [0,1] minimizing equal-date training MSE for predictions
   b + w(a−b), with b the prior B q, a the current A q and y the next B q.
   Average (a−b)(y−b) and (a−b)² within each training date and then
   equally over training dates. Divide the first average by the second
   and clip to [0,1], taking zero if the denominator is zero.
2. As a rival, replace a everywhere with the mean q of A on those
   training dates (within date first, then equally across dates).
   Fit its own fraction on the same training cases. Neither model uses
   held-out averages. Report both weights, errors and differences on
   each held-out date, plus the error at w = 1 for the real A.
3. For a descriptive upper bound, choose the best common w for the
   actual A on all scored cases including the evaluation targets.
   Report this separately from forecasts. Compare the two honest
   forecasts with repeating B and each other. Repeat after excluding
   2016-04-12, the one-case date whose omission flipped the main
   estimate, and separately without 2015-03-02, the largest date.
4. Only flag a model-choice concern if copying improves at least 5%
   over repetition, beats shrinkage toward the training mean by at
   least 5%, wins against that rival on at least two thirds of dates
   and retains both advantages on both omissions. Otherwise leave
   the negative reading in place. No additional tuning.

Replay with the original command. These are exploratory checks of a
simpler model and shared timing, never a new independent test.
