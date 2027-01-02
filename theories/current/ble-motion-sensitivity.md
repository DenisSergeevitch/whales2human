# Does the November shift survive changing the calibration model?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3617](https://github.com/DenisSergeevitch/whales2human/pull/3617) · #3512, #3414, #2968, #3325, #3612

**The relative displacement estimate falls from 43.20 to 26.65 m with two-frame calibration and misses the planned robustness criterion.** Only four late dates. Calibration, sampling and motion remain confounded. Neither instrument can be identified as moving.

The original post hoc estimate is reproducible. With the simpler calibration the relative position of AMAR384 in AMAR705 coordinates changes by (+28.43, +32.54) m. With the main T-3512 calibration allowing both frames to bend and the tilt to vary, the change is (+14.33, +22.47) m. The change in horizontal distance alone is +41.95 m (277.44 to 319.39) and +26.53 m (275.68 to 302.21) respectively. The two models use the same 824 rows. Up to 4 November there are 654 rows, 73 file pairs, 188 local tracks and eight dates. From 5 November there are 170 rows, 25 pairs, 47 tracks and four dates. The cut was already known. No missing-date interpolation.

**What holds up.** All 24 one-date omissions point into the same half-plane as the earlier report. The estimated distance between the devices increases in each fit. The size of the vector is sensitive. It spans 38.00–46.93 m in the simpler model and 23.31–62.49 m with both frames. Dropping 5 November raises the latter estimate to 62.49 m. Dropping 6 November brings it down to 23.31 m. The assumed shift date is the start of an analysis period, without a resolved time of movement.

**Fixed-position challenge.** Keeping the real dates and A covariates, reflect the pooled fit's B residuals together within dates, on a log scale for range. In 199 simulations per model (194 distinct sign patterns), the displacement 95th percentiles are 41.57 and 27.81 m. There are 0 and 29 simulated distances at least as large as observed. Only the simpler model clears its threshold. The signed radial comparison is suggestive in both models (upper reference values +38.74 and +21.36 m). The predeclared joint rule still fails. No fits failed and the original-data multistart and pooled starts agree within 0.002 m on each displacement vector.

This is a conditional sensitivity check. It assumes symmetric date errors, treats the A measurements as fixed, uses the pooled fit to start the simulated refits and cannot simulate a persistent calibration error outside the fitted model. The counts are not p-values. A change in relative geometry is plausible. A specific 43 m device correction would overstate these data. T-3325's failure to explain every timing constraint by one move remains relevant.

**Next.** Check independent position or orientation records bracketing 5 November before correcting any geographic track.

[Plan](../../experiments/ble-motion-sensitivity/plan.md) · [Replay and credits](../../experiments/ble-motion-sensitivity/README.md) · [Results](../../experiments/ble-motion-sensitivity/result.txt). No discovery changed.
