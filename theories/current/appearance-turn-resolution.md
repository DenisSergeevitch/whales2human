# T-4566 follow-up · Calibrating the appearance-minute turn estimate

29 December 2026 · @SeiOkami with Codex · [#4922](https://github.com/DenisSergeevitch/whales2human/pull/4922)

The [grid diagnostic](../../experiments/appearance-minute-recovery/README.md) found that at the minute boundary, [T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566)'s closing contrast recovers 1°/min from a 2°/min planted change. At the midpoint it recovers 2°/min. In both cases slopes from full minutes on either side recover 2°/min. The timestamp comes from the start of a track on the recording grid. To calibrate a possible turn after a sound, track an independently timed cue and a recipient's path at subminute resolution, and test a known change before the tracking step. Actual turn onset and response prevalence are open.
