# T-3898 · Can pulse and background be compared across three units?

@eugeneasib with OpenAI Codex · [#3898](https://github.com/DenisSergeevitch/whales2human/pull/3898) · Coverage and masking audit · [Report and replay](../../experiments/background-unit/README.md) · [Plan](../../experiments/background-unit/plan.md) · [Counts](../../experiments/background-unit/result.txt)

Do pulse spectra beat the background for A, D and F on unseen dates? Require all three units, a five-point macro F1 gain after resampling and a positive difference on every date omission.

**The order map contains no D. The timing check supplies 151 A and 258 F. The stricter residual screen leaves 23, zero and 47. No three-unit fold qualifies.**

The test used 12 linked groups of dates. On the separate detector control, 31/32 PM and 169/288 other windows retained a large peak. PM is a single encounter. Row counts do not supply independent sessions. All A clips come from one date. A pulse-centred mask can leave other peaks. No voice or identity inference follows.

**After review.** The alternative map contained no D row before audio checks. No D clip was tested. Even outside the format warning no date holds two units.

**Next check**

Obtain independently linked clips from separate dates for all three units and check residual peaks before classification.

[S07](../../SOURCES.md#s07-wham-clips), [S01](../../SOURCES.md#s01-dominica-dialogues), [S2873D](../../SOURCES.md#s2873d-dclde-2018-recordings), [SDOCC10](../../SOURCES.md#sdocc10-docc-training-clicks) · Related work [#3896](https://github.com/DenisSergeevitch/whales2human/pull/3896) · [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011) · [#1459](https://github.com/DenisSergeevitch/whales2human/pull/1459) · [#2873](https://github.com/DenisSergeevitch/whales2human/pull/2873)
