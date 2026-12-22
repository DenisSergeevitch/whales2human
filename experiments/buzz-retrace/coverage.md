# T-1265 · Coverage checks after the primary score

[Plan](plan.md) · [#1265](https://github.com/DenisSergeevitch/whales2human/pull/1265)

The frozen rule failed. Equal-deployment losses were .561584 for B,
.567091 for both histories and .566124 with timing. The second fit
matched 634 decisions, but they used only 520 distinct marked A minutes.
The same minute can appear first as recent and then as older. Also,
[S164F](../../SOURCES.md#s164f-double-deployments) flags detachment of
259a before completion of exposure.

Two post hoc checks on the saved forecasts, without refitting or changing
the verdict, will describe sensitivity to coverage. First keep only marks
used once. Separately drop decisions reaching within ten minutes of either
record edge on either tag (count from the first history boundary through
the last required depth). This arbitrary buffer tests dependence on the
edges. It cannot certify attachment. Report remaining windows and
equal-deployment losses.
