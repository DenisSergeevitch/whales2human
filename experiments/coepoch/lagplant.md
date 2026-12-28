# The delay check loses both planted test copies at 10 ms jitter

[Plan](lagplant-plan.md) · [Code](lagplant.py) · [Counts](lagplant.csv)

The [transfer](transfer.md) supplied three distinct test pairs with
a compatible printed pulse match. Only Northeast Channel 2023 and
Georges 2023 passed the original timing requirements. Northeast Channel
2024 had no eligible trial. No additional shared test pair remained
after deduplication. The basic synthetic control passed on **two pairs**.

| Replacement for the second stream | Test recovered /2 | Development recovered /7 |
|---|---:|---:|
| Exact +250 ms | 2 | 7 |
| Gaussian jitter SD 2 ms | 2 | 7 |
| Same draws scaled to SD 10 ms | 0 | 0 |
| SD 2 ms, retain with probability 0.6 | 1 | 6 |
| Thinned plus original second stream | 1 | 7 |
| Shuffled gaps (negative flags) | 0 | 0 |

All trials were eligible except one thinned copy in each panel.
Adding background restored eligibility at Georges without recovering
the delay. The original size requirement and normalization by the
smaller stream make thinning and adding background different tests.
All positive flags were within 5 ms of the planted delay. The CSV
separates the two development pairs with compatible pulse spacing
from five other shared pairs. Development totals repeat the 2022
rows and must not be added again.

The altered lists were clipped to their common span before the
[unchanged half-split test](lag-plan.md). The first stream supplied
the copy and its fixed random seed. Each perturbation used a single
draw per stream. Artificial insertions bypass detection, echo removal
and tracking. They cannot establish natural delays, field sensitivity,
independent replication or identity.

## Replay

Follow [the input hashes](lag-inputs.txt) for @lemonleks'
[#2986 exports](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
and [the source credits](../recheck-company-identity/plan.md)
for UNH, JASCO, NOAA NCEI, @abarsegov and @SeiOkami. With NumPy,
DuckDB and the pinned Git history, run from the repository root

```sh
python3 -IB experiments/coepoch/lagplant.py "$INPUTS"
```

The optional second argument locates the directory containing lag.py.
