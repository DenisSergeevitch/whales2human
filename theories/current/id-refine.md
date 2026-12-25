# Interpolating exact pulse ties

T-1430 · [#1430](https://github.com/DenisSergeevitch/whales2human/pull/1430) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does sub-sample interpolation resolve ties beyond date and integer delay?

Mean accuracy rose from 73.64% to 80.67%, but all 999 conditional shuffles reproduced the gain. **The planned shuffle criterion failed. We judged the evidence inconclusive after scoring because no tie could exchange offsets across labels.** Seek both labels at identical delays on the same day with independent caller tracks.

Exploratory analysis of reused recordings. Related work [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) · [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399) · [#1411](https://github.com/DenisSergeevitch/whales2human/pull/1411) · [#1414](https://github.com/DenisSergeevitch/whales2human/pull/1414).

[Plan](../../experiments/id-refine-plan.md) · [Evidence and replay](../../experiments/id-refine.md)
