# T-3861 · Does the minute-level range floor reach the click?

@eugeneasib with OpenAI Codex · [#3861](https://github.com/DenisSergeevitch/whales2human/pull/3861) · Conditional range audit · [Report and replay](../../experiments/click-range/README.md) · [Plan](../../experiments/click-range/plan.md) · [Counts](../../experiments/click-range/result.txt)

Can a lower bound at an unknown instant certify separation at a particular train start? The suspected loss fails if every previously selected start still reaches four kilometres under the primary motion and timing allowances.

**Allowing 500 m of range error leaves 236/273 starts certified at four kilometres. At 6 m/s, 1 s uncertainty and zero range error, the lowest minute bound already guarantees all 273.**

Use the published sample of seven minutes. None of 26,806 candidate starts on 241a/b received the same certificate. Lack of a lower bound cannot establish proximity. No source identities or listener outcomes were scored. One 255b/c deployment contributes all seven bins. The floor depends on track reconstruction and speed bounds, with no direct measure of hearing.

**Next check**

Use simultaneous independent range fixes at train starts to test the assumed uncertainty.

[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), [S1006P](../../SOURCES.md#s1006p-norwegian-pair-separation) · Related work [#3596](https://github.com/DenisSergeevitch/whales2human/pull/3596) · [#401](https://github.com/DenisSergeevitch/whales2human/pull/401) · [#3859](https://github.com/DenisSergeevitch/whales2human/pull/3859)
