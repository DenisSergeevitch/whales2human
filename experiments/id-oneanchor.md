# A second stream without early track labels

[Plan](id-oneanchor-plan.md) · [Counts by day and omission](id-oneanchor-counts.txt)

The #1631 comparison required multiple early cross-array links.
Here the second recorder cannot determine eligibility. Every 384
track with at least five early marks competes, including those
without a usable lag. The first array still requires supplied,
grouped anchors and supplied individual query times. The primary
second input uses only ungrouped channel 2 peaks in both intervals.
There is no search on later groups or adjustment to later arrivals.

On 14 transfer pairs, 68 multi-seed windows across ten files on
five dates gave 1,236 represented and 146 outside marks. Only 73
of 182 seed instances met the sparse lag test. A call requires
a unique timing match, nearest spectrum agreement and a distance
within twice the seed's median early distance.

| Input and rule | Correct / calls | Recall | Outsiders accepted / 146 | Masked accepted / 1,236 |
|---|---:|---:|---:|---:|
| Local spectrum with radius | 692/1000 | 56.0% | 77 | 583 |
| Sparse timing alone | 333/434 | 26.9% | 23 | 107 |
| Sparse with agreement only | 253/275 | 20.5% | 11 | 56 |
| Sparse with both checks | 151/160 | 12.2% | 4 | 14 |
| Same shifted 0.5 s | 28/39 | 2.3% | 6 | 19 |
| Pooled receiver times with both checks | 177/181 | 14.3% | 1 | 15 |

**The 30% recall target failed.** Precision reached 94.4%, exceeding
the local rule after every date omission, at very different coverage.
Outside and masked acceptance were 2.7% and 1.1%. Masking drops
the correct seed before all decisions. The shifted control can
hit another click in a periodic series. Independent code confirmed
the primary counts, controls and daily breakdown.

| Date in 2019 | Correct / calls | Known | Outside accepted / available |
|---|---:|---:|---:|
| Oct 28 | 0/1 | 126 | 0/0 |
| Oct 30 | 16/18 | 265 | 0/33 |
| Oct 31 | 70/72 | 398 | 1/65 |
| Nov 2 | 17/17 | 85 | 0/0 |
| Nov 5 | 48/52 | 362 | 3/48 |

The 48 singleton transfer windows gave 83/84 correct from 446
represented and 51 outside. Masking leaves no candidate there.
The six screen pairs gave 59/60 correct on multi-seed windows
(333 represented, 57 outside) and 44/44 on singletons (92 and 18).
In the counts file, seed rows put available and retained seed
instances under known and calls. Singletons have no masked trial.
Minus signs indicate date omissions.

The sparse input ranks peaks over a file second. Labels and marks
come from offline four-channel tracking. Dates repeat within the
development corpus, the clock correction is site specific and
labels can split a source or combine several. These tests establish
neither individual identity nor independent real-time performance.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and #1060 and #1152. Follow the [#1631 replay](https://github.com/alitsvin/whales2human/blob/593dd04448fcaf8e25e3517bf351409930895e16/experiments/id-lagtag.md#replay)
through data preparation, including its pinned #1600 and #1612
siblings, the original FLAC files and second-receiver peak caches.
Use that same #1631 revision for the spectral features and
[#1615](https://github.com/alitsvin/whales2human/tree/2e1cc70bd8d1f288c4329607b414a96baa6b34bb/experiments)
for delay voting. With Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and
SoundFile, run from the repository root

```sh
python3 -IB experiments/id_oneanchor.py ../research-id-twoarrays/experiments ../research-id-relink/experiments ../research-id-lagtag/experiments ../research-id-crossmono/experiments ../inputs > ../inputs/oneanchor.txt
cmp ../inputs/oneanchor.txt experiments/id-oneanchor-counts.txt
```

## Automatic-only replication

[Pre-score extension](id-oneanchor-repeat-plan.md) e0d70562b ·
[Counts](id-oneanchor-repeat.txt). All 46 interior pairs from the
#1631 extension. None of the four dates supplied the clock correction.
The first receiver had multiple seeds in 77 windows from 16 files.
There were 1,267 represented and 118 outside marks. Only 79 of 193
seeds obtained a sparse delay. No independent species confirmation.

| November 2019 | Correct / calls | Known | Outside accepted / available | Masked accepted |
|---|---:|---:|---:|---:|
| 1 | 121/132 | 787 | 4/85 | 27 |
| 4 | 7/7 | 27 | 0/0 | 1 |
| 6 | 50/50 | 385 | 0/25 | 4 |
| 11 | 17/17 | 68 | 0/8 | 0 |
| Total | 195/206 | 1267 | 4/118 | 32 |

The original sparse rule retained 94.7% precision, 15.4% recall,
3.4% outsider acceptance and 2.5% masked acceptance. The recall
failure repeated. All eleven errors fell on November 1.
The local rule got 714/1,098, sparse delay alone 371/459, agreement
alone 249/264, shifted 48/65 and both checks with pooled marks
133/136. Singleton sparse results were 242/247 with 815 known and
213 outside. Independent scoring reproduced the multi-seed counts.

Use the [#1631 extension](https://github.com/alitsvin/whales2human/blob/d5f0bd10167a504e05db3e42fb3eec90f8ce1c2f/experiments/id-lagtag.md#automatic-only-dates)
revision for the lag sibling. Run its fetch, first and second steps.
Append --extra after ../inputs to the original Python command and
compare with id-oneanchor-repeat.txt. The raw peaks are extracted
directly from the FLACs in this mode.

## Review without recordings

[Derived blocks](id-oneanchor-blocks.jsonl.gz) · [Independent check](id_oneanchor_check.py) · [Output](id-oneanchor-check.txt)

The gzip JSON lines file includes all 68 transfer and 77 interior
multi-seed windows. Each row gives the two filenames, zero-based block,
all AMAR384 marks as time and track pairs, sparse AMAR705 peaks and
pooled AMAR705 marks. Times are seconds relative to the corrected
20 s block. Sparse seed delays are in milliseconds. Each query lists
its time, track and the ordered spectrum ranking as seed and radius-pass
pairs, including the runner-up for masked scoring.

The independent checker reconstructs eligibility, recomputes both
delay grids by interval searches, drops masked seeds, applies each
decision rule and checks the daily and total rows against the original
counts. This tests the decision logic conditional on the supplied
marks, peaks and spectral ranks. It cannot verify track labels, raw
audio processing, spectrum extraction or the singleton cases.
With Python and NumPy run

```sh
python3 -IB experiments/id_oneanchor_check.py
```

After the recording-based replay of both panels above, regenerate with

```sh
python3 -IB experiments/id_oneanchor_export.py ../research-id-twoarrays/experiments ../research-id-lagtag/experiments ../research-id-crossmono/experiments ../inputs experiments/id-oneanchor-blocks.jsonl.gz
```
