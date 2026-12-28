# Follow-up after seeing the first scores

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc stress audit.** The ceiling in the [first plan](plan.md) was
0.474% across 539 triples on 10 dates. The 5% screen could be met by
moving interior clicks, but not with just one movement per date. How
many distinct calls have to change, counting each reused row once?
Can these same allowed 2 ms shifts erase the descriptive 9.81% saving
of the 75% weight on log pace? Inspect only these two questions.

Use exactly the first plan's triples, dates, shifts, objective and
date weights. For shape, find the smallest **total** number of changed
calls that admits the 5% screen for any common t in [0, 1/2]. Report
a witness (weight, number of edits per date, recomputed mean losses)
and an upper bound on the margin with one fewer change. Track exact
edit counts in the same dynamic program, including across runs and
dates. Use the first grid and interpolation bound, doubling grid
resolution if needed, up to spacing 1/1024. If the bounds do not meet,
report both, no rounding to an exact count. Keep 1e−12 slack.
For pace, minimize the saving at t=1/4 over all allowed assignments,
without limiting how many calls change. Use the original log pace
(mean of log gaps) and save absolute squared error of this scalar,
relative to the two-call mean on the same perturbed data. A positive
minimum rules out erasure within this model. Count no additional
hypothesis test and do not revise the first verdict.
