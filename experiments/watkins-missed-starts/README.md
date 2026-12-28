# T-2879 · Missed starts on 81019

[Result and limitations](../../theories/failed/watkins-missed-starts.md) · [Plan](plan.md) · [Code](check.py) · [Expected output](result.txt)

Use Python 3.10+ from the repository root. Put these two unchanged files in INPUT. The script checks SHA-256.

- [located.csv](https://github.com/maxim-k/whales2human/blob/263a5afa1783f2bb9df65415340f29da1ada5aed/experiments/watkins-starts/located.csv) from #2823
- [clocks.csv](https://github.com/ponikarovskii/whales2human/blob/9a224fa134aab37dd9d3e5de34f42d7fa4485183/experiments/watkins-masters/clocks.csv) from #2762

```sh
python3 -I experiments/watkins-missed-starts/check.py INPUT
```

Expect 23 kept, 34 grouping failures and 16 other failures. Only six misses start in [330,510). Inputs are public derived tables on one date. No new audio or prediction of an ending.

[S1818M](../../SOURCES.md#s1818m-watkins-master-tapes) · William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. William A. Watkins and colleagues made the recordings. Non-commercial use only. [S28V](../../SOURCES.md#s28v-caribbean-repertoires) · Vachon, Hersh, Rendell, Gero and Whitehead (2022), coda annotations, CC BY 4.0. [@ponikarovskii #2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) produced the delay and source estimates. [@maxim-k #2823](https://github.com/DenisSergeevitch/whales2human/pull/2823) matched marked coda gaps to those times. These are reused derived measurements. No recordings or input tables redistributed.
