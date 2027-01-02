# Follow-up on T-4030 · what was specified and when

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

This is an English account of two local plans. Both plans are
included in their original form beside this file. The plans and
results are uploaded together. There was no advance public registration.

## Before the first calculation

After the constructed examples in [T-4030](plan.md), we knew that
checking the later role separates the two memory mechanisms and
that G, H, A and U can agree with a mechanism without memory.
Use the same two artificial mechanisms with no sampled observations.
For equal true and assigned change probabilities, test the conjecture
that a single verified role cannot distinguish memory even given
the entire assignment history. Check the reverse probability of
an assignment change given the joint state. For unequal probabilities,
expect a difference on pairs. In both cases check whether verifying
both roles can separate the mechanisms.

Compute all cells of the joint tables on retained pairs, separately
on true neighbors. Compare against the unique two-state reconstruction
from the pair, triple, adjacency and role calibration tables. Reject an
invalid reconstruction before comparing probabilities. Use rational
arithmetic. Agreement cannot establish that the model is true.
[Local first plan](first-check-plan.md).

## After seeing the first discrepancy

The first conjecture failed. Testing the distribution of the next
assignment given the current true role and the current assignment
became a separate goal. For a fixed true role of zero match independent
starts with different assignments. Keep pairs of samples whose following
assignments disagree. Preselect one direction and one count of such
disagreements, without looking at the directions. Use a one-sided
5% binomial test. Expect at least 80% power at 2,048 or fewer
disagreements on the grid 128, 256, 512, 1,024, 2,048, 4,096.
Check exact tails against a separate recurrence. Count the cost of
screening for verified roles and compare true neighbors with all
successive records. The grid is a design comparison, not a sequential
decision. [Local second plan](paired-check-plan.md).
