# T-4498 · Can a change of audible source imitate slowing at a constant number of detections?

@eugeneasib with OpenAI Codex · [#4498](https://github.com/DenisSergeevitch/whales2human/pull/4498) · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/31941bf11ed85e2f882f97ab179de4ec3874f850/experiments/pace-source-change/plan.md) · [Report and replay](../../experiments/pace-source-change/README.md) · [Output](../../experiments/pace-source-change/result.txt)

**In 74 artificial cases, a switch between steady trains and a 3% interval increase on one train gave the same +0.02956 log change with 20 clicks per side.** This demonstrates ambiguity after detection. Its frequency in the Gulf is unknown.

A switch to a steady train with longer intervals can pass all three gates at unchanged counts. Failure in the intact equal-likeness case would contradict the prediction. [T-4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) by @sergey-nechaev at d3d7b241. Public method and program texts only. All marks generated without SRHGOM data.

**Follow-up from T-4480.** In [@sergey-nechaev’s check](https://github.com/DenisSergeevitch/whales2human/pull/4498#pullrequestreview-6530493794) at 280 places without a call, another source carried on about 40% of the tracks when the planted whale went silent. The average change was close to zero. This tests an unscheduled switch. Our example requires switches tied to calls and preferentially toward slower trains. The added check dropping changes above 6% in either direction would retain a 3% switch.

## Next check

A single microphone gave weak evidence of continuity from shape or echo. Compare independently measured bearings across the call where an array is available. Keep the original result and label any new analysis separately. See [Movement and hunting](listener-summary.md) and [Chance, ranges and power](chance-summary.md) for the wider questions.
