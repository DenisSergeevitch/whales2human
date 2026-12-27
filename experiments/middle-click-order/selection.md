# Does the perfect count depend on which comparisons are kept?

26 December 2026 · Post-result selection audit for T-3447

The [frozen study](plan.md) stops at **68/68** agreements (12, 36, 20)
versus 36/68 from the edge trend, with 28/28 agreements at ≤2 ms on A.
Its verdict is closed. The recorded funnel also contains 206 comparisons
skipped because a call was taken earlier. We have not scored their signs.
Before interpreting the perfect count, check whether a different choice
of eligible disjoint comparisons could have shown a disagreement.

Use exactly the masked roster, sections, order, overlap rule, 10 ms
distance and scores of the plan. No new recordings or threshold changes.
Enumerate every eligible edge, including the skipped ones. Report agreement,
opposition, ties, pace points and the four counts by date for disjoint
and unused edges. Count absolute A contrasts ≤2 ms separately. Show absolute
A and B contrasts of the discrepancies in ms without publishing row data.
These overlapping edges are diagnostics. Do not use their number as an
independent sample size.

Try to replace selected pairs locally. For each unused disagreement or
tie, collect all selected pairs sharing a call with it. If one, replace
it directly. If two, also require any other eligible edge in the same
section pair that is disjoint from the replacement and the unaffected
selected pairs. Use the lexicographically first such edge by earlier and
later A row. This preserves the comparison count per section and uses no
call twice. Verify explicitly that the reconstructed comparisons still
qualify. Count feasible replacements, without summing them as simultaneous
changes. Failure to find such a local change leaves larger rearrangements
open. A feasible opposite sign would directly refute a selection-independent
reading of 68/68. The primary prediction does not change.

Independently check the graph and discrepancy signs in integer ticks.
Run `python3 -IB experiments/middle-click-order/selection.py /path/to/sperm-whale-dialogues.csv`
from the Git root. Keep case-level output local. Stop there.
