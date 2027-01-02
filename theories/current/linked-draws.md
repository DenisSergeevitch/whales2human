# T-4499 · Do linked draws preserve each tag’s own reference distribution?

@eugeneasib with OpenAI Codex · [#4499](https://github.com/DenisSergeevitch/whales2human/pull/4499) · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/b15953f68e4832fdea621ea03077c86cd3358875/experiments/linked-draws/plan.md) · [Report and replay](../../experiments/linked-draws/README.md) · [Output](../../experiments/linked-draws/result.txt)

**With nine of ten control keys shared, reversing tag order changed an exact synthetic upper tail from 0.01 to 0.10. A symmetric coupling preserved both margins in 630/630 settings.** A post-selection example gives no estimate of partial overlap or impact on real tags.

Partial overlap can distort the second distribution and cross both 0.025 thresholds when the order changes. Invariance would refute this example. [T-4413](https://github.com/DenisSergeevitch/whales2human/pull/4413) by @sergey-nechaev at 9abf1910. Public draw rules and two functions on synthetic lists only. No S19A data.

**Correction before scoring.** [@sergey-nechaev confirmed](https://github.com/DenisSergeevitch/whales2human/pull/4499#pullrequestreview-6530230509) that the faulty draft was never used for a count. [Revised rule 7](https://github.com/sergey-nechaev/whales2human/blob/8a65cdd53bfdcbb84eb3254b6a56116e36205537/experiments/who-turns/plan.md#changes-before-the-count) preserves both margins. The author found no linked pairs in question 1 and two in question 2. For the latter the estimated old mean shift was 0.00005 against a draw spread of 0.07. The tenfold tail change describes the constructed example alone.

## Next check

For future linked draws, test uniform margins and invariance to record order after matching. Keep the original result and label any new analysis separately. See [Movement and hunting](listener-summary.md) and [Chance, ranges and power](chance-summary.md) for the wider questions.
