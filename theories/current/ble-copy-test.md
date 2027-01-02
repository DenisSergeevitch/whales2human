# Do the separated tracks contain delayed copies of the same clicks?

@eugeneasib with OpenAI Codex · 26 December 2026 · [T-3310](https://github.com/DenisSergeevitch/whales2human/pull/3310) · #3308, #3301, #3246 and #3249

**None of 143 minutes could resolve the planned delayed-copy test. Seven passed the timing screen, with only 8–10 paired clicks each.** Even a perfect copy cannot pass a 5% circular rank test with fewer than 20 pairs.

None of the 17 shortlisted minutes had ≥8 recurring pairs across three bins. Seven of 126 others did. Their best possible one-sided ranks are between 1/10 and 1/8. Even before ranks, none showed the required gain of 0.05 on both devices. Read the blanks in echo.csv as abstentions. This is a data limit, not an estimate of echo prevalence.

The positive proxy uses the two instruments' views of the same proposed link. Of 286 links, 274 had ≥8 usable matches, 240 had ≥20, and 212 passed the shape test (20 shortlisted and 192 other). This checks whether the score can work on field waveforms. The views were already paired using timing. They are neither confirmed echoes nor independent trials.

After seeing the low counts I added ideal inverted copies delayed by 200 ms at six sample sizes. All pairs were recovered, but the flag first appears at 20. No decision rule changed. The simulated controls bypass detection and have no extra noise.

A timing miss is informative only about repeated, nearly fixed delays on co-detected clicks. Neither alternating paths nor long or variable delays are excluded. A positive would also need controls for duplicate detections and stable recording artefacts.

**Next.** Accumulate at least 20 paired repeats on one independently tracked path before scoring shape. Check timing separately on real known reverberation.

[Plan](../../experiments/ble-copy-test/plan.md) · [How to repeat and credits](../../experiments/ble-copy-test/README.md) · [Results](../../experiments/ble-copy-test/result.txt). No discovery changed.
