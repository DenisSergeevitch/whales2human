# T-4092 · Can we test switching if the reports arrive late?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Study and replay](../../experiments/batch-switching/README.md) ·
[Proof](../../experiments/batch-switching/proof.md) ·
[Risk and cost](../../experiments/batch-switching/limits.md) ·
[Chance and power guide](chance-summary.md) ·
[PR #4092](https://github.com/DenisSergeevitch/whales2human/pull/4092)

Imagine sorting reports by the time they reach an analyst. A late
report can make two events look like neighbors. In a constructed
example with every role reported correctly, the observed triples
fit both **more** switching than chance and **less**. The first
model changes source on 5/9 of true steps, the second on 4/9.

A second way to organize observations helps. Preserve which reports
belong to each group of two consecutive recorded events, and do the
same for groups of four. Count how often each group contains zero,
one, two or more positive marks. Compare the spread of counts at
the two sizes. Four-event groups alone can give exactly the same
table under opposite tendencies. Adding two-event groups separates
them under the assumptions below.

## What this would require

* A stable two-role Markov process. The chance of a mark may depend
  on the roles at both ends of a transition. Given the role path,
  each step must report independently. Persistent errors need
  [other checks](https://github.com/DenisSergeevitch/whales2human/pull/4030).
* Group membership fixed independently of mark values at a stationary
  retained index. Record every retained event once. Recover late
  reports before closing a group. A separate membership record could
  suffice even if within-group order is lost. Arbitrary receipt
  windows can give the wrong answer.
* A preselected informative mark distinction. If a direction is too
  uncertain, abstain. One theoretical guarantee uses independent
  repetitions of four groups each. It cannot count adjacent groups
  in the same encounter as independent trials.
* A separate account of detection. With complete coverage or
  positive detection probabilities depending only on the current
  role, the sign transfers to all true starts. With unrestricted
  losses even the full ordered mark law can hide opposing true signs.
  See [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005),
  [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
  and [#4051](https://github.com/DenisSergeevitch/whales2human/pull/4051)
  for different observation requirements.

## Open test

Could a prospective reporting system preserve group membership well
enough? First take a source of known chronological reference records.
Blind the analyst to order within each group. Retain the original
membership for two group sizes and reserve a third size to check a
predicted identity. Compare with groups cut by receipt order. Document
late exchanges across group boundaries separately from missed events.
A failure of the identity beyond sampling uncertainty would challenge
the design or model. Agreement alone cannot certify either one.

The artificial examples show why this audit matters. About one
substitution in a thousand groups can hide a weak distinction from
chance in a particular comparison. This value is not a field threshold.
Even perfect grouping cannot establish who heard a sound or whether
a listener changed behavior. No animal recordings were used.
