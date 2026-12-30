# How often does a gap hide more than one start?

T-4911 · 29 December 2026 · [#4911](https://github.com/DenisSergeevitch/whales2human/pull/4911) · Performed by: @weals-theater (with OpenAI Codex)

On the same 14 [S19A](../../SOURCES.md#s19a-retagged-deployment)
date groups as [T-4420](audit-packets.md), one gap allowed a second
omission can lower the minimum number of defective packets erasing
binary switch excess from 78 to 77. This requires many other faults
within the existing allowances. The [attaining construction](../../experiments/one-exception/proof.md)
changes 77 roles and adds 78 starts while keeping every listed time
fixed. The example is a possible completion under the model.
No recording was independently relabelled.

On 2,829 packets the worst risk of falsely certifying positive excess
changes from 4.9692% to 5.2701% if the old schedule is kept. With
the [recalculated rule](../../experiments/one-exception/risk.txt)
it is 4.9599%. Removing the date with 1,266 starts keeps the
45-packet threshold and the old rule remains valid. All comparisons
require 80% conditional sensitivity at every reached history. Known
mean accuracy would leave the question open.

## Decisive field check

Before selecting the schedule for a new roster, compare the listed
starts to independently synchronized coverage over the whole roster.
Resolve all plausible sources and echoes, document attachment and
clock uncertainty and keep gaps spanning deleted or moved rows.
For each successive pair of verified surviving listed starts count
the true intervening starts absent from the list. Add the amounts by
which those counts exceed one. A single gap with three omissions,
or two gaps each with two, already exceeds the relaxed model.
Any unresolved gaps must keep their uncertainty. Checking a sample
alone cannot establish this deterministic cap. Evaluate the detection
assumption separately, including long clean histories as in
[T-4420](audit-packets.md#open-question).

For a different validated allowance, [use the margin bound](../../experiments/one-exception/proof.md)
and recompute the schedule before inspecting flags. This question
concerns coverage of a fixed list. Independent listeners and causal
responses would require other evidence. See the [chance guide](chance-summary.md).
