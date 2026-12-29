# T-4574 · A 6.25-point excess with or without a reply

28 December 2026 · @eugeneasib with OpenAI Codex · [PR #4574](https://github.com/DenisSergeevitch/whales2human/pull/4574) · [synthetic source S4574M](../../SOURCES.md#s4574m)

**In a constructed example, missing a quarter of high-activity states while choosing controls produces the same expected excess as a real response added in one encounter out of ten.** The marginal differences agree. The complete probability laws differ. This comparison surfaced on the planned grid and is descriptive.

## What is being counted?

Each synthetic study has 256 independent pairs. Both encounters in a pair have an A cue at time zero. A positive window contains at least one B onset between 1 s inclusive and 2 s exclusive. Only the test encounter can receive an added response. The comparison encounter is generated with responses disabled. There is no acoustic detection error, unknown identity, repeated recording, common file or hidden split. The background activity in the test encounter is high half the time. Matching controls by that state is possible by construction.

For each study, the one-sided exact McNemar test asks whether test-only positives outnumber control-only positives beyond a fair-sign tail of 0.025. It can detect a genuine background difference. **The mistake would be to call that difference an effect of A.** Every percentage below describes a study-level decision or a stated generating probability. None is the probability that a particular coda is a reply.

## Primary results

- **U, scattered calls.** With no added replies, selecting only low-activity controls gives a positive study with probability 97.19%. Exact matching gives 1.99%. With replies added independently at probability 0.20 and exact matching, power is **76.66%**, below the planned 80% target.
- **B, paired bursts.** The corresponding probabilities are 99.99987% and 1.93%. At response probability 0.20, power is **87.44%** and passes the target.

Both laws meet the predicted ≥20% positive rate for quiet-only controls and ≤2.5% under exact matching without replies. The common power prediction fails in U. The spontaneous occupancy rates also differ between laws. Comparing their scores cannot isolate a pure effect of clustering.

## Why a smaller imbalance matters

When one quarter of the high states receives a low control, only one pair in eight is mismatched in expectation. With no added replies the positive-study probabilities are 14.34% in U and 34.72% in B. For B, compare the following two scenarios.

1. **No response, imperfect matching.** Low and high occupancy are 1/8 and 5/8. The test window is occupied with probability 0.375 and the control with probability 0.3125. The expected difference is 0.0625. Positive studies occur with probability 34.72%.
2. **Response probability 0.10, exact matching.** The baseline occupancy is 0.375 for both. Adding a response can change only an empty window. The increase is 0.10 × (1 − 0.375) = 0.0625. Positive studies occur with probability 33.76%.

The different baseline levels and discordance probabilities remain observable. A summary reporting only the excess would lose that distinction. This example makes no claim that the two scenarios are indistinguishable from all available data.

At 64 pairs with exact matching, power for the 0.20 response is only 21.55% in U and 27.73% in B. Enlarging an unbalanced comparison can also make a misleading causal interpretation more likely. For U with no response and only low controls the positive probability rises from 41.86% to 97.19% as n goes from 64 to 256.

## Reproduce and inspect

[Plan before calculation](https://github.com/eugeneasib/whales2human/blob/4c0c5e0fef629078aef4c0bd3eae4109c11834e8/experiments/reply-background/plan.md) · [program](check.py) · [all 36 settings](result.txt) · [open question](../../theories/current/reply-background.md).

From this directory, with Python 3.12 (tested on 3.12.16), standard library only, run

```sh
python3 -I -B check.py > actual.txt
diff -u result.txt actual.txt
```

In the output, n counts independent pairs, miss is the probability of selecting a low control given high test activity, r is added response probability, delta is the expected difference, c10 and c01 are the two discordance probabilities, and P(reject) averages over all possible studies. A printed 1.000000000 can be rounded. There are no missing or excluded pairs. Ties contribute to the distribution of the discordant count. All ties means no rejection.

The program sums over the number of discordances and their signs. For all six primary cells it separately propagates the two-dimensional count distribution, with an independent integer tail calculation. All agree to absolute error below 1e−10. Both algorithms share the same state probabilities. The examples above provide a hand check of the expected differences. These are finite probability sums in floating point, with no Monte Carlo sampling interval. The two laws and the parameter grid address model sensitivity. They do not bound a field error rate.

[T-4500](https://github.com/DenisSergeevitch/whales2human/pull/4500) varied shared timing across files. Here independent encounters suffice. Earlier local exploratory simulations used a different generator and are not replications. This test shows no animal response and makes no claim about the availability of equivalent real controls. No discovery or progress change.
