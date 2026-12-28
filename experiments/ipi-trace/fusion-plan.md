# Does a soft pulse penalty retain timing coverage?

Exploratory after [the prefix result](prefix.csv): strict agreement
with both cutoffs gave only 23 correct choices, whereas guarded timing
gave 400 correct, four wrong and 28 substitutes. Test one combined rule
on the same 451 ambiguous rosters. No change to those denominators or
to the primary result. Full-coda timing selected these references.

Leave each active date out. On training dates pool reference distances
from each directed query. Divide timing spread by the training median
reference spread and pulse distance by the training median reference
pulse distance (ordinary median, average central two on even size).
If either median is zero, abstain on the entire fold. Otherwise sum the
two normalized distances using fractions. Prefer the unique lowest sum.
Use the same strict post-deletion fifth-percentile cutoff rule from the
[prefix plan](prefix-plan.md), now on this summed distance only. Require
the same cutoff after reference removal. Count both ungated and guarded
choices. Include guarded timing plus simple agreement with the ungated
pulse winner as a control for the cost of the second cutoff.

To recommend further work the guarded sum must retain at least 90%
of guarded timing's correct calls, have no more wrong calls and strictly
fewer substitutes overall and upon omitting each active test date from
the frozen predictions. Report individual dates and failures regardless.
These are reused dates and a post-result strategy, no untouched validation.
