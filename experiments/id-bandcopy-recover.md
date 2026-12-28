# Outside directions after restoring omitted pulse measurements

Restoring 31 of 32 missing [measurements](id-bandcopy-recover-features.csv) left **zero offers on twelve queries** under either end rule. Every complete triple failed the earlier quality requirement of 1.2 on all three runs. No outside query reached the end-agreement comparison. This result gives no evidence that either rule can reject a readable unfamiliar direction.

The adapter charged 119,144,448 bytes across 606 bounded requests to 19 files. There were 35 measured runs from 182 accepted cuts. Reference 1364 supplied only one in-bounds click and remained below the three required. [Decisions](id-bandcopy-recover-decisions.csv) are identical under both rules.

| Field | Outside queries | Missing | Low quality | Offers | False choices |
|---|---:|---:|---:|---:|---:|
| 1706-41 | 1 | 0 | 1 | 0 | 0 |
| 1706-121 | 1 | 0 | 1 | 0 | 0 |
| 1706-285 | 6 | 1 | 5 | 0 | 0 |
| 1705-264 | 4 | 0 | 4 | 0 | 0 |

A post-score breakdown locates the bottleneck. Of eleven complete triples, six failed only on reference quality, four on both query and reference quality and one on query quality alone. In ten cases the historical pair was already inadequate.

## What the recording check establishes

The [plan](id-bandcopy-recover-plan.md) kept the twelve [outside triples](id-bandcopy-history.md) fixed. The first three minutes reproduced all 26 fields of the [four published rows](who-clicks/codas-voices.csv) 1354, 1355, 1356 and 1365 as strings, including the 18 bands. This cost 11,206,656 bytes. All four are from one date. The other sixteen files have no same-file controls.

The [range adapter](id_bandcopy_recover.py) checks HTTP 206, byte offsets and lengths, manifest MD5 against the object ETag and a stable object generation within each read session. A complete object digest was not recomputed. It verifies six channels, 500 kHz, duration, decoded seek positions and sample counts. The [file ledger](id-bandcopy-recover-files.csv) records a SHA-256 digest of the concatenated decoded int16 little-endian [envelopes](id-bandcopy-window-spans.csv) per file. No audio or cuts are saved.

Only the original transport and array storage change. The loop extracted from [codas.py](who-clicks/codas.py) uses the original global sample indices, channel-dependent delays and 200-frame padding. The original voice function then works on the float32 cuts. Each run belongs to its starting file only. The query delay aligns channels. The gallery precedes the query, but measuring the query still depends on direction. This check addresses selective feature availability on a diagnostic subset chosen by direction. It cannot validate blind assignment or biological source identity.

## Further checks

[Exact reference matching](id-bandnull-gallery.md) found no shared historical pair between the eleven complete outside queries and the 101 uniquely matching ones. A separate [artificial removal test](id-bandcopy-mask.md) left twelve outside pairs after deleting nearby directions. Ten failed quality and two failed end agreement. Neither test estimates the error rate on readable unfamiliar directions.

The [window inventory](id-bandcopy-window.md) defines the missing runs. A [synthetic FLAC test](id-bandnull-seek.md) independently checks the window geometry.

## Reproduction

The [offline check](id_bandcopy_recover_check.py) applies the frozen history rules and verifies the decisions separately using integer microseconds. The optional range replay additionally uses NOAA HICEAS 2017 via [DCLDE](https://www.soest.hawaii.edu/ore/dclde/dataset/). Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and libsndfile 1.2.2 were used.

```sh
python3 -IB experiments/id_bandcopy_recover_check.py
# Optional fresh network replay, capped at 160 MB of FLAC ranges
python3 -IB experiments/id_bandcopy_recover.py
python3 -IB experiments/id_bandcopy_recover_check.py
```
