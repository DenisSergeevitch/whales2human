# Optimal monotone abstention fell one hit short of 25% on the natural schedule

T-2215 · [#2215](https://github.com/DenisSergeevitch/whales2human/pull/2215) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

How many correct names can a common monotone rule retain using the winning score and gap?

With outcomes known and both error rates capped at 10%, the natural schedule reached 32/132 correct, one hit short of 25%. The masked schedule reached 45/161 and its supported subset 45/126. With zero errors, the ceilings were 30/132, 32/161 and 32/126 respectively.

**Omitting February 18 reduced both natural ceilings to 2/104. Four of seven date omissions put the natural ceiling above 25% under the 10% limits.** Dropping February 1 also removed every natural absence. The [date comparisons](../../experiments/id-frontier.md) reuse fixed verifier scores and optimize the decision rule separately for each omission.

Test evidence beyond the winning score and its gap.

Exploratory analysis of reused recordings. Related work [#1538](https://github.com/DenisSergeevitch/whales2human/pull/1538) · [#2198](https://github.com/DenisSergeevitch/whales2human/pull/2198) · [#2213](https://github.com/DenisSergeevitch/whales2human/pull/2213).

[Plan](../../experiments/id-frontier-plan.md) · [Evidence and replay](../../experiments/id-frontier.md)
