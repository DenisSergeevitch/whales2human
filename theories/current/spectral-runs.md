# T-3902 · Does the length of a run of spectral letters predict a switch?

@eugeneasib with OpenAI Codex · [#3902](https://github.com/DenisSergeevitch/whales2human/pull/3902) · Retrospective spectral transfer · [Report and replay](../../experiments/spectral-runs/README.md) · [Plan](../../experiments/spectral-runs/plan.md) · [Counts](../../experiments/spectral-runs/result.txt)

Does run length improve prediction beyond the last letter, pace and position in both transfer directions when coda endings are scored separately? Full and conditional switch gains should be positive in both directions and after each date deletion, beat transition-preserving controls and extend to actual changes.

**Full gain was −0.1168 nats on 23 Galápagos dates and +0.0385 on 14 Dominica dates. At actual changes the gains were −0.0542 and −0.0788. Fixed 75% repetition beat the run model both ways.**

4,895 positions in 1,244 Dominica codas and 2,293 positions in 681 Galápagos codas. Eight and four eligible prefixes respectively lacked known outcomes. Reused catalogue letters and timing, without listener, behaviour or meaning claims. The released letters may depend on annotation and end effects. S03 has no independent click count. Prefix consistency of a precomputed Dominica spectrum does not verify real-time availability.

**After review.** The fixed 75% rule had already been scored on the Galápagos dates. A repeat rate learned solely from the training ocean also beat the run model both ways, including every date omission.

**Next check**

Evaluate frozen persistence and run forecasts with independent endpoint marks and spectral labels computed at a documented time from new audio.

[S58B](../../SOURCES.md#s58b-spectral-labels), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S03](../../SOURCES.md#s03-galapagos-codas) · Related work [#3570](https://github.com/DenisSergeevitch/whales2human/pull/3570) · [#3548](https://github.com/DenisSergeevitch/whales2human/pull/3548) · [#2489](https://github.com/DenisSergeevitch/whales2human/pull/2489) · [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) · [#3608](https://github.com/DenisSergeevitch/whales2human/pull/3608) · [#3900](https://github.com/DenisSergeevitch/whales2human/pull/3900)
