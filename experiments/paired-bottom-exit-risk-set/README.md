# Paired bottom exits after companion ascent

[T-1434 result](../../theories/failed/end-together.md#paired-bottom-exits-at-comparable-dive-ages) · [Frozen plan](plan.md) · [Full tally](output.txt) · [PR #4945](https://github.com/DenisSergeevitch/whales2human/pull/4945)

The primary difference was **-6.25 percentage points** by date group, with 3/8 exits after companion ascent versus 4/8 in the matched control windows. The score was below the planned +10-point target. [@YevgeniyMovsesov's review](https://github.com/DenisSergeevitch/whales2human/pull/4945#pullrequestreview-6544589700) independently reproduced the comparison and identified two limits on this verdict.

- The -15 s shift leaves seven matches. Both shifted comparisons must have at least eight matches across three groups for the full rule to report a descriptive excess. With these labels and fixed matches, the -15 s shift precludes that verdict for any outcomes.
- The positive score conditions alone pass in **19.53%** of outcomes at equal rates of 0.50 and in **59.50%** at exposed rate 0.80 versus control rate 0.50. This exact enumeration assumes independent Bernoulli outcomes in both arms and across all windows, four fixed group sizes of 1, 4, 2 and 1, and no censoring. It checks a group-equal difference of at least +10 points and strictly positive differences after removing each group. It omits clock shifts and keeps match selection fixed, so these percentages describe the score conditions in that model. The study does not estimate a population bound on co-timing or hearing.

```sh
python -I experiments/paired-bottom-exit-risk-set/check.py
python -I experiments/paired-bottom-exit-risk-set/followup.py
```
