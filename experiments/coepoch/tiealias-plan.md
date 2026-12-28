# Does an alternative delay reveal clock ambiguity?

Exploratory after [regular clocks](tiefoil-plan.md) gave many false flags
and residual tie breaking recovered all 72 original straight lines.
Before scoring new seeds, veto a residual-based flag if any training
model on the same grid at least 100 ms away in midpoint delay scores
at least 90% of the winning training count. This asks whether roughly
a whole cycle can be reassigned with little evidence loss. No use of
the held half to choose either model. Test 24 streams each from the
[tie generator](tie-plan.md) and [independent clocks](tiefoil-plan.md)
with i=1000..1023 instead of 0..23. Use every arm, same boundaries,
synthetic truth, rotation and correctness rules. Expect no remaining
false clock flags, at least 18/24 correct in each positive arm and
zero shuffled flags. A single residual false flag defeats the specificity
target. Also report retained and vetoed true copies when the input is
regular: use A from each clock trial, replace B by A plus 100 ms with
all times retained and assigned to A's halves. These exact copies may
be indistinguishable from separate clocks. Do not tune the veto.
