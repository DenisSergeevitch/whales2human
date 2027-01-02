# At a 50% threshold the six Norwegian probability updates add one false alert

T-5962 · [#5962](https://github.com/DenisSergeevitch/whales2human/pull/5962) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/825c87655fe2eb354ddc7bb3adde899f741d059e/experiments/entry-thresholds/plan.md) · [Analysis](../../experiments/entry-thresholds/analysis.py) · [Output](../../experiments/entry-thresholds/result.txt) · Related [#5279](https://github.com/DenisSergeevitch/whales2human/pull/5279), [#5330](https://github.com/DenisSergeevitch/whales2human/pull/5330), [#5701](https://github.com/DenisSergeevitch/whales2human/pull/5701)

The conditional update in the [Norwegian entry test](norway-entry.md) lowered squared probability error. At a threshold of 0.5 it changes just one decision, adding a false alert on sw17_182. For a higher threshold a useful range remains possible.

The endpoint is sampled depth at least 200 m over the next 15 minutes, starting at 22.5 m or shallower. For each marked minute moved across threshold h, the saving is y − h where y is the entry indicator. The other 12 of 18 marked minutes cancel. Each block has one eighth of the total weight, split equally across its marked minutes.

### What the summaries identify

The planned check compares all binary assignments to the published **difference** of two block losses. It leaves two assignments on sw17_182: both forecasts shift by nearly the same amount. At h = 0.5 the two give opposite gains of ±0.015625. No threshold improves strictly under every omission and both assignments. That is the result of the original screen.

**Correction after scoring.** An assignment must also fit the **level** of the baseline loss. Its two changed rows cannot contribute more squared error than all four rows together. Putting the non-entry first would require the untouched rows to contribute −0.417734 squared error. This is impossible by a wide margin. The surviving order is entry, then non-entry. All four changed rows on other blocks are entries.

### With that additional check

The non-entry moves from 0.29613 to 0.64142. Above that range all new alerts are correct. Under the printed probabilities, the intervals of strict gain that also survive deletion of any contributing block with fits held fixed are

- (0.650914789, 0.652231381]
- (0.702653199, 0.930811849]

Overall the update improves on 0.46541 of the unit threshold axis, loses on 0.23466 and ties over 0.29993. These widths need no prior distribution over costs. The narrower positive strip has little practical margin. The [disputed-mark analysis](entry-residual.md) concerns a changed label definition on a wider grid. The present calculation does not settle it or establish hearing by another whale.

## Replay and scope

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (Burslem, Miller and Isojunno) and [S148M](../../SOURCES.md#s148m-norwegian-minute-records) (Isojunno and the Norwegian 3S and earlier field teams) via @Billibonk’s #5279 folds and #5330 block scores. Recover all compatible event labels and compute alert cost differences. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/entry-thresholds/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/entry-thresholds/analysis.py
```

Compare with [the complete output](../../experiments/entry-thresholds/result.txt). Direct alert losses matched the linear calculation at every breakpoint and between them. Only one assignment fits both reduction and nonnegative remaining loss. Only six marked minutes change. These are retrospective recorder annotations under the original label rule.

**Next test.** Preselect the action threshold and alert cost on fresh tags with independent onset and label checks.
