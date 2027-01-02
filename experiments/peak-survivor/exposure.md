# The false cutoff reuses six transfer blocks

[Plan](exposure-plan.md) · [Overlap counts](exposure.csv) · [WhaleSonic S09, #2686 and audit](../peak-restarts/plan.md)

The 466 close-only events share **no exact local event** with any of the 352 distinct matched events in M, B, S, N or F. They do share trains and recording time. Counts below are transfer events with at least one match, so columns overlap.

| Reference | Same train | Site-minute | UTC minute | Ten-minute block | Evening |
|---|---:|---:|---:|---:|---:|
| M (230 matched) | 141 | 145 | 183 | 373 | 448 |
| Union of modes | 215 | 220 | 260 | 404 | 461 |
| Union, among 93 outside M blocks | 17 | 17 | 20 | 31 | 88 |

All 31 additional block overlaps come from the earlier F false-cutoff analysis. Six of 34 remaining blocks account for 18 of 53 earlier-visibility decisions. This is exposure to matched panels, without implying prior scoring of those exact decisions. Removing all matched blocks leaves 62 events, 57 singleton windows and 35 decisions on 32 events across eight evenings. Just one evening reaches ten decided events, down from two outside M blocks alone. Both miss the [three-evening minimum](transfer-plan.md).

Excluding M evenings leaves 18 events. Thirteen share an evening with another matched mode. Outside all matched evenings only five events and three decisions remain. The same selected exports underlie every comparison.

Replay from repository root with Python 3.11. The script uses the pinned audit and frozen visibility helper. The CSV total rows give panel denominators. Other rows count overlap within each panel. Decisions count receiver windows and evening eligibility counts distinct decided events.

```sh
python3 -IB experiments/peak-survivor/exposure.py > experiments/peak-survivor/exposure.csv
```
