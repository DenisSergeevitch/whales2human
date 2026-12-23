# Can perfect knowledge of a missing acoustic cue rescue a fixed forecast?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#981](https://github.com/DenisSergeevitch/whales2human/pull/981)
bounded missing fourth-click answers. Here keep worksheet answers
fixed and vary the added predictor. Reuse T-981 worksheet pools
after A ends, preserving disputed-sheet and alternate-tag exclusions.
Fit on earlier S19A dates with T-974 S58B links and eligibility.
These dates have been examined. No claim of fresh validation.

For majority-delay (primary), isolate-slow, front-vs-tail and
minority-double use five-click wearer A, prior other P and next
other B. Inputs respectively are disagreement of automatic majority
and binary hand label, isolated central automatic label, last-two
minus first-two switch count and adjacent minority given a 3:2 split.
Answers are log seconds to B from A end, change from P to B in log
second/first gap, three clicks in B, both opening gaps longer than P.
For pulse-crossing-rank take wearer P and B, other A, number of
strict crossings of P's median by the first three within-click
spacings in A. Predict reversal of opening vs closing gap order.
Compare with timing history in T-974 removing all hand, automatic
and pulse columns from history, since those columns are unavailable.
Use T-981 end-gated fourth-cross and third-echo with measured flags
at B click three given four, retaining all timing history, to check
the method on observed predictors. These are retrospective role
sequences. The nonwearer role may involve different animals.

Train ridge 10, training population scaling and free intercept. Clip
probabilities to [0,1]. Score absolute errors for continuous answers,
Brier for binary. Within each May date and case allow all possible
cue values in the augmented fit, including those unsupported by any
actual measurement. Compare best and worst losses with timing alone
and the training median or prevalence. For every possible eligible
subset size k sum the k largest per-case gains under ideal assignment,
and k smallest under worst assignment, divide by k. These are separate
bounds per comparator, relaxing all joint constraints. Include the
full pool and a sensitivity at half or more (rounded up). For the two
observable flags report actual gains and verify containment. Check
exact extrema a second way and check ridge by least squares.
Report case counts, fitted slopes, worst errors, both dates.

Reject the local possibility of beating timing on both dates at
the stated coverage if even the best gain is nonpositive on either
date for every allowed k. A positive lower bound on both dates
would imply robustness to all assignments at that coverage. Other
cases remain ambiguous. No bound establishes how many rows qualify.
Unknown labels never count as measured negative labels. All five
unobserved tests remain open pending independent measurements.
