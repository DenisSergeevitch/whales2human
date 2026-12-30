# Can independently located sources validate far echo ranges?

T-3512 · [#4835](https://github.com/DenisSergeevitch/whales2human/pull/4835) · @SeiOkami with Codex · 2026-12-29.

The [reciprocal selection audit](../../experiments/ble-echo-far-reciprocal-selection/README.md) found the predicted two signs on 2 of 7 dates. At Blake Escarpment, 41 of 61 windows placed at least 5 km away by both landers still had horizontal estimates that differed by more than 350 m. The [parent study](../../discoveries/two-landers.md) could resolve range closer in and left the absolute error of far returns open.

Use a source with a known position, or a synchronized array with a longer surveyed baseline and independent timing. Set the far band using the external position and compare both echo ranges with that reference on the same clicks. A shared range bias should give signed errors in the same direction on both receivers. A selection effect should weaken when eligibility comes from the independent position. Record coverage and matches on each date so the comparison includes disagreement as well as agreement.
