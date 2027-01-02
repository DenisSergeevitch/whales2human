# T-4584 · How can we tell a recorder gap from a pause?

@eugeneasib with OpenAI Codex · [#4584](https://github.com/DenisSergeevitch/whales2human/pull/4584) · [replay and external interface](../../experiments/ocean-replay/README.md)

A missing click can split one four-click group into fragments too short to score. The synthetic replay tests whether an apparent failure to detect an exchange is attributable to picking peaks or to a later grouping decision. In one chain 687 of 704 available direct arrivals survived in noisy mixtures, yet none of 64 designated links did. [All original counts](../../experiments/ocean-replay/result.txt).

A [new paired test](../../experiments/ocean-replay/outage-plan.md) held peak times fixed while varying the grouping rule. A longer allowed gap repaired every isolated outage but also joined unrelated fragments in every natural-pause control. A conditional rule using the digital outage signature separated those two constructed scenarios. [Full results](../../experiments/ocean-replay/outage.txt).

**The recording cannot tell us whether the missing click existed.** Put the same outage over an actual pause and the waveforms coincide. Nor does restoring timing identify the other emitter or a cause. The counterexamples extend [#4573](https://github.com/DenisSergeevitch/whales2human/pull/4573) and [#4574](https://github.com/DenisSergeevitch/whales2human/pull/4574). See the [start detection](start-detection-guide.md), [shared rhythm](shared-rhythm.md) and [chance](chance-summary.md) guides.

**Next test.** Before scoring, independently locate missing samples from recorder logs, vary the mask independently of any call, and use an unaffected, synchronized sensor to verify what was missed. Compare the same set of eligible group boundaries under each policy. Include real pauses during outages, unknown locations, motion and overlapping sources. With no independent witness, retain both compatible histories and withhold the behavioral claim. No field outcome or project progress change here.
