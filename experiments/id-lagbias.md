# A fixed waveform cutoff rejects the 33 calls made after hiding the timing seed

[Plan 8c9a79421](id-lagbias-plan.md) · [Frozen cuts 52dd112dc](id-lagbias-cuts.json) · [Natural](id-lagbias-natural.csv) · [Masked](id-lagbias-masked.csv) · [Counts and omissions](id-lagbias-results.txt)

**No counterexample on these recordings.** The original per-file
winner cutoffs retain 120/120 correct calls and none of the 33 timing
calls after masking. Only 33 of the 286 represented queries challenge
the waveform check. The timing rule already refuses the other 253.
Of the 33, four already produced a wrong call and 29 become callable
only when masking removes competing timing support.

| Method | Natural calls | Correct | Outsider | Wrong represented | Accepted masks of 33 |
|---|---:|---:|---:|---:|---:|
| Original timing gate | 244 | 216 | 24 | 4 | 33 |
| Winner waveform | 120 | 120 | 0 | 0 | 0 |
| Waveform margin with all rivals | 120 | 119 | 1 | 0 | 0 |
| Winner −500 ms | 120 | 108 | 9 | 3 | 14 |
| Winner +500 ms | 120 | 104 | 12 | 4 | 18 |
| Margin −500 ms | 120 | 105 | 12 | 3 | 15 |
| Margin +500 ms | 120 | 104 | 14 | 2 | 14 |
| Small timing residual | 120 | 104 | 14 | 2 | 8 |

## Per-file calibration and limitations

| A file UTC | Lowest retained winner | Strongest masked winner |
|---|---:|---:|
| 2019-10-30 10:06 | .6362 | .6206 |
| 2019-10-30 10:46 | .6090 | .5281 |
| 2019-10-31 09:46 | .7734 | .6466 |
| 2019-10-31 10:06 | .7266 | .3608 |
| 2019-11-05 17:46 | .7368 | .6477 |

Rebuild the pooled [#1631](id-lagtag.md) gate from integer timestamps
and all supplied seeds. The natural winner and three margin scores
reproduce weakrecover on every call. Use the channel 2 waveform at
the predicted lag, maximizing absolute Pearson correlation over ±160
frames. The [plan](id-lagbias-plan.md) specifies filters and cuts.
Freeze floor(half) of natural calls per file before masking, keeping
earlier times and then input order on ties. The cutoff is the lowest
retained score with these tie keys. Each masked trial removes the
true seed throughout the timing window while keeping signals, all
queries and B marks. Never refill a budget after masking.

The diagnostic margin uses all waveform rivals, including the hidden
lag. Without it only ten masked calls have another seed, all rejected.
The remaining 23 lack a margin, yielding a 0–23 acceptance bound.
Winner strength needs no rival. Removing all [lag conflicts](id-lagconflict.md)
without recalibration leaves 213 original calls and 26 masked. Winner
retains 109/109 hits and zero masked. Shifted winners admit 9 and 14,
timing residual admits 7. The three original dates contribute 20, 45
and 55 winner hits respectively. All date omissions preserve zero
observed winner errors.

The original 120 hits cover only 120/286 represented marks. The
cutoffs use the complete same-file distribution, including queries
later masked. Dependence across tracks, files and masks, the previous
selection of this test and the small number of genuine challenges
preclude estimating future error rates. A match means agreement with
an automatic A track. No whale identity was checked.

## Replay

[UNH and JASCO via NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
Credit #1060, #1152, #1600 and #1612 via [#1631](id-lagtag.md#replay).
Use the ten original FLAC files from the five pairs with transfer calls
in [the windows](id-lagtag-windows.jsonl). Their hashes are checked
against [the manifest](id-twoarrays.csv). Python 3.11.6, NumPy 2.3.5,
SciPy 1.17.1 and soundfile 0.13.1. Exact floating-point replay and
the frozen cut checksum may depend on the numerical platform.

```bash
set -eo pipefail
python3 -IB experiments/id_lagbias.py ../inputs/dual-audio | cmp - experiments/id-lagbias-replay.txt
python3 -IB experiments/id_lagbias_mask.py ../inputs/dual-audio | cmp - experiments/id-lagbias-results.txt
git diff --exit-code -- experiments/id-lagbias-*.csv experiments/id-lagbias-cuts.json
```
