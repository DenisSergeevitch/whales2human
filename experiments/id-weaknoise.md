# Signal level alone did not reproduce waveform review on the original dates

[Plan](id-weaknoise-plan.md) · [all calls](id-weaknoise-calls.csv) · [file, date and omission counts](id-weaknoise-counts.txt)

At the same file quotas, the chosen lag's cross-array waveform
correlation kept all 120 correct on the original panel. B peak over
local RMS retained 114 correct, including 72 shared with correlation.
It replaced 48 hits with 42 other hits and six outside calls.

| Rank | Original hits / 120 | Outside / represented errors | Interior hits / 38 | Outside / represented errors |
|---|---:|---:|---:|---:|
| Correlation |120|0 / 0|38|0 / 0|
| A peak |110|6 / 4|37|1 / 0|
| B peak |113|7 / 0|36|1 / 1|
| A peak / RMS |108|9 / 3|37|1 / 0|
| B peak / RMS |114|6 / 0|36|1 / 1|
| Lower of both ratios |113|7 / 0|36|1 / 1|

On the original dates (Oct 30–31 and Nov 5, 2019) the lower ratio
retained 16/20, 45/45 and 52/55. After omitting each supported date
correlation retained at least three more hits and at least three fewer
outside errors than each ratio rule. On the other dates, all errors
were on Nov 1. Removing that day leaves 9/9 for every method, so the
planned advantage did not replicate. The [timing gap](id-weakmask.md)
already got 38/38 there.

The initial timing gate refused 66/286 represented and 98/122 outside
queries on the first panel, then 23/99 and 23/25 on the second.
Review kept floor(half) of issued calls per file. The strengths use
the same A and B waveform support without consulting the maximizing
lag. No background RMS was zero. Background windows may contain other
events. Ranking differs from these specific level controls, but signal
quality can still influence correlation. This comparison does not
separate causal mechanisms or establish individual identity.

## Replay

Follow [weakmask](id-weakmask.md) for both audio folders, dependencies
and original review CSVs. Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
Run with the scripts and tables together in experiments

```sh
python3 -IB experiments/id_weaknoise.py ../inputs > experiments/id-weaknoise-counts.txt
```

The script verifies waveform scores and retained ranks against the
saved decisions, checks hashes and regenerates the calls CSV.
