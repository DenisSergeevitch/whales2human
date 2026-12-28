# T-2910 · A one-sample channel delay lost 12 correct spans and gained 17 on the same 91 mixtures

**The one-sample skew did not cause the predicted net loss. All 1,158 peak matches persisted in count, while stereo spans rose from 43 to 48 of 182.**

We replayed [the interruption panel](https://github.com/DenisSergeevitch/whales2human/pull/2909)
with each perturbation separately. The clock test shifts channel two
after calibration. At 48 kHz one sample is 20.8 microseconds. The
predicted net loss fails. The mixture of clips 1032 and 605 is the
first to lose a correct span. Dropping 1150 leaves a net loss of five,
dropping 605 a gain of ten. Neither aggregate count demonstrates stable
per-source decisions.

**The planned four-sample check gave the predicted kind of loss.**
Delaying channel two by four samples (83.3 microseconds) reduced
correct stereo spans from 43 to 33 of 182. Of the original 43,
21 were lost and 11 new ones gained. The number of peak matches
remained 1,158. Both spans were correct in five mixtures, down
from ten. The failed prediction concerns a one-sample delay in
the specified channel.

**After scoring**, [the reviewer](https://github.com/DenisSergeevitch/whales2human/pull/2910#pullrequestreview-6508123032)
also tested the other channel and an intermediate delay. We replayed
both checks on the same mixtures. One sample on channel one gave
41 correct spans. Two samples on channel two gave seven. Both
retained 1,158 peak matches. To reproduce these diagnostics in a
scratch copy of `check.py`, use the same `lag` function and rerun
the `skew1` panel with `x[:,0] = lag(x[:,0],1)` or, separately,
`x[:,1] = lag(x[:,1],2)` in place of its original channel shift.
The plan and archived panel results are unchanged.

**Secondary diagnostics** use the original centers throughout.

* Half-amplitude copies at 6 ms give 42 stereo hits. At 30 ms there
  are 2,254 proposals for clicks, only 1,155 matched to 1,209 originals.
  Both edges and the assigned source agree for just 3 of 182 stereo
  spans and 0 magnitude spans. No pair survives intact. The longer
  delay exceeds the 18 ms picker exclusion and can create a new last
  peak. This is a deliberately added replica, not a measured echo.
* Ten and zero dB white noise give 44 and 40 stereo hits, a single
  shared noise draw per pair. Copying channel one gives 12. Removing
  the second pulse of B leaves 44. The original missing centers still
  count against peak recovery.
* At one quarter amplitude B, stereo recovers 34 spans. At one
  sixteenth it recovers 58 but **zero pairs** and only 562 peaks.
  Stereo micro F1 rises from 0.2464 to 0.3828 as the quieter sequence
  disappears. The number of pairs with both files right protects
  against reading this as improved separation.

None of the 43 stereo or 58 magnitude hits stays correct across every
panel. No operating point for field use follows. File reuse, clean
calibration, synthetic silence and a fixed detector limit this audit.
Gain cannot reproduce real propagation over distance. We have no
cross-population test, measured drift or independent range here.

## Scope and checks

An independent implementation reproduced all panels, the primary leave-file-out range and the zero all-stress survival count.

Test explicit rejection of delayed copies on mixtures with hidden offsets and noise, then on path-labelled recordings.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2910](https://github.com/DenisSergeevitch/whales2human/pull/2910). [Plan](../../experiments/clock-or-masking/plan.md) · [Replay and credits](../../experiments/clock-or-masking/README.md) · [All counts](../../experiments/clock-or-masking/result.txt).
