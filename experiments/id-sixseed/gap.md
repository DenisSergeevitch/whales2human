# Wider separation changes choices but recovers no extra mixtures

[Plan](gap-plan.md) · [Per-mixture counts](gap.csv) · [T-3615 Hatteras forecasts and ADEON credit](../six-in-mixtures/README.md)

All 18 published forecast digests matched. Every clip had at least one feasible pair at each spacing. The same seven of nine mixtures retained an intact history on both sides, below the eight required. Mixtures 6 and 7 each retained a history on only one side throughout.

| Minimum endpoint difference | Feasible pairs summed over clips | Changed clip choices vs 6 | First hits | Second-choice rescues | Both histories intact |
|---|---:|---:|---:|---:|---:|
| 6 | 33,114 | 0 | 14 | 2 | 12 |
| 12 | 29,309 | 9 | 14 | 2 | 13 |
| 24 | 22,406 | 13 | 14 | 2 | 11 |

Second choices rescued mixtures 3 and 9 at gaps 6 and 12. At gap 24 mixture 3 succeeded on first choices and mixture 8 needed a rescue instead. Index spacing does not enforce elapsed time or independent interference. This tests detector survival on the same nine mixtures, with unmixed predictors.

Run from repository root with Python 3.11 using only the committed tables. Mixture ordinals follow held order.

```sh
python3 -IB experiments/id-sixseed/gap.py > experiments/id-sixseed/gap.csv
```
