# Receiver delay vectors improve on timing but miss waveform parity

[Plan cd645a87b](id-weakangle-plan.md) · [Decisions](id-weakangle-decisions.csv) · [Dates, files, conditional comparisons and omissions](id-weakangle-results.txt)

**Relative channel delays beat timing on transfer. The interior
panel fails the masked comparison.** On transfer the fractional
rule keeps 119 hits versus 104 at the same volume using absolute
timing residual. It admits one outsider and one masked query.
The advantage over timing survives each date omission. On interior
the fractional rule ties timing at two masked errors. All three
interior timing errors and all six mask challenges occur on Nov 1.
Removing that date leaves no errors to distinguish.

| Panel and rule | Hits / calls | Wrong represented | Outsiders | Masked calls | Lost hits |
|---|---:|---:|---:|---:|---:|
| Transfer timing gate | 216/244 | 4 | 24 | 33 | 0 |
| Fractional B delays | 119/120 | 0 | 1 | 1 | 97 |
| Integer B delays | 115/120 | 0 | 5 | 1 | 101 |
| Inter-array waveform | 120/120 | 0 | 0 | 0 | 96 |
| Small timing residual | 104/120 | 2 | 14 | 8 | 112 |
| Interior timing gate | 75/78 | 1 | 2 | 6 | 0 |
| Fractional B delays | 38/38 | 0 | 0 | 2 | 37 |
| Integer B delays | 38/38 | 0 | 0 | 3 | 37 |
| Inter-array waveform | 38/38 | 0 | 0 | 1 | 37 |
| Small timing residual | 36/38 | 0 | 2 | 2 | 39 |

One interior mask breaks perfect waveform rejection. On AMAR384
2019-11-01 21:06:18 UTC, sample 552032, the full timing gate abstains.
Hiding the true seed leaves seed 2 and a waveform score of .87473
above the file cutoff .64933. Its fractional delay distance of 6.534
samples fails the B review. Two different masked calls pass B review.
This single example cannot establish that combining rules helps.

## Support and selection

Use 286 represented and 122 outsider transfer queries and 99 and
25 respectively on interior. Mask each represented query once. The
timing gate leaves 231 distinct B times across 244 transfer calls
and 77 across 78 interior calls. The masked counts are 32 distinct
times among 33 and six among six. For each file retain the top half
rounded down of natural timing calls per method. Apply that lowest
retained key unchanged to masks. No mask outcomes enter calibration.

The fractional score ranks a hit above a called outsider with
probability .879 on transfer (three eligible files) and .903 on
interior (two). Against masks these rates are .893 (five) and .733
(three). Use all within-file comparisons before review, half ties
and equal file weights. Waveform rates are .934 and 1 against
outsiders, .937 and .644 against masks. Repeated comparisons are
dependent. Interior has just two outsider timing calls.

## Measurement and limits

Keep original [#1631](id-lagtag.md) timing links. Pool all late B
times without track IDs. Choose the closest B mark to the timing
winner, earlier on ties. Compare its three within-B channel lags
relative to channel 1 with coordinate medians from the linked
track before 10 s. All templates have at least seven marks.
The [plan](id-weakangle-plan.md) specifies filters and cuts.
Use the maximum signed normalized correlation on −8…8, leaving
endpoints, tied peaks and nearly flat peaks unchanged. Otherwise
interpolate a parabola through the maximum and its two neighbors.
Rank by negative Euclidean distance. This is a relative delay
proxy. All pooled marks passed offline tracking using the same array
and the labels are automatic local tracks. The masked cases reuse
these marks. No independent direction, animal or species is verified.

## Replay

Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1.
Use [#2327 score tables](https://github.com/alitsvin/whales2human/tree/ba311ad24b4b39bcfc14afe88f5be673c10ecb44/experiments)
in experiments and the original dual-audio and dual-interior FLAC
files under the second argument. Credit UNH and JASCO via
[NOAA ADEON](https://doi.org/10.25921/0ysj-0c90), [#1631](id-lagtag.md)
and [its extension](id-lagtag-extension.md). Last digits can vary
across numerical platforms.

```bash
set -eo pipefail
python3 -IB experiments/id_weakangle.py experiments ../inputs
python3 -IB experiments/id_weakangle_summary.py | cmp - experiments/id-weakangle-results.txt
git diff --exit-code -- experiments/id-weakangle-decisions.csv
```
