# Is the early signal on B a filtering artifact from the later pulse?

[T-5763](https://github.com/DenisSergeevitch/whales2human/pull/5763) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory measurement audit

**All 15 B marks still had an early crossing after we zeroed the strong pulse and everything after it in the analysis window.** Keeping only that later part gave 0/15. On the paired recorder A the early window gave 0/15 even with everything present.

For three calls [@egbred's two-tag analysis](two-tag-labels.md#frozen-scores) found that choosing a weak arrival on B instead of a stronger one changed the inferred delay by 2.75–2.94 ms. Its filter looks both ways in time. A [planted-pulse study](../failed/coda-1109.md) showed why an early detection alone cannot show there was an earlier input. Here we separated the actual recorded samples before applying that filter.

[Plan at first commit](https://github.com/weals-theater/whales2human/commit/c10510aa9b8fd991b7cd345994de17efd2f588b0) · [All rules](../../experiments/late-leakage/plan.md) · [Code](../../experiments/late-leakage/check.py)

## What passed

Use a 200 ms patch around each mark and find the strongest point within 2 ms. Look 2.25–3.50 ms before that peak. Split the raw sound **1.5 ms before the peak** and process each half with zeros in the other half. Keep the same threshold for all versions. The late-only envelope must stay below the threshold throughout the early window. At some single sample the full and early-only envelopes must both clear the threshold, even after allowing the full envelope to drop by the size of the late-only contribution.

| A15 / B19 worksheet rows | B full | B early part alone | B late part alone | B robust | B 10 ms earlier | A robust |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 / 3 | 5/5 | 5/5 | 0/5 | 5/5 | 0/5 | 0/5 |
| 4 / 5 | 5/5 | 5/5 | 0/5 | 5/5 | 0/5 | 0/5 |
| 5 / 4 | 5/5 | 5/5 | 0/5 | 5/5 | 0/5 | 0/5 |

The primary majority criterion held on every row. Leaving any row pair out gives 10/10 on B versus 0/10 in its earlier control. The maximum late-only envelope on B was **2.422% of the threshold**. At a split 1 ms before the peak it was at most 0.36%, at 2 ms it reached 41.84%. All crossing counts stayed the same. Ten paired marks had a near-limit sample on at least one tag. The five remaining pairs gave 5/5 on B, 0/5 on A. All five came from A rows 3 and 5. No other listed mark fell within 10 ms on either tag.

The bandpass and the analytic transform are linear before taking the magnitude. For early and late complex signals E and L, the magnitude of E is at least the magnitude of E+L minus that of L. The same bound holds after averaging magnitudes. The code checks complex recombination, then repeats the calculation with polynomial filter coefficients, explicit Fourier weights and a separate rolling sum. All decisions agreed.

## Whole-file check added after scoring

The local windows use their own medians. Does this matter with [#749's file-level detection](../../experiments/two_tag_labels.py)? We reproduced its 2–24 kHz forward/backward bandpass, analytic envelope in overlapping chunks, 12-sample smoothing, one-second noise blocks and peak clustering. We used the first qualifying integer sample of each cluster search, before sub-sample interpolation. An initial check for one cluster maximum within ±2 ms per mark failed on A15 row 5 click 3, with two. We took the nearest maximum, earlier on a tie. B had no such ambiguity.

On each tag we isolated the disjoint intervals from 90 samples before to 720 samples after those maxima, excluding the right end, and checked those intervals together against their complement. Keep the original peak and threshold. All **15/15** B windows passed again, yet the first sample selected by the cluster search lay in that early window only **14/15** times. At B19 row 4, click 3, it fell just 18 samples before the strong peak. A gave 0/15 in both readings. The cluster rule can start its search late to avoid reusing another cluster. Evidence for an earlier signal does not guarantee selection of that signal as the onset.

## Scope and replay

The comparison covers **one selected encounter** on 20 May 2018, including an extra view excluded from the launch selection. [S04](../../SOURCES.md#s04-may-recordings), [Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025)](https://doi.org/10.1038/s41598-025-97009-z), with fieldwork and annotation by DSWP and Project CETI. The [paired locators](../../experiments/may-next-start/arrivals.tsv) are from [#5095](may-next-start.md). Obtain sw140a_Coda_15 and sw140b_Coda_19 FLACs and first-sheet XLS files from the authors' folders. Keep them in DATA outside the repository. The program checks all four [file hashes](../../experiments/sensor-shape.sha256). Separate file terms are unclear. Only derived counts and code here.

From the root with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1 and FFmpeg 7.1.6 run

```sh
python3 -IB experiments/late-leakage/check.py DATA
python3 -IB experiments/late-leakage/check.py DATA --whole
```

The second command adds the post hoc check before repeating the first. At every split expect A robust 0 and B robust 15. The first crossing comparison does not replay the downstream matching or clock fit of #749.

**What remains open.** This excludes the tested digital leakage from the later samples as the sole cause. The earlier input could be noise, another click, a reflection or a feature of the recorder. The B window was chosen using an already reported discrepancy. These 15 marks give no population rate or verification of a particular direct arrival. The [caller question](caller-label-summary.md) still needs independently timed, uncensored arrivals and known geometry. No decision about a whale or its response changes.
