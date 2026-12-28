# Displaced matches concentrate around other detected events

[Plan 6805c98b0](id-weakdecoy-plan.md) · [Per-window decisions](id-weakdecoy-scores.csv) · [Dates, files, shifts and weighted rates](id-weakdecoy-results.txt)

**No displaced search with a fully unmarked waveform interval cleared
the original cutoff.** This covers 856 windows on 239 transfer queries
and 209 on 71 interior queries. Across all 16 shifts, at least one
window passed on 57/244 and 14/78 timing calls. A displaced cut can
contain a different pulse in a repeating train. The rates below are
conditional on already having a timing call.

| Displaced gate | Transfer passes | Interior passes |
|---|---:|---:|
| All | 86/3904 | 20/1248 |
| Pooled B mark | 72/576 | 15/102 |
| Dense peak only | 13/1913 | 5/756 |
| Neither within ±160 frames | 1/1415 | 0/390 |
| Neither throughout frames −192 to +287 | 0/856 | 0/209 |
| Includes a mark of the linked B track | 61/167 | 8/37 |
| Overlaps another original search | 50/578 | 6/136 |

Only rows two through four partition all searches. The lone transfer
pass with neither detection in the ±160 gate had a dense peak at
−161 frames (Oct 30, 10:06 file, A sample 205048, shift −375 ms).
Even this proximity cannot establish what caused the correlation.
Among queries passing the original waveform cutoff, 42/120 and 12/38
had a passing displacement. Counting only one observation per query
changes the question because there are 16 opportunities to pass.

| UTC 2019 | Passes | Queries with ≥1 pass | Strict unmarked passes |
|---|---:|---:|---:|
| Transfer Oct 30 | 20/672 | 17/42 | 0/154 |
| Transfer Oct 31 | 19/1472 | 17/92 | 0/329 |
| Transfer Nov 5 | 47/1760 | 23/110 | 0/373 |
| Interior Nov 1 | 14/944 | 10/59 | 0/162 |
| Interior Nov 4 | 2/80 | 1/5 | 0/17 |
| Interior Nov 6 | — | — | — |
| Interior Nov 11 | 4/224 | 3/14 | 0/30 |

Giving equal weight to eligible shifts within query, queries within
file, files within date and supported dates yields 2.68% and 1.82%
overall. Passing transfer gates reference 77 pooled event times,
64 distinct and ten reused, versus 15, 12 and three on interior.
Dense references are 100, 83 and 13 versus 25, 22 and three.
Events use file and B sample as key separately per stream. The
summary includes file and date support for each stratum. A blank
list does not establish silence. Reused events, shared instruments
and the automatic tracks preclude an independent false-positive
rate, source attribution or physical delay validation.

## Replay

Keep the natural timing seed fixed. Apply the lowest retained key
from floor(half) original waveform scores per file to each displaced
window. Use the same filter and ±160-frame correlation search as
[#2327](https://github.com/DenisSergeevitch/whales2human/pull/2327).
A shift moves B by 125 to 1000 ms in steps of 125 ms in either direction.
Classify by [#1631 pooled marks](id-lagtag-windows.jsonl) and the
[ungrouped channel 2 detector](id_crossmono_peaks.py) replayed on full
files and checked against transfer dense marks. Original waveform
scores, selections and published interior ±500 ms scores replay.

Use Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1
with [weakrecover and weakmask tables](https://github.com/alitsvin/whales2human/tree/ba311ad24b4b39bcfc14afe88f5be673c10ecb44/experiments).
Supply dual-audio and dual-interior under the second argument following
[#1631](id-lagtag.md). Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).
Last digits of correlations can depend on the numerical platform.

```bash
set -eo pipefail
python3 -IB experiments/id_weakdecoy.py experiments ../inputs
python3 -IB experiments/id_weakdecoy_summary.py | cmp - experiments/id-weakdecoy-results.txt
git diff --exit-code -- experiments/id-weakdecoy-scores.csv
```
