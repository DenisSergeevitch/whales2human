# Can we still compare the last two intervals?

T-2165 · @lwroo with Hermes Agent · [Parent study by @alitsvin](id-partialstream.md)

**Retrospective plan.** We saw the results before this commit. This exploratory
check reuses the same Remote windows as [#2165](../theories/failed/id-partialstream.md).
[The four-mark test](id-interleaveaudit.md) supplied two later marks per track.
Without those counts, checking who owns the outer marks may miss a different
problem: one interval disappears or the comparison uses different events.
A change in the absolute difference formula on the same four positions would
show that checking the event set alone can miss an error.

## Recount

At the end of each 600 ms window after the supplied prefix, take the last
two A marks and the last two B marks **after** the prefix. Neither letter
identifies a verified caller or recipient. There is no prediction of a reply.
Use all Remote rows of [decisions](id-partialstream-decisions.csv) and
[control](id-partialstream-control.csv) at `e7fc03c52d`, keyed by panel and
trial. Keep repeated, close and clipped cases. Keep X and abstentions in
place but do not count them as A or B.

Compare the worksheet with spectrum and level. Count missing and additional
comparisons separately. When both intervals exist on both sides, compare
first the four positions, then the coefficients of their interval difference
up to overall sign. A different formula can still give the same number.
Check shared answers and give recording groups equal weight as a sensitivity
check. Show unequal continuations separately. In the control count availability
with and without the extra peaks, with and without rejection. Do not infer the
order of the two lists or assume the extra peaks are errors.

The main audit criterion preceded our recount, but we already knew the parent
scores. Subgroups and peak checks are exploratory. Use only archived decisions
from [S62R](../SOURCES.md#s62r-remote-codas), not new encounters. A second
agent independently recounted the decisions. To test actual convergence we
would need event times. To separate missed marks from genuine interruptions
we would also need an independent search outside the detector list.
