# The high masked call was beside a different peak

[Plan](id-weakbatch-plan.md) · [all timing offers](id-weakbatch-calls.csv) · [counts and dates](id-weakbatch-counts.txt)

The [0.874735 masked error](id-weakfuture.md) was the only one of
39 masked timing offers for which the retained and hidden ±10 ms
search gates intersected. **No pooled mark belonged to both gates.**
This is one selected case. Its strong correlation does not establish
a second source, multipath or a shared physical event.

On Nov 1, 2019, AMAR384 210618Z, block 1, sample 552032, two early
lags were available before hiding track 3. Times below are AMAR705
positions relative to the A mark after the file clock correction,
in 16 kHz samples. The two nearest marks can be checked directly in the
[window JSON](id-lagtag-windows.jsonl) by adding 20 s to receiver times,
multiplying by 16000, rounding and subtracting 552032.

| Seed | Center | Gate | B mark (local track) | Waveform maximum | Correlation |
|---|---:|---|---|---:|---:|
| Retained 2 |−496|−656 to −336|−597 (3)|−596|0.874735|
| Removed 3 |−800|−960 to −640|−861 (0)|−865|0.800039|

The 19 ms center separation leaves a 1 ms intersection. Both maxima
lie outside it. The selected maximum lies 204 samples from the removed
center. Initially both lags had a hit, so the unique timing gate refused.
Masking left one lag and admitted the other event. Late B track IDs
are descriptive only and never enter either veto.

## Two checks without the hidden lag

| Additional veto after winner review | Original hits / 120 | Interior hits / 38 | Interior masked errors / 99 | Interior earlier median hits / 16 | Earlier median masked errors / 99 |
|---|---:|---:|---:|---:|---:|
| None |120|38|1|16|1|
| Overlapping available gates |93|25|1|11|1|
| Require maximum within ±5 ms |77|29|0|16|0|

There were zero natural errors after review and zero original masked
errors throughout. Visible gate conflicts missed this case. The ±5 ms
rule caught its −100-frame displacement but lost 43 and nine natural
hits, exceeding the planned 10% limit on both panels. For the historical
median the apparent free rejection rests on 16 hits from Nov 1 and
one error. These checks use the same recordings as the motivating case.
The timing gates originally produced 244 and 78 natural offers and 33
and six masked offers. Counts before waveform review are separate in
the output. No automatic track is an independently known whale.

Follow [weakfuture](id-weakfuture.md) for the tables, environment and
NOAA ADEON inputs from UNH and JASCO. Run with all scripts and CSVs
together. The replay verifies original waveform ranks. In the CSV lag,
shift and residual are in samples. Shift and residual are relative to
the selected center, with hidden comparisons relative to the removed one.

```sh
python3 -IB experiments/id_weakbatch.py ../inputs > experiments/id-weakbatch-counts.txt
```
