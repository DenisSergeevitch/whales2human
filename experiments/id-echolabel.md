# The Pacific delay tables supply no independent echo labels for these pairs

[Plan](id-echolabel-plan.md) · [Code](id_echolabel.py) · [Counts](id-echolabel.csv) · @alitsvin with Codex

**None of the 16 close pairs passing the three-click screen in
[#3508](https://github.com/DenisSergeevitch/whales2human/pull/3508)
has a separately observed path label in these tables.** The audit
uses measurements from the same recordings. It cannot say which
pairs are echoes, how often the screen is right or who called.

## What the delay measures

All 1,260 [#2975 Pacific rows](distil-echoes/pacific_calls.csv)
join uniquely by deployment, filename timestamp and start to
[#3086 calls](who-calls-next/calls.csv) and [#2994 whole.csv](deep-callers/whole.csv).
All gaps agree. None joins [echoes.csv](who-calls-next/echoes.csv),
which covers 976 newly read calls. For previously read recordings
[#3086 work.py](who-calls-next/work.py) supplies whole.csv as
read-before.csv. The [place analysis](who-calls-next/place.py)
combines both tables. We count available delays before its later
pair exclusions. Its [screen](gulf-fast-start/score.py) supplies
a delay for 151 of the 1,260 calls.

The [finder](deep-callers/scan.py) applies the call screen before
measuring echoes. But [whale.py](deep-callers/whale.py) uses the
whole call to stack levels after each click. Its strong-echo rule
searches for other detected peaks sharing a delay across the call.
This can use the second row's very peaks and the held fourth click.
The exports do not isolate the contributing marks. Agreement with
these estimates would reuse evidence. Six passing pairs have at
least three additional clicks on each side beyond position four.
These are still selected by the same finder, and later positions
were already examined in [#3508](https://github.com/alitsvin/whales2human/blob/6a36bdccb4e414dd39c780e4ea27cd60ab0795c9/experiments/id-echocontinue.md).

| Sample | Pairs | Files | UTC days | Distinct calls with delay | Pairs with either / both delays | Earlier interval available |
|---|---:|---:|---:|---:|---:|---:|
| Starts under 0.5 s apart | 38 | 27 | 16 | 8/72 | 8 / 2 | 4 |
| First three delays consistent | 16 | 13 | 10 | 5/32 | 3 / 2 | 2 |

## Other intervals and receivers

Only two passing pairs had a qualifying earlier call ending 3–10 s
before the first start. These used two donors on two dates in two
files. Neither earlier delay was within 2 ms of the three-click lag.
This misses the ten-donor, three-date floor. Different calls could
come from different places. The interval gap separates the marks but
does not ensure independent processing of the surrounding audio.

By SHA-256 the [#3086 manifest](who-calls-next/recordings.csv)
contains 102 of the [122 recordings](distil-echoes/recordings.csv)
including all 27 near-pair files. These are repeated views of one
[bottom microphone](deep-callers/plan.md) per recording. No table
links the events to a synchronized second receiver. The
[2017 towed array](who-calls-next/direction.py) observed different
events. The near pairs span 2019, 2020, 2023 and 2024. Testing paths
requires separate arrivals linked to the same event, with clock
uncertainty and a way to distinguish direct and reflected paths.

## Replay

Credit NOAA Pacific Islands Fisheries Science Center and NOAA NCEI
for [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
and @Tenischev for the three source studies. This audit reads only
hash-checked derived tables. No audio or source rows are exported.
Python 3.11 standard library, from the repository root.

```sh
python3 -IB experiments/id_echolabel.py | cmp - experiments/id-echolabel.csv
```
