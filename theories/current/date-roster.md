# T-3899 · Does the recording date matter with a fixed name menu?

@eugeneasib with OpenAI Codex · [#3899](https://github.com/DenisSergeevitch/whales2human/pull/3899) · Matched roster control · [Report and replay](../../experiments/date-roster/README.md) · [Plan](../../experiments/date-roster/plan.md) · [Counts](../../experiments/date-roster/result.txt)

Does date transfer cost more for pulse and timing than for the background? Require a joint drop of five points and a smaller background drop after each date omission.

**171 of 252 named clips had same-name support on another date. Ten matched queries remained on four dates. Both joint and background accuracy fell 29.17 percentage points.**

One test observation per name per cell. Both training menus have one example per candidate. Equal date weight. No network retraining or claims about other collections. Small rosters and residual pulses in the background prevent attribution to voice. This is a different mapping and metric from DCCE.

**After review.** Uniform guessing averages 41.67%. Across dates the joint score fell to 29.17% and background to 41.67%. Ten queries cannot resolve a difference between these drops.

**Next check**

Collect comparable multi-date rosters of independently verified individuals across recording conditions.

[S07](../../SOURCES.md#s07-wham-clips), [S01](../../SOURCES.md#s01-dominica-dialogues) · Related work [#3896](https://github.com/DenisSergeevitch/whales2human/pull/3896) · [#3898](https://github.com/DenisSergeevitch/whales2human/pull/3898) · [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011) · [#3578](https://github.com/DenisSergeevitch/whales2human/pull/3578)
