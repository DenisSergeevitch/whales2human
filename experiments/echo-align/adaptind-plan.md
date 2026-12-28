# Independent replay of early adjustment

@alitsvin with Codex. Reproduce [the frozen adaptation comparison](adapt-plan.md) after the earlier unequal-path failure. Same spent S07 day, 200 ordered pairs, known windows. This tests early adjustment under constructed drift and lower late signal quality. No new animal, identity or behavior claim.

Use #3118 inventory and original fixed calibration scenes only. Verify the pinned manifest and all 219 clips. Independently generate all four specified paths with the stated coefficients and parity, drift shifts and sign. Use PCG64(712771) once in pair order, direct then delayed per click, sharing noise across paths, both late levels and replacements. Swap clean A inputs before the destination filter. Retain all denominators.

Fit separate channel ridge models over causal shifts 0–32, penalty 0.001 times mean column energy. Score with explicit independent ±60-frame shifts and average absolute peak cosines. Compare mean late score to that score minus mean reciprocal early prediction score. Per method take 39th smallest fixed echo score among the 193 disjoint pairs, accepting equality. Count hits, both false classes, paired changes and extrema over every component omission without recalibration. Require both new shapes at 15 and 10 dB to meet ≥150 hits, ≤10 false per class and strict hit gains through every omission.
