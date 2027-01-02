# Does the excess on the 109 starts survive conditioning on which starts can move?

T-4315 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory follow-up to the order check.** The original 590 movable
W form set A. The 481 that could still move at the observed full
W–O order form B. Under unrestricted local pause exchange the remaining
109 gave 35 pairs below 150 ms against 22.35 expected. They accounted
for 83.3% of the excess, rising to 95.6% without the largest date.
These comparisons held row identities fixed despite selecting them
from the observed order. The original prediction remains retired.
No result under the membership condition below has yet been computed.

For a batch, group **all** originally eligible schedules by the vector
of counts of retained O before each W in its cluster. The pair screens
rule out W–O ties. Each vector specifies the merged role order. For
each vector separately find every W whose onset varies within that
group. Call the resulting set B(s) for any schedule s in that group.
The set A stays fixed by construction. Retain all schedules with
exactly the same B(s) as observed in the batch, allowing different
order vectors when they preserve membership. Give each surviving
schedule equal weight, so groups retain their multiplicities.
Since only interior positions can move, this restriction by batch
is equivalent to fixing the whole set B across the panel.

Using the [same initial screens and windows](plan.md), score the same
109 W against every retained O in their respective clusters. Compute
the exact mean, range and inclusive upper tail at the observed N
below 150 ms, before and after conditioning also on each date’s T
below 300 ms within those 109 W. Repeat without the original largest
date, retaining the corresponding 57 W. Give the same comparisons
for B and the whole A as diagnostics. Count dates on which N varies,
the number of batches with more than one admissible order vector
and how many W outside B can genuinely move under this restriction.
Check schedule counts and small examples by a second implementation.

Report whether the original unrestricted **descriptive** contrast on
the 109 persists at N/mean ≥ 1.20 and upper fraction ≤0.01 on both
panels before fixing T, provided both means are positive and at least
three dates allow N to vary on each. Report low support explicitly.
This comparison is post hoc. Conditioning handles selection by the
order-derived membership rule within the specified exchange model.
It does not account for choosing this question after inspecting the
earlier results. No claim of independent evidence or a biological
test, and no new raw data.
