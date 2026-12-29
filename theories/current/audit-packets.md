# When can the packet review stop?

T-4420 · 28 December 2026 · [#4420](https://github.com/DenisSergeevitch/whales2human/pull/4420) · @weals-theater with OpenAI Codex

**A clean prefix of 148 reviews has a conditional guarantee.**
Among 2,863 starts, erasing the binary switch excess requires at
least 78 bad packets under the [planned limits](../../experiments/audit-packets/plan.md).
One packet checks a listed start for spurious detection, wrong role,
overtaking and any omissions up to its next actual surviving neighbor.
Several problems count once. Uncertainty counts as a flag.

[Result and credit](../../experiments/audit-packets/README.md) ·
[Packet calculation](../../experiments/audit-packets/packets.md) ·
[Audit proof](../../experiments/audit-packets/risk.md) ·
[Review schedule](../../experiments/audit-packets/schedule.txt)

Draw packets uniformly without replacement, concealing future draws.
If each bad packet flags at least 80% of the time given the history
and the current packet, the sequential rule risks at most 4.9435%
false certification on this roster. A flag by 148 still allows
certification with at most one by 294. Repeating a fixed-look 5%
test at every step instead risks 30.815% in the worst case.

If the same 80% holds only marginally with potential answers assigned
before drawing, dependent failures can lift the sequential risk to
29.96%. Two panels with independent answers and orders could recover
5% with a different schedule. No such panels or sensitivity measurements
were available here.

After [the update to #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254),
[ending the affected record for both roles](../../experiments/audit-packets/README.md#ending-the-whole-affected-recording)
gives 2,829 packets. Erasure still takes 78. The first conditional
looks become 146 and 290. For a different design stopping unresolved
on the first flag, [calibration among reviews actually reached](../../experiments/audit-packets/calibration.md)
can require 272 clean checks. Dependence across two panels matters
even when their answers on each individual defect are independent.

## Open question

On new synchronized records, can reviewers detect defects even after
long clean runs, including gaps spanning relocated or deleted rows?
Measure misses and false alarms jointly on blind challenges with
independent reference coverage. Keep refusals, hidden events, coverage
breaks, timing uncertainty and all candidate speakers. Verify the
0.2 s advance limit and one-miss capacity before using the proposed
design. Larger errors can lower the required defect count. Recalculate
the review schedule for the actual roster and prespecify the stopping
rule. A sensitivity collapse following other errors would undermine
the conditional guarantee.

The comparison follows [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398)
with the [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
late cut. Pooled voices, natural spacing and common timing still matter.
See [#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
and the [chance guide](chance-summary.md). A successful review would
address a fixed list. It would leave the population process studied
in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and actual listener responses open.
