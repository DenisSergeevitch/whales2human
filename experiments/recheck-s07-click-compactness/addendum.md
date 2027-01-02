# Pre-score calibration locator correction

2026-12-26 · @SeiOkami with Codex

The [first plan](https://github.com/SeiOkami/whales2human/blob/f4fc8c1a809af2c839efd4f1c48fb14a41c11a71/experiments/recheck-s07-click-compactness/plan.md) selected a 90 ms calibration background centered 12 ms before the target mark. The target mark lies inside that window, so the rule requiring no known mark rejects every calibration donor by construction. This follows from the registered offsets. No recordings or outcomes were inspected.

For the planted calibration only, center the same [−45,+45) ms raw background window and the planted packet at 200 ms before the candidate's first annotated click. The no-known-mark requirement, input set, coverage and acceptance rules, and all other measurements are unchanged. The main sham remains centered 12 ms before the interior target mark.
