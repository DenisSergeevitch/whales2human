# T-2946 · Small stereo-delay gains fail the block-omission test

**The frozen rotation correction slightly reduced mean absolute error with both calibration schedules. Both gains reversed when the same 11-coda block was omitted, so neither panel passed the frozen decision rule.** This corrects the initial report, which used a different projection.

## Compare the same codas

The [first-commit plan](https://github.com/SeiOkami/whales2human/blob/ffdaba4666bed9f5688b9b3bdc29aa51a692ca10/experiments/recheck-local-stereo-rotation/plan.md) tests a gap left by [T-2946](https://github.com/DenisSergeevitch/whales2human/pull/2946). That study fit a relationship across blocks and picked the focal member in 43/50 pairs versus 49/50 by level. Here both methods start from the last clean focal coda in the same block. The correction adds the change expected from measured tag-to-body rotation. All data come from sw061b on 2 March 2015.

The [frozen plan](../../experiments/recheck-local-stereo-rotation/plan.md#inputs-and-measurement) forms column bases `T` and `W` for the tag and wearer and uses `(W @ T.T)[0, 1]`. The original dot product took `(W.T @ T)[0, 1]`. The corrected projection is used for both panels, the within-block displacement control, the motion offset check and the paired assignment.

Equal-block mean absolute error in µs, lower is better.

| Calibration | Codas / blocks | Last focal delay | Aligned rotation | Displaced orientation |
| --- | ---: | ---: | ---: | ---: |
| Other blocks, including later ones | 99 / 7 | 1.283725 | **1.283204** | 1.284754 |
| Earlier complete blocks only | 32 / 3 | 1.610243 | **1.608479** | — |
| Other blocks on the same 32 codas | 32 / 3 | 1.610243 | **1.608269** | — |

The retrospective correction beat carry-forward in two of seven blocks. The full-set gain was 0.000521 µs, and gains across single-block omissions ranged from −0.000691 to +0.000971 µs. The only reversal came from removing the 11-coda block with the largest gain. Omitting the largest block by count (27 codas) left 1.280665 µs for carry-forward, 1.279947 µs for alignment and 1.281773 µs for displacement. Alignment still beat displacement under every omission. Moving the pose one 10 Hz sample backward or forward gave aligned errors of 1.28320413 and 1.28320420 µs on the same 99 codas. The displaced errors were 1.28475430 and 1.28475426 µs, respectively.

The earlier-only correction beat carry-forward in one of three blocks. Its full-set gain was 0.001764 µs, and gains across single-block omissions ranged from −0.001248 to +0.003509 µs. Removing the same 11-coda block reversed the gain. This test uses archived focal labels and pose whose availability to a live system remains unverified.

## Coverage and pair assignment

The extractor measured 214 of 218 mapped clips and accepted 1,272 of 1,310 marked clicks. It rejected 16 competing marks, 13 clipped marks, eight poor correlations and one low peak. Of 107 measurable focal targets, eight lacked an earlier anchor. Another 67 lacked a slope from three earlier complete calibration blocks.

In the descriptive assignment task, 47 of the parent's 50 disjoint pairs had a shared past anchor and an eligible fit. Rotation, last delay and level agreed with the focal label in **45/47, 45/47 and 46/47**, respectively. Equal-block rates were 96.30%, 96.30% and 85.71%. The one level error is the only scored pair in its block, so it has greater weight in that calculation. The pair score is label agreement on two preselected candidates with one focal credit. [T-748](https://github.com/DenisSergeevitch/whales2human/pull/748) showed that the catalogue's focal labels track loudness. The stereo lag can shift with a changing sound path as well as with tag rotation.

## Sensitivity to the original projection

With `(W.T @ T)[0, 1]`, the original primary errors were 1.283725, 1.477327 and 1.709846 µs for carry-forward, alignment and displacement. The earlier-only aligned error was 2.232029 µs versus 1.610243 µs for carry-forward, and the retrospective fit on those same 32 codas yielded 1.457467 µs. This projection lost to carry-forward under every primary omission by 0.072 to 0.291 µs. Its aligned errors were 1.487153 and 1.486189 µs when moving the pose one sample backward and forward. Paired agreement was 44/47 for rotation, 45/47 for carry-forward and 46/47 for level.

## Verification and next test

The separate checker independently recomputed the three component products for the frozen projection and the original column dot product. Values agreed within 10⁻¹² at each evaluated onset and motion offset. A synthetic case distinguishes the matrix products by sign. For both projections, the checker also used direct Fourier evaluation and separate regression and aggregation to reproduce the extraction counts and every primary and earlier-only block’s mean error within 10⁻⁹ µs. Both implementations share the crop join and click screens. Perturbing later extracted lags, focal credits and projections left all 32 frozen earlier-only forecasts unchanged. The [replay guide](../../experiments/recheck-local-stereo-rotation/README.md) gives the inputs and commands.

Both panels had adequate coverage under the frozen thresholds. The correction failed the robustness rule on this reused deployment. An independent deployment with continuous stereo, synchronized pose and independently assigned emissions can test a correction calibrated before each call.

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3129](https://github.com/DenisSergeevitch/whales2human/pull/3129).
