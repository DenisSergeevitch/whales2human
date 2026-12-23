# Does the position of the third gap add anything beyond the unordered ending?

T-887 and [T-894](https://github.com/DenisSergeevitch/whales2human/pull/894)
· 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [library test](../theories/current/fourth-cross.md#ordinary-wearer-openings)
used 72 earlier returns, eight median crossings and three strict
maxima. Adding A's third-gap flag helped on the median task but
raised loss on both sparse May days. Earlier order checks interchanged
A's first and third gaps. Can we keep both opening gaps, total
duration and gap values intact? The following scores and switch
counts have not been seen. All dates are reused.

At B mark three, given a fourth mark, take the same P,A,B as in
the [library plan](fourth-cross-audit-plan.md). Retain its two
histories, role and duplicate gates, date exclusions and ordinary
wearer library. For median crossing compare all gaps of A from
the third onward with P's median. For strict maximum compare them
with the larger of A's first two gaps. An unordered forecast cue
is the fraction exceeding this threshold. With only three gaps or
with unanimous flags it is exactly A's third-gap indicator.

Compare history plus library to adding either the fraction alone
or the original flag alone. Fit a fourth model adding the original
flag **minus the fraction** to the fraction model. Expect a positive
coefficient for this residual and lower loss if the particular
third position helps. This term is zero in every case where the
flag cannot be changed by reordering the tail. Repeat after keeping
row-disjoint triples. Report all switchable cases and events.
Check against explicit rotations of the tail and a separate solver.

Keep ridge 10, training scaling, free intercept, clipped Brier and
equal-date scores. Leave one earlier date out and train on all
earlier dates for each May prediction. Report omissions, misses
and 9,999 resamples of fixed earlier date scores (seed 42887).
Require 30 earlier cases on five dates and eight per class. Retire
the incremental forecast if supported and the residual fails to
lower loss against fraction alone or has nonpositive mean slope.
Require ≥1% gain over fraction and history plus library, positive
omissions and lower bounds, positive gains on disjoint triples and
on both May dates with two cases per class each to advance. Otherwise
open. Without at least five switchable positives and five switchable
negatives, do not infer a special position from predictive scores.
No claim about hearing, identities, response or causation.
