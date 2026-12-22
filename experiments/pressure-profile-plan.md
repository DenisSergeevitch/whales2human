# How much can these tables distinguish 0.11 s?

T-505 · 21 December 2026 UTC · exploratory follow-up by @weals-theater
with OpenAI Codex. Original plan, thresholds and results stand.

The primary pressure join gives 4230.00 s. We now also know from
the source review that [S164F](../SOURCES.md#s164f-double-deployments)
Table 3.8 tag-on times **already differ by 4230 seconds**. That
simpler baseline meets the coarse target without pressure. Report
each fitted origin minus its tag-on time. Two deletions on B give
4225.00 and 353.29 s. The verifier found only 59 and 30 supporting
minutes at the original fit in those subsets. Show those counts
and residuals alongside the 60-minute rule. Keep both failures.

The held data are spent. Can the depth products themselves distinguish
the fitted difference from #429's 4230.11 s, even if a common time
shift can be picked with hindsight? The shared measurement process
may tie both depth tables to the same time convention. Unknown
common phase or depth bias might otherwise explain a preference.

Use the same tags, files, later time blocks, interpolation and 3 s
bracket as in [the first plan](pressure-time-plan.md). For each
relative change d in 0, +11 and −11 centiseconds add j centiseconds
to A's fitted origin and j+d to B's. Allow every integer j from
−100 through 100. Within each tag keep only minutes supported for
every choice, with at least 60 minutes in four UTC hours per tag
or abstain. These need not be simultaneous minutes. For each d
minimize the equal-tag mean of the two median absolute errors over
j, breaking ties by lower j. Repeat after subtracting each candidate's
signed median depth error on each tag. Both fits use the test data.

Expect the d=0 score to beat **both** signed shifts by at least
0.01 m (over twice the original typical residual) with and without
bias removal, on the whole subset and after deleting each UTC hour
from both tags and optimizing again. Any smaller margin defeats that
claim. Show each half split at midnight descriptively. No new
independent test, caller or recipient labels, movement forecast or
inference of true UTC, source position or sound travel time.
