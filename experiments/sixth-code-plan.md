# Does timing help beyond the first five automatic labels?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Selected two questions from [50 plans](https://github.com/weals-theater/whales2human/tree/92849d7544da059ff29b9086e06ce9f4912a5601/experiments/cue-tests).
In [S03](../SOURCES.md#s03-galapagos-codas) the first score fell from
.146620 to .133253 (206 calls, 36 events, 21 dates) and the second
from .230615 to .223670 (91 calls, 35 events, 17 dates). Both screens
and prior work including #560, #639, #679 and #692 are known. No new
controls scored yet. Reusing these dates gives no independent confirmation.

At mark five, conditional on six or more, use the first five letters
of autovpkcodastr, the four intervening log gaps in seconds and log
elapsed time. Require a/i only, positive intervals throughout and
one more letter than gaps. Predict separately with one added cue.

1. A change across the first longest gap predicts a change from
   mark five to six.
2. Among mixed prefixes with at least one arrival at the minority
   in positions 2–5, longer mean log gaps leading to that letter
   predict the same minority at mark six.

Keep dates with ≥2 eligible rows per endpoint. Refit leaving out
whole dates, standardized training columns (population SD, unit
scale if below 1e−12), ridge penalty 10, intercept free. Clip to
[0,1]. Compare Brier within dates, then give each date equal weight.
Repeat both baseline and added fit with these extra baseline terms:
32 prefix indicators, four change indicators, trailing run length,
last-letter count, four indicators of first longest gap and log-gap
range. Compare also to the exact-prefix event rate shrunk by five
training cases at the pooled training rate. As a placebo keep the
entire stronger baseline fixed and compute the added cue at each
of four cyclic alignments of the raw intervals to letters, including
identity. Average losses over alignments. This tests specificity of
the cue and gives no randomization p-value.

Retire each cue separately if the stronger added fit fails to beat
any of the stronger baseline, prefix rate or placebo, or its average
coefficient is nonpositive. Advance for ≥1% reduction against each,
positive gains under each scored-date omission against all three and
positive gains on later dates using only earlier training dates
(minimum 30 training calls and five prior dates, five eligible test
dates). Otherwise open. Report errors, counterexamples and a
separate calculation. Verify mechanically that changing the hidden
suffix cannot change features on retained rows. Check whether source
metadata establish access to the five labels before mark six. Without
that evidence this predicts archive annotations only.
