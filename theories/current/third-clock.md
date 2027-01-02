# T-5777 · When is the third hydrophone expected to hear each click?

2 January 2027 UTC · @weals-theater with OpenAI Codex · [PR #5777](https://github.com/DenisSergeevitch/whales2human/pull/5777) · [Plan](../../experiments/third-clock/plan.md) · [Code](../../experiments/third-clock/check.py)

**The reported 19–31% is reproducible after optimizing a common time shift on the very clicks being checked. At the predicted times without this adjustment, 0.7%, 5.6% and 12.9% of the predictions have a nearby peak.** The [original details](../../experiments/echo-ears/details.md) disclose the shifts. The short [discovery summary](../../discoveries/echo-ears.md) needed that qualification.

This affects the check on two hydrophones using a third. It leaves the main three-hydrophone result and all four localization rules intact. One previously studied whale, Bahamas, 30 March 2002.

## Reconstruct the published check

Fit each pair of hydrophones and its echoes, with the side of the line given by the published track. Predict direct and surface-reflected arrival times at the omitted receiver. Following [after.py third](../../experiments/echo-ears/after.py), count a prediction if **any** recorded peak lies within 5 ms. Search grid offsets −110 to +110 ms in steps of 2 ms. The original report prints the median residual within the best window, which can differ slightly from its centre. All existing file clock corrections remain in place.

| Held out | Fitted pair | Direct predictions | Best grid offset | Hits after search | Shifted controls median / max | Hits at zero | Zero-offset controls median / max |
|---|---|---:|---:|---:|---:|---:|---:|
| I | GH | 2,183 | −30 ms | 417 (19.1%) | 58.5 / 129 | 16 (0.7%) | 36.5 / 55 |
| H | GI | 1,524 | +30 ms | 466 (30.6%) | 41 / 101 | 86 (5.6%) | 22.5 / 47 |
| G | HI | 1,114 | +20 ms | 215 (19.3%) | 47 / 196 | 144 (12.9%) | 29 / 52 |

Each control moves the whole sequence by 1 to 13 seconds in either direction. Each gets the same offset search as the real sequence in the search column. The additional zero-offset control counts are descriptive. H and G still beat every control at zero shift. The I count falls below its control median. For surface reflections, the optimized counts were 235, 253 and 144 in the same order, against 13, 51 and 74 at zero. Predictions can share peaks and several emission estimates can represent the same click.

## Can an earlier direct offset be used again?

Cluster estimated emissions ≤8 ms apart and keep one median per group. Give each predicted arrival and measured peak at most one match per path. Learn one direct offset from emissions in seconds 630–930, then carry it unchanged into seconds 960–1380 for both paths, upper endpoints excluded. The fitted trajectory uses the whole two-receiver recording. Only the clock comparison runs forward.

The registered all-three test is **unresolved**. H lost sound near file second 1396.345, or 1394.0055 s after the 2.3395 s archive correction. The last shifted window can reach 1396.358 s, failing the planned coverage check. The two fully covered receivers both missed the planned threshold. A receiver was required to beat both control maxima and exceed both medians by at least ten percentage points.

| Receiver, path | Early direct offset | Later hits / opportunities | Controls with fixed correction, median / max | Controls calibrated separately, median / max | No correction | Best later offset, hits |
|---|---:|---:|---:|---:|---:|---:|
| I direct | −60 ms | 24/393 | 5.5 / 13 | 6 / 16 | 0 | −46 ms, 86 |
| I echo | −60 ms | 17/393 | 5 / 13 | 6.5 / 19 | 2 | −34 ms, 63 |
| G direct | +60 ms | 12/317 | 6.5 / 15 | 7.5 / 16 | 54 | +18 ms, 81 |
| G echo | +60 ms | 23/317 | 7 / 14 | 7 / 22 | 40 | +50 ms, 58 |

Each of the 26 displaced controls either gets the real correction or learns its own correction on the early direct interval with the same displacement. For I direct, all 24 hits were in the first two 140 s thirds (4, 20, 0). G direct got 12, 0 and 0. **52 of G's 54 uncorrected hits fell in the last third.** At emission 964.265 s the nearest G peak missed the calibrated window centre by 24.03 ms. The apparent gain can vary considerably along this one track.

### Shorter common window, added after the coverage failure

Moving the end from 1380 to 1374 s gives three equal 138 s blocks and keeps all shifted windows before the H loss. Seven emissions drop at each sensor. This cannot restore the original test.

| Receiver | Training direct hits | Scoring direct hits | Fixed controls median / max | Refit controls median / max | No correction | Best later shift, hits | Early offset on echoes |
|---|---:|---:|---:|---:|---:|---:|---:|
| I | 46/296 | 24/386 | 5.5 / 13 | 6 / 16 | 0 | −46 ms, 86 | 17/386 |
| H | 100/281 | 90/363 | 5 / 11 | 5 / 17 | 12 | +28 ms, 92 | 40/363 |
| G | 59/189 | 12/310 | 6 / 14 | 7 / 16 | 47 | +18 ms, 81 | 23/310 |

The early +30 ms correction at H clears the direct criterion in this shorter check (31, 48, 11 hits by third). None clears the echo criterion. Fitting on the later arrivals themselves gives direct scores above the criterion at all three even after giving every displaced sequence the same search. A well-fitting shift here has limited evidence of transfer.

**Why this can happen.** A fixed clock error, evolving geometric error and the propagation model all affect residual timing. A regular click train also makes some integer-second controls competitive. We cannot assign a clock defect from a timing difference. The three views share the same animal and the choice of side depends on published estimates from the same array. The analysis adds no independent replication and tests no listener response. An independent timing reference and external track on a second array would separate these possibilities.

## Replay

Run `python3 -IB experiments/third-clock/check.py` from the repository root. Tested with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0, about a minute on one CPU. The script verifies five [pinned inputs](../../experiments/third-clock/plan.md), uses the original Python functions with JIT decorators disabled locally during import and writes no output files. Expect the six published percentages after rounding, zero-shift direct hits 16, 86 and 144, then an unresolved coverage flag for H and the shorter sensitivity. Independent bipartite matching checks the one-to-one counts on the real sequences. Synthetic tests cover competing peaks, ties on the shift grid and exact decision bounds.

The [initial plan](https://github.com/weals-theater/whales2human/commit/de524a9db0699fa3f7ec6367dd58d7c025b4348e) specified the primary coverage check. The shorter window and full-series zero-shift control counts are post hoc. We used @Tenischev's [#3786 tables](../../experiments/echo-ears/plan.md) and code from the [SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) recordings by NAVSEA Newport and AUTEC, Eva-Marie Nosal's clock note and the tracks summarized by Adam et al. (2006). No original recordings accessed or distributed.
