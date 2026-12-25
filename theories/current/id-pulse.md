# Within-click delays and catalogue ID

T-1399 · [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Do multiple delays add to timing on held dates?

On six held dates the 2–5 ms profile scored 72.12% versus 73.64% for one nearest delay with half credit on ties and 72.49% for 5–8 ms. No demonstrated advantage for the extra delays or the chosen window. **Exploratory only. Pulse spacing contributed to the catalogue labels.** Test across receivers with independently localized calls and unknown animals.

Exploratory analysis of reused recordings. Related work [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) · [#615](https://github.com/DenisSergeevitch/whales2human/pull/615) · [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) · [#768](https://github.com/DenisSergeevitch/whales2human/pull/768) · [#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247) · [#1395](https://github.com/DenisSergeevitch/whales2human/pull/1395).

[Plan](../../experiments/id-pulse-plan.md) · [Evidence and replay](../../experiments/id-pulse.md)

**After review.** @yesetsissenov suggested the [nearest-median check](../../experiments/id-pulse.md#stronger-single-delay-comparison-after-review).
@DenisSergeevitch highlighted the weak timing baseline. The original
linear timing score of 38.84% barely exceeded constant 5560 at 37.86%.
[Nonlinear timing checks](../../experiments/id-pulse.md#nonlinear-timing-models-after-review)
reduced the profile gain to 9.39 percentage points for one nearest
neighbor and 9.16–12.15 for three random forests.
