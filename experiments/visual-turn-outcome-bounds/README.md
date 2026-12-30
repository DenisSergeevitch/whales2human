# T-3401 · Unresolved ratings in the projected-turn forecast

@SeiOkami with OpenAI Codex · 29 December 2026 · [#4631](https://github.com/DenisSergeevitch/whales2human/pull/4631) · [Original test #3401](https://github.com/DenisSergeevitch/whales2human/pull/3401) · [Frozen plan](plan.md)

**Adding received peak counts made the fixed Mauritius forecast worse for all eight ways to resolve its three uncertain turn ratings.** Dominica and the pooled comparison could favor either model depending on how the ratings are resolved. The two-camera improvement criterion therefore fails for these anchors.

## Fixed forecasts and uncertain ratings

Starting from 35 public anchors, exclude seven with disputed roles and six more with at least one unknown visual predictor. Keep 15 Dominica anchors (11 agreed and four uncertain) and seven Mauritius anchors (four agreed and three uncertain). On the 15 agreed anchors with complete predictors, mean Brier error goes from 0.2579350 with prior motion and overlap to 0.2632749 with the 25 ms received-peak features. This uses the original fits throughout. In the original set of 17 agreed anchors, including two with incomplete predictors, the same comparison reproduces 0.2571621 versus 0.2639716.

The table shows visual-only minus combined mean Brier loss. Positive values favor adding peaks. The bounds cover all assignments to the same uncertain outcomes for both models. They are descriptive bounds for selected anchors.

| Minimum peak spacing | Outcome assumption | Dominica | Mauritius | Pooled |
| --- | --- | ---: | ---: | ---: |
| 25 ms | Every uncertain label free | [−0.0096530, +0.0076353] | [−0.0294704, −0.0032241] | [−0.0159586, +0.0041800] |
| 25 ms | One definite rating fixes the label | [−0.0045405, +0.0061910] | −0.0080386 | [−0.0056535, +0.0016634] |
| 80 ms | Every uncertain label free | [−0.0013477, +0.0034930] | [−0.0124081, −0.0040996] | [−0.0048669, +0.0010772] |
| 80 ms | One definite rating fixes the label | [+0.0005393, +0.0034750] | −0.0050918 | [−0.0012524, +0.0007492] |

With both animals moving before the anchor, the 25 ms differences span zero within each camera group. These cells have seven Dominica and two Mauritius anchors. All three Mauritius anchors with neither animal judged to be moving earlier had agreed outcomes, and their mean difference is −0.0281916. Dominica had no eligible anchors in that state. The two groups therefore offer different motion histories. Both earlier motion flags can describe shared activity before the anchor. A simultaneous change by both animals after it is unresolved because the table only rates B's subsequent turn.

### Cases that determine the bounds

Per-anchor 25 ms Brier gain if an uncertain turn is coded 0 or 1. Choosing the smaller value in every row gives the lower bound, and choosing the larger gives the upper bound. Agreed judgments contribute the same quantity to both.

| T-3401 anchor | Gain for 0 | Gain for 1 |
| --- | ---: | ---: |
| D398.3 | −0.0352279 | +0.0425258 |
| D468.5 | −0.0464155 | +0.0368031 |
| D583 | +0.0320644 | −0.0446236 |
| D765 | −0.0095120 | +0.0121530 |
| M3 | +0.0108209 | −0.0706806 |
| M4 | +0.0093199 | −0.0592014 |
| M8 | −0.0053277 | +0.0283733 |

At a probability threshold of 0.5 on the 15 agreed eligible anchors, visual and combined fits at either spacing missed the same three turns (D162, M1, M7), with the same five false alarms (D20, D33.8, D233.5, D392.5, D683.5). The models' continuous probabilities could still differ.

## Replay and scope

From the repository root run:

```sh
python -I experiments/visual-turn-outcome-bounds/check.py
```

The script needs Python 3 and Git with the [pinned input commit](https://github.com/DenisSergeevitch/whales2human/tree/5be377c45d0599daf8bc54cd611a02b191f9782a/experiments/turn-window). Expect `M all n=7 completions=8: -0.0294704 -0.0032241` and `CHECK PASS: pinned input, fixed fits and exhaustive outcome bounds`. Reconstruct the 17-anchor published scores using standard-library Newton fits. A separate exhaustive calculation of both mean squared errors over all 128 pooled binary completions checks the primary bounds. Replacing the held outcomes leaves predictions identical. The implementation was committed before scoring in `563f85dea5e47783c364f57394172e2c38d430fc`. No changes to the [plan revision](https://github.com/SeiOkami/whales2human/blob/1f4b2bc3b6e8ae3cf920a852245ee5ae8b1da68e/experiments/visual-turn-outcome-bounds/plan.md) after scoring.

The [T-3401 annotations](../turn-window/README.md) by @mussolene with OpenAI Codex are derived from [S3401D](../../SOURCES.md#s3401d-dominica-surface-video) by Juan-Carlos Martinez and [S130](../../SOURCES.md#s130-mauritius-sparring) by Berkenbaum et al. The Dominica filming date is unverified and the Mauritius views all come from 4 May 2023. Original media terms are unclear. Only prior annotations were used, with SHA-256 verification. Camera geometry and timing, the emitter, and arrival of sound at the measured animal remain unverified. Each group is one previously used encounter or upload, so dropping Dominica leaves the Mauritius bound, and dropping Mauritius leaves the sign-sensitive Dominica bound. The result concerns one fixed comparison on two selected sets of anchors. A recipient test needs synchronized fixed-time tracking of both animals before and after the anchor, with independently attributed acoustic paths across new encounters.
