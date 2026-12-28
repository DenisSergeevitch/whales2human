# A shared 2 ms shift removes most exact spectral splits

Of 74 original cuts with both children exactly listed, 70–71 survive shifts of 1 ms, but only 9–10 survive shifts of 2 ms. The latter exceeds the fixed 1.5 ms peak search radius. Only one cut survives every shift, in group 203+203b+203c+205.

## Frozen comparison

The [plan](id-bandcopy-wardshift-plan.md) keeps the [#3292 baseline](https://github.com/alitsvin/whales2human/blob/4d449d50b44849c6be3000fbe84b2673c5c49474/experiments/id-bandnull-remotesplit.md) on 18 files in nine recording groups. All 613 groups separated by gaps over 0.55 s and their pooled worksheet keys stay fixed. For the 203 groups with at least eight marks, shift every initial search center together, then find the absolute peak within ±144 samples on the 96 kHz first channel filtered at 2–24 kHz. Keep the 192-sample Hann spectrum around each redetected peak, normalized bins 4 through 48, a single Ward split, minimum child size three and minimum mean silhouette 0.5. No run encountered incomplete windows, repeated peaks or zero spectra.

Zero shift reproduces the baseline in all 20 panels. The gap rule matches 444 of 925 worksheet rows. The 90 spectral cuts add 170 rows across 155 distinct exact children. Of the 180 children, 25 lack an exact worksheet match. Here survival requires the same unordered partition. A stopped cut leaves the parent intact. A changed cut divides it differently.

| Shift ms | Same peaks / 2215 | Survive / 74 | Stopped | Changed | New unmatched children | Rows lost / gained vs zero | Matched rows / 925 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| −2 | 74 | 9 | 63 | 2 | 20 | 148 / 12 | 478 |
| −1 | 2112 | 70 | 2 | 2 | 5 | 8 / 9 | 615 |
| −0.5 | 2194 | 74 | 0 | 0 | 2 | 0 / 4 | 618 |
| 0 | 2215 | 74 | 0 | 0 | 0 | 0 / 0 | 614 |
| +0.5 | 2203 | 73 | 1 | 0 | 2 | 4 / 0 | 610 |
| +1 | 2136 | 71 | 3 | 0 | 7 | 10 / 3 | 607 |
| +2 | 69 | 10 | 52 | 12 | 48 | 152 / 2 | 464 |

Across shifts, 80 distinct new unmatched children occur. The table excludes unmatched parents restored by stopping a cut. Only +2 ms splits an originally correct gap parent, costing two listed rows. Just two of 155 original exact children persist across every shift. The 444 rows always matched include 442 gap rows and two split rows.

## Removing both March 13 groups

Groups 203+203b+203c+205 and 221+222+223+224+225 supply 61 of 74 original exact cuts. The remaining nine files have 116 gap matches and 144 matches at zero shift. None of their 13 exact cuts survives all shifts.

| Shift ms | Survive / 13 | New unmatched children | Rows lost / gained | Matched rows / 217 |
|---:|---:|---:|---:|---:|
| −2 | 3 | 4 | 20 / 4 | 128 |
| −1 | 11 | 2 | 4 / 4 | 144 |
| −0.5 | 13 | 0 | 0 / 0 | 144 |
| +0.5 | 12 | 2 | 4 / 0 | 140 |
| +1 | 12 | 2 | 4 / 0 | 140 |
| +2 | 2 | 8 | 24 / 0 | 120 |

[Per-shift counts](id-bandcopy-wardshift-shifts.csv) and [joint survival](id-bandcopy-wardshift-stable.csv) include each recording group and each omission. Repeated worksheet keys receive multiplicity only in row totals. Unmatched sets indicate disagreement with the worksheet. This stress test establishes neither the actual distribution of mark errors nor performance under independent jitter, blind detection or source identification.

## Replay

From the repository root with NumPy, SciPy, soundfile and xlrd, run
`python -IB experiments/id-bandcopy-wardshift.py ../inputs/Remote`.
The [script](id-bandcopy-wardshift.py) checks 66 [S62R](../SOURCES.md#s62r-remote-codas) files against the manifest at 134c8a46e and checks the baseline CSV by SHA256 from the same directory or git object 4d449d50b44849c6be3000fbe84b2673c5c49474. Recordings by Project CETI and the Dominica Sperm Whale Project, annotations by Gubnitsky, Diamant and colleagues at the University of Haifa.
