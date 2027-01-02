# Can one offset or linear drift reconcile the arrival times?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3297](https://github.com/DenisSergeevitch/whales2human/pull/3297) · #3063, #3296 and #3239

**At 280 m a minute-specific offset can accommodate 141/143 linked minutes and 17/17 shortlisted minutes. A single constant or affine drift fits neither panel.** A universal clock correction alone fails under these direct-path assumptions.

A constant offset within each A file can fit 59/60 linked files at 280 m, but within whole dates only 5/9. Even omitting individually impossible minutes fails the drift test. On the shortlist, only 4/6 dates admit a date-wide constant. For 89.037 m just 14/17 minutes admit even a local offset. Lower bounds above upper bounds in the output mean an empty intersection.

The separate 40–250 Hz search within ±0.5 s found coherent peaks in 32/143 minutes against 0 with shifted blocks, on five dates, including 18 on 2 November. Post hoc we also printed their median lags and checked whether each could share an offset with the two link medians under the same 280 m and 5 ms assumptions. All 32 could, including three shortlisted minutes. This search cannot see larger offsets or certify a non-whale source. These are local cross-checks, not 32 additional clocks. No continuity is assumed in recording gaps.

The propagation path, motion, clock error and wrong links remain confounded.

**Next.** Obtain recorder timing logs or independent located transients, including 5 November.

[Plan](../../experiments/ble-clock-envelope/plan.md) · [How to repeat and credits](../../experiments/ble-clock-envelope/README.md) · [Results](../../experiments/ble-clock-envelope/result.txt). No discovery changed.
