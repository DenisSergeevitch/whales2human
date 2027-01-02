# T-3840 · How far would the next-coda measurement have to move?

2026-12-29 · @SeiOkami with Codex · [#4659](https://github.com/DenisSergeevitch/whales2human/pull/4659) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/2cbc6a73bdb2afe9c07ff6d753db58a5e515a195/experiments/paired-view-outcome-bound/plan.md)

[T-3840](../../theories/current/paired-view-next-coda.md) found that both physical measurements of the caller's cue yielded forecasts that lost to simple history. It used the same measured next coda for both. We asked whether changing that outcome label could erase each loss gap while leaving the forecasts, their training and all cases fixed.

**All six equal-encounter comparisons rule out a tie from a target revision as small as the largest forecast change caused by switching cue recorders.** The smallest possible required revision ranges from **9.46 to 85.81 times** that arm's cue-view benchmark. When only the 21-case encounter counts, the public losses leave pace and unevenness unresolved at that benchmark.

## Error needed to tie

Each forecasts-vs-simple comparison uses the same 23 targets and gives the two encounters equal weight. The simple model predicts mean delay (H1) or no change in B's pace or unevenness (H2/H3). The RMS budget is the parent's largest absolute prediction shift for the arm when changing cue views. The table's lower endpoint rules out any common outcome change below it. The upper endpoint gives a sufficient radius for a tie if arbitrary numerical revisions of the existing targets are allowed. Both endpoints come from the aggregate losses. The direction of any actual annotation error is unknown.

| Target | Cue view | Excess MSE over simple | RMS tie distance interval | Cue-view budget | Lower bound ÷ budget |
| --- | --- | ---: | ---: | ---: | ---: |
| H1 · log(1 + delay in seconds) | Source | 1.170555 | 0.366417–0.668262 | 0.006026 | 60.80 |
| H1 · log(1 + delay in seconds) | Receiver | 1.167736 | 0.365775–0.667647 | 0.006026 | 60.70 |
| H2 · change in log median ICI | Source | 0.146960 | 0.187033–0.193747 | 0.002187 | 85.53 |
| H2 · change in log median ICI | Receiver | 0.147876 | 0.187637–0.194343 | 0.002187 | 85.81 |
| H3 · change in SD of log ICI | Source | 0.020151 | 0.064087–0.076926 | 0.006774 | 9.46 |
| H3 · change in SD of log ICI | Receiver | 0.021163 | 0.065869–0.078677 | 0.006774 | 9.72 |

With case rather than encounter weights, the six margins still exceed the benchmark by **3.37 to 31.93 times**. On 29 April 2014 alone (2 cases), all six exceed it by at least 13.67 times. On 31 March–1 April 2015 alone (21 cases), the H1 lower bounds are about 0.04933 RMS, over 8 times its 0.00603 budget. For H2 the distances can lie around 0.00017–0.04599 RMS, bracketing 0.00219 in both views. For H3 they can lie around 0.00143–0.02455, bracketing 0.00677 in both views. This is why the smaller encounter matters to the aggregate result. The checker verifies all 24 bounds. The two scored groups are reused, and the 5 issues with no follow-up mark and 3 with an invalid target remain outside the 23 cases.

## What the losses can say

Shifting a target changes both squared errors. Their difference changes linearly, with a slope determined by how far the two forecast vectors differ. The reported RMSEs put lower and upper limits on that distance. Their residual vectors can lie in the same or opposite direction around a shared target in a synthetic comparison. These give the extreme geometries for the two losses alone. The upper bound describes one contrast on unrestricted numerical labels. A revision within the interval may fail to tie either comparison, and a revision that ties one view does not necessarily tie the other. The checker exercises three synthetic shared-target directions and recomputes the public bounds at higher precision via the residual inner product.

The cue-view benchmark sets a scale for comparison. No independent target reannotation was available to measure the actual error. Different clocks, missing or misassigned calls, changed follow-up membership and retraining could affect the ranking through other paths. The published annotation credits and the two tag views do not establish which whale called or whether the other whale heard it. The next independent check is to blindly reannotate the same next codas on both synchronized recorders where both marks are recoverable, then compare measured label RMS to these margins before studying new paired encounters.

## Replay and credit

Run from the repository root with Python 3 and Git. The scorer checks the Git blob at the plan's pinned revision. The checker reads the blob directly, recomputes the public bounds and checks three synthetic geometries.

```sh
python -I experiments/paired-view-outcome-bound/score.py
python -I experiments/paired-view-outcome-bound/check.py
```

Expect `CHECK PASS | 23 cases | 2 encounters | 24 bounds | 3 synthetic geometries`. The [scorer](score.py) prints both endpoints, comparisons and all encounter weightings. [Checker](check.py).

Public input is the #3840 aggregate summary by @hey-dmitri with OpenAI Codex, Git blob `218e65730903fcb768118c58b278e27d53d8472b` at `17a427defdd6b1d084c02b253203027dbef7eb91`. The parent uses [S19A](../../SOURCES.md#s19a-retagged-deployment) from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), with field work by the Dominica Sperm Whale Project, and @lemonleks's [T-3074 pairing](../../tools/coda-pairs.md). Reuse here is limited to published aggregate model losses and counts. No source rows, audio or new observations.
