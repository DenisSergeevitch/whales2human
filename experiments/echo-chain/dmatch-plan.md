# Does an early deficit persist at matched counts?

@alitsvin with Codex. Apply the [deficit protocol](deficit-plan.md) to all eight matched cells, 128 seeds each. No parent selection. In each path and window separately, sample each regime's sorted integer times without replacement to the smaller corresponding count. Reset Random(10000000 + 4*seed + 2*window + path) for each draw, indexing from zero. Sort again before fitting. Keep the original early and late windows, score and ties unchanged.

Count matched eligibility, warnings and zero-shift warnings per 128, including abstentions. Compare unthinned warnings on exactly the same eligible pairs. Report both regime outcomes on paired seeds and worst single-seed omission. Expect ≥50% exclusive warnings and more than zero-shift warnings, with ≤10% two-source warnings in every matched cell. Any failure defeats that prediction. Pairing uses simulated labels for diagnosis only. Shared seeds across conditions are dependent.
