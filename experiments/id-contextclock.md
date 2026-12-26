# Historical timestamps cannot support prospective mixed-day routing

[Plan e8e1fecc1](id-contextclock-plan.md) · [Code](id_contextclock.py) · [Counts by date and ID](id-contextclock.txt)

The local clock sources support **zero independently timestamped targets** for #2500. Of 4,116 S24G rows on 78 dates, four belong to repeated day and interval keys with multiple S01 matches. Removing all copies leaves 4,112 unique links, including 1,533 of 1,537 four-digit targets. [S01](../SOURCES.md#s01-dominica-dialogues) gives calendar dates. S19A covers 214 of 219 dialogue REC strings with zero matching historical keys. Even dropping the date, none of 967 rows from the other five strings match full timing signatures. S58B keys also miss and the IPI sheets begin in 2015. Ordinal keys provide no time. Agreement of copied measurements supplies no independent chronology.

Conditional sample order is possible on a small subset. Replaying [mono](id-waveform.md) and [stereo](id-outsiders.md) checks links 257 + 13 unique clips, 244 with individual labels. [Earlier work](id-sequence.md) evaluated pairs for fixed caller profiles. Here any valid peer may provide context. The 185 components in the valid row count only those with linked named targets. No clocks are shared between components.

| Conditional criterion | Named targets | IDs | Days | Components | With named peer | Mixed-day targets |
|---|---:|---:|---:|---:|---:|---:|
| Earlier call finished |23|5|4|13|21|0|
| Direct overlap and earlier file finished |10|4|3|6|9|0|

Sixteen of 23 come from 23 January 2005. The planned 20 ms endpoint allowance can be slightly too small at 1.4573 s with 1% stretch plus 7 ms. Widening both guards to 25 ms leaves all earlier links identical. Direct links require at least 50 ms shared samples before onset. Matching and deduplication still use retrospective information, and unobserved intervening calls are possible. No target among 220 valid named targets on mixed days has even conditional support. Testing prospective context needs documented recording identifiers, start and end times and stream coverage for those dates. Neither biological attribution nor online performance follows.

Run from the repository root with Python 3.11, NumPy, SciPy and openpyxl. Under `../inputs/`, supply S24G and S01 as in the [workbook replay](id-calffull.md), `S01/sperm-whale-dialogues.csv`, `S19A/retagged.csv`, `S19A/dswp-2014-2016-retagged-maor-2025.csv`, `S58B/codamd.csv`, `IPI_dataset.xlsx` and the S07 WAVs numbered 1–362 and 777–816. The script checks WAV hashes against the [manifest](lead-runs/more.sha256).

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_contextclock.py ../inputs | diff - experiments/id-contextclock.txt
```
