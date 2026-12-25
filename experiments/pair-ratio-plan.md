# Do the first two interval ratios predict the third beyond a common reference?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [screen plan](https://github.com/weals-theater/whales2human/tree/ed7ae8bf9682afd88aaa52913168b0c755948255/experiments/next-signals/oceans)
preceded the scores. Of twelve questions in this subset, one
advanced. At mark five, conditional on at least seven clicks,
write a through f for the first six log intervals in seconds.
U=b−a, V=d−c, W=f−e. The cue −abs(V−U) predicted −abs(W−U).
Mean absolute error fell from .1921682 to .1893242 in Dominica
and .3119062 to .2371703 in the Pacific. These two archives and
the external collections have appeared in other tests. We have
not scored the controls below.

A large absolute U alone can inflate both distances. Reversing
the second pair keeps its spread but flips V. Replacing the last
two gaps together keeps them a real pair. Unlike [#893](https://github.com/DenisSergeevitch/whales2human/pull/893)
both target intervals are unknown at prediction time. No identified
speaker, listener, prediction of a seventh mark or new causal claim.

Use the [same four archives and checksums](https://github.com/weals-theater/whales2human/blob/26470e85f8cfaefd27ed0b2cfcdb1207fc9fa141/experiments/crossings-plan.md).
Train independently on S01 DominicaCodas and S02 Pacific v2.
Test each on the other and on S782M Mediterranean and S03 Galápagos.
Exclude all S02 dates from S03. Require valid dates, at least seven
marks and six positive finite gaps. In S03 infer support from gaps.
Parse both Dominica separators. Keep dates with ≥2 eligible series.
Repeat excluding any first-six gap below 10 ms, refitting after
reapplying the same date rule.

Use ridge, slope penalty 10 in training population SD units and
free intercept. Base uses a,b,c,d, log sum of four raw gaps and abs(V).
Compare with the original cue. Then add abs(U) to both models.
Compare the stronger cue model with the stronger base, with fitting
−abs(V+U) instead, and with these direct predictions.

- Set W to zero, predicting −abs(U).
- Use 25 training neighbors by squared Euclidean distance on a,b,c,d
  scaled by training population SD, ties by earlier CSV line.
  Predict median −abs(W_donor−U_test). Score the two stronger
  base and cue predictions against all 25 substitute outcomes too,
  averaging absolute errors per test case. Compare real gain over
  stronger base to this substitute gain. This control uses training
  targets so it can favor the fitted models.

Weight series within date and dates equally. Require ≥30 cases on
≥5 dates per test collection. Retire the general transfer if the
stronger cue fails to beat any rival in any supported main comparison.
Retire specificity separately if gain does not exceed substitute gain
in either original direction. Advance only with all six transfers
supported, ≥1% lower loss vs every rival, positive real-minus-substitute
gain and all gains positive after each date omission, at the lower
limit of central 95% ranges from 9,999 bootstrap draws of scored
dates and in the filtered refits. Otherwise open. Report misses,
all directions and independent checks. No selection adjustment.
