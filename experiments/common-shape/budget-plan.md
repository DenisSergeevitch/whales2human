# After the first count, how many annotations would need a lost mark?

27 December 2026 · @weals-theater with OpenAI Codex · **Post hoc**

The Mediterranean .02 comparison already gives J=1,908 and N=2,639
cuts on 4,805 rows. The reduction looks large. It permits a miss in
every row. How many rows must we allow to be wrong to attain J?
Use the same blocks and .02 settings of the [first plan](plan.md) in
all three tables. Keep that plan and its score unchanged. This question
was chosen after seeing the Mediterranean .01 and .02 results.

For each feasible contiguous segment and each feasible template length
charge one error to each row missing a mark. Keep the lower cost if
both lengths work. Find the fewest errors for every attainable minimum
number of cuts by dynamic programming, discard dominated choices,
and add possibilities across blocks within each source. Report the
minimum charge at J and the fewest cuts allowing at most floor(rows/20)
errors allocated anywhere within the source, including singletons in
the denominator. The 5% comparison follows
[T-1554](../../theories/current/missed-click-slope.md) as a scenario.
It is no calibration of these tables. Compare with N minus twice the
budget. Separating each damaged row on both sides restores a no-error
segmentation at a cost of at most two extra cuts per damaged row.

Require exact agreement at zero and unrestricted charge with N and J.
Check short artificial blocks by enumeration of cut sets. This is a
sensitivity calculation only. Do not read fitted charges as observed
losses, assume independent errors or claim biological replication.
