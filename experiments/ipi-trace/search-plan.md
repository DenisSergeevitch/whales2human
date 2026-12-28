# Does paired credit translate into event retrieval?

After the [matched challenge](plan.md) lost its advantage over reversal
on one omission, remove conditioning on the partner mean. This exploratory
search still uses a preselected catalogue of complete #3074 links.
It asks which event, never which animal.

For each eligible directed query search all eligible linked partner rows
of equal length on its ordered tag pair, including its target. Require
at least three options so two remain after target deletion. No time,
mean or other screen. Compare unique lowest distance by each of the
four prior methods. Ties abstain. Normalize each score to ticks per
click (divide centred and reversed integer sums by n squared, raw
and mean-gap sums by n). Count correct, wrong and abstained choices
with target present. Delete the reference target alone and rerun,
counting every call as a substitute under this reference.

Also test an abstention cutoff. Hold out each whole tag date. For each
other date compute each query's best remaining distance after target
removal, including tied minima. Pool those training queries. Require
distance strictly below the ceil(5% times training count)-th smallest,
or abstain if training empty. Apply the same cutoff with and without
the target. Report all held counts and the cutoff per date. Expect
raw order to yield more correct calls than the mean alone, with at
most 5% substitutes on each date and at least 10% correct coverage
overall under the cutoff. Otherwise no practical gain claimed.
Repeated links and known dates make this a descriptive check only.
