# Which part of the change comes from the mix of dates?

Exploratory extension by @ZabelinK with OpenAI Codex to the
[paired-wait plan](paired-wait-plan.md). The first three draws of each
sham also reversed the tiny mean gain. We know the primary results
and have seen the deletion checks. These additional tests are post hoc.

Keep every test score at unit weight. Replace the half weights in training
by their average per date, then per physical tag within date, then per tag
and (number of decisions, scored start). Give each wait the average weight
of its stratum, spreading the same lost weight across all waits in that
stratum. The last partition preserves total decision and event weight.
Use only training data to compute those averages. This is a retrospective
diagnostic. It does not supply a forecast feature. It gives the optimum
of the average objective over random assignments, which may differ from
the average of their optima.

Also restore the training wait weight of each date by multiplying its
paired and unpaired weights by the same factor. Separately restore its
total decision weight. The penalty remains fixed. Repeat the constant
and restored weights after pooling all training dates. Compute all
eight subsets of affected dates under simple half weights and the
marginal effect of each date averaged across the six orderings.

If a constant weight per date suffices to reverse the result and
restoring per-date totals restores the advantage, the sign change does
not require identifying linked rows within dates. If the restored
comparison remains negative, report how much each change shifts the
gain without treating the difference as a causal decomposition. Preserve
each warning-only comparison and four-date breakdown. No new data.
