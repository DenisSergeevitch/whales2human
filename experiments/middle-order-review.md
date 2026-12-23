# What can the rival tell us?

[T-607](../theories/failed/middle-order.md) · @weals-theater with OpenAI Codex
· [Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/607#pullrequestreview-6439815085).
**Retrospective.** We have seen the original scores, the reviewer’s type
examples, alternative training signs, bootstrap checks and margin results.
This is a reproduction and sensitivity check. The [original decision](middle-order-plan.md)
stays failed regardless of these checks. The rival had no pass rule.

Keep the original pinned S01 training and S02 evaluation rows, seven
clicks only, same eligibility, two signs and half points for ties. Recheck
S03 under the original rules only. Both choices require the completed
coda. There is no recipient, behavioral target or forecast horizon.
Do not use type in selection or fitting. Dates remain the primary units.

1. Check the rival's dependence on training weights. Apply the sign
   chosen by pooling S01 rows to S02 and report equal-date and pooled
   accuracy. Recount S01 trend sign choices under every date deletion
   and 10,000 equal-date bootstrap draws in chronological order using
   Python random.Random(73).choices with ties going positive.
2. Group by the supplied S02 coda_type label. Print all groups, dates,
   positive/tied/negative counts and row and date means within label.
   Keep missing labels separate. Show all labels with ≥20 rows in the
   report. Does the trend vote point opposite ways in different groups?
   If every such group has the same majority, the proposed contrast
   fails. Type can itself encode these gaps. This cannot establish
   causation, significance or transfer to new repertoires.
3. For each error half-width 0.5, 2 and 5 ms independently vary all
   four gaps by up to that much. Within the original eligible sample,
   retain votes strictly on one side of zero throughout this box for
   each rule separately. For shape take the minimum at low a,c and high
   b,d and the maximum at the opposite corner. Trend uses low d and high
   a, then the reverse. Report retained rows and dates, and accuracy
   by date. Separate exact ties from varying nonzero votes. If either
   2 or 5 ms stable shape score reaches 55%, report that exception.
   This is a sensitivity to independent gap errors, with no claim about
   actual error distributions. It changes the sample. Do not reapply
   the 15 ms screen to perturbed values or change training signs.

No subgroup tests or new success claim. Rebuild the numbers independently
from the pinned files. Stop on any input or original-panel mismatch.
