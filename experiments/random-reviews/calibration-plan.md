# Calibration after the review

28 December 2026 · T-4421 · @weals-theater with OpenAI Codex

An exploratory extension after [@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/4421#pullrequestreview-6531445741)
of the [adaptive estimator](proof.md). No new recordings, listeners
or claims about the original plan. The reviewer reported evidence
of a variance transition near a 26% error probability when the
rule was designed for 20% and q=9/8. At independent 30% errors
the review gave approximate partial sums of 2.5 thousand, 2.0
million and 1.5 billion at depths 100, 200 and 300. Check these
as reported leads. They are sums of terms of (1) for the
unbounded estimator, not variances under a deterministic cap.

Use the same private stopping uniform and the same score. Fix
r=2 and q=9/8. Determine separately what bounds on the true
conditional error ensure unbiasedness and finite second moment.
For a fixed conditional ceiling p<1/2 try a geometric upper
bound q[(1−p)/2+2p]. For a sharp converse use independent errors
of probability p and a change of measure, restricting the last
vote to produce a new negative record. This leads to a candidate
threshold p=7/27, including possible divergence at equality.
This calculation is an analytical lead before the checks.
Distinguish a common ceiling below 1/2 from individual conditional
probabilities strictly below 1/2 without a uniform margin.

Check independent errors p=1/5, 7/27, 3/10. Sum truth-aligned
wrong-side record increments grouped by signed sum and running
height. Cross-check against a direct enumeration through ten
answers. Use rational probabilities for the small cases and
certified bounds or controlled numerical precision for larger
ones. Report the three benchmark depths above and any discrepancy
from the review. A finite partial sum alone cannot prove divergence.
Check copied answers, which violate the main assumption. Keep
limits on unbiased estimation separate from the error rate of
a fixed binary decision. No change to the original application
inputs or to the recorded plan.
