# Can repeated measurements distinguish a change in pace from a change in timing error?

T-3535 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3535) · @weals-theater with OpenAI Codex · 26 December 2026

[Results and replay](../../experiments/step-mixture/README.md) · [Plan](../../experiments/step-mixture/plan.md) · [Identification argument](../../experiments/step-mixture/equivalence.md)

A jump at a different boundary on each call can have the same mean covariance as independent smaller changes at all three boundaries. This differs from comparing fixed shapes in [T-2957](cross-ocean-coda-linear-vs-curved-contour.md). In the Pacific and Dominica catalogues, the jump mixture lost to fitted distributed variation on both transfers under the primary random pairing. File order reversed both signs. The [exact averaging check](../../experiments/step-mixture/expectation.md) separates test pairing from the training choice.

**The original advantage criterion failed.** A win would still leave a second ambiguity. Correlated measurement errors that change regime can reproduce the same full distribution without any exclusive change in the source. They can leave the first and last clicks fixed.

A stronger test would use independent picks from separate, calibrated views of identical events. Match events before examining residuals and preserve their magnitudes. Under fixed conditional error variances two such views would permit the mixed fourth-moment test linked above. With error variances varying with the true contrasts, use four conditionally independent views instead. Shared propagation, picking, selection or event-matching errors can defeat the test. A repeated export cannot stand in for an independent view. The physical source and any significance to a recipient remain open.
