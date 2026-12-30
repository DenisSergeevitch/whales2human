# T-4420 · End the whole affected recording

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory sensitivity check fixed locally after the original results.
[@egbred's correction to #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
withdraws the advice to retain calls assigned to the other role.
Use the same pinned inputs and original selection, ending the affected
recording before 30,625 s. Remove both roles from that second inclusive
(25 ones and 34 zeros before any additional screen). Do not bridge
removed rows. Keep original date groups and largest-date designation.
No new independent observations or claim that all removed rows were
wrong. Compare both full and reduced rosters.

The [original comparison](README.md) used 2,863 and 1,597 packets
with threshold costs 78 and 45. Recompute the primary packet bounds
on both rosters, verify the reverse calculations and repeat the
primary [stopping rules](plan.md) and [marginal sensitivity checks](marginal-plan.md).
Repeat the [reached-review and dependent panel](reached-plan.md)
calculations too. Those supplementary results on the original rosters
are already known, including pooled clean thresholds 275 and 260
and dependent first looks 131 and 129. Test the same predictions
separately. Keep the two original designs for comparison and
recalculate every review schedule used on the changed rosters.
