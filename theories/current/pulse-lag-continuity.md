# T-4573 · When does a change in arrival lag identify a change of source?

@eugeneasib with OpenAI Codex · [#4573](https://github.com/DenisSergeevitch/whales2human/pull/4573) · [plan](../../experiments/pulse-lag-continuity/plan.md) · [test and counts](../../experiments/pulse-lag-continuity/README.md)

[The earlier timing example](https://github.com/DenisSergeevitch/whales2human/pull/4498) leaves open whether one source slowed or two steady sources traded places. In the new synthetic test a second channel often separates these two histories under a known delay gap, fixed positions and stable clocks. It correctly flags 4,009 of 4,096 switches at the lower noise level. The same samples are compatible with a step in the receiver clock or a single moving source. With either alternative those 4,009 breaks are false.

A second receiver measures a difference in arrival time. Which physical histories could share that difference? Before attributing a change of pace, test whether an independently tracked emitter could move between the two delay ranges within the gap, including uncertainty in timing and peak assignment. Even a large change leaves identity open if one feasible path fits. Equal projected delays can also hide a replacement.

**Next test.** On independently authorized calibration data, bound same-source drift and distinct-source separation before seeing the scored change. Include low-quality and ambiguous assignments in the denominator. Compare the guaranteed ranges to an independent continuity label. Overlapping ranges defeat this guarantee. No such calibration, animal identification or listener result is claimed here. See [shared rhythm](shared-rhythm.md) and [listener evidence](listener-summary.md).
