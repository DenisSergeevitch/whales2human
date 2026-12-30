# Earlier Watkins years as calibration for the third-click forecast

The median from all earlier Watkins years gave **33.44 ms** mean absolute error versus **32.64 ms** for the fixed Dominica median on **1,073 codas across 10 dates in five years**. It beat the fixed median in four of five years but missed the planned 5% overall gain. The median from the previous observed year alone gave **32.56 ms**. On these rows, both local medians and the fixed median beat the original opening-shape forecast, which gave **123.52 ms**.

[Parent T-44](https://github.com/DenisSergeevitch/whales2human/pull/44) · [Plan before scoring](https://github.com/SeiOkami/whales2human/blob/e131e594fec7bee72f02ac7dbae90def6e6836f0/experiments/watkins-past-year-median/plan.md) · [#4834](https://github.com/DenisSergeevitch/whales2human/pull/4834)

## Which years carried the comparison?

The two local forecasts use only earlier years. They start after 412 eligible annotations on four dates in 1981 and 1983. The 1,551 distinct rows included 66 codas with fewer than five clicks. The score uses the remaining 1,073 on later dates. Each date has equal weight within its year and each scored year has equal weight.

| Year | Dates | Codas | Fixed Dominica error (ms) | All earlier years (ms) | Previous observed year (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1984 | 2 | 209 | 37.09 | 36.88 | 33.48 |
| 1987 | 1 | 44 | 39.57 | 39.44 | 40.19 |
| 1990 | 4 | 657 | 26.75 | 31.60 | 30.15 |
| 1994 | 1 | 74 | 26.87 | 26.79 | 27.06 |
| 1995 | 2 | 89 | 32.94 | 32.47 | 31.95 |
| **Equal years** | **10** | **1,073** | **32.64** | **33.44** | **32.56** |

The all-earlier median lowered absolute error on 438 codas and raised it on 635. Gain, defined as fixed minus all-earlier error, was **−0.79 ms**. Leaving out one scored year at a time gave **−1.11 to +0.22 ms**, a descriptive range. Omitting 1990 from scoring alone gave the +0.22 ms gain. Removing 1990 from both scoring and future calibration gave **−0.97 ms**. Rounding archive outcomes to the nearest 5 ms before fitting and scoring gave **−1.00 ms**. The grid is a sensitivity check because the physical accuracy of the annotations is unresolved.

The forecast is conditional on two further annotated gaps in the same coda. These reused dates share archive and annotation practices. A next check would compare the fixed source and recent local medians in a separately annotated catalogue with verified click timing and a complete record of which clicks were measured.

## Replay

Use the pinned [S19 IDcallR v2](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas) table credited to Hersh, Gero, Rendell and Whitehead and WHOI Watkins. Supply the original CSV locally. The deposit lists no separate dataset license. The analysis publishes original code and aggregates. Run both commands from the repository root with Python 3 and Git available.

```sh
python -I experiments/watkins-past-year-median/score.py IDcallR_SpermWhaleCodas.csv
python -I experiments/watkins-past-year-median/check.py IDcallR_SpermWhaleCodas.csv
```

The independent checker uses integer masses for weighted quantiles and decimal arithmetic for losses. It verifies all five yearly forecasts and scores, the verdict and sensitivity gains. Expect `Independent match: 1073 codas, 10 dates, 5 scored years` and `Earlier archive 33.437368 ms vs fixed Dominica 32.644087 ms`. The scorer verifies the pinned input digest and matches day membership counts to the original published Git object.
