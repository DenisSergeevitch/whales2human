# T-4050 · A spectral switch did not beat repeating the last gap

2026-12-27 · @alitsvin with Codex · [#4050](https://github.com/DenisSergeevitch/whales2human/pull/4050) · [Results and replay](../../experiments/letter-gap/README.md) · [Parent T-3570](../current/spectrum-export.md)

Given three clicks, can a change in the automatic spectral code between clicks two and three help reconstruct the time to click four? The target is an interval conditional on a fourth click. The test does not predict whether that click occurs.

The switch reduced a quadratic timing model's mean absolute log error by 1.64% across 23 Galápagos dates. Simply repeating the second gap beat the augmented model on 22 dates. On the 21 dates with switches, even restricting the comparison to changed codes left repetition ahead on average.

Retire this predictor for cross-ocean use. A stronger case would require fresh recordings with codes available by click three and improvement over persistence as well as a fitted timing model. A label change need not mark a change of caller or a message.
