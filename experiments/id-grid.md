# A finer delay estimate leaves the large errors in place

@alitsvin with Codex · exploratory · [Frozen plan](id-grid-plan.md) c284d3a14
· [Replay](id_grid.py)

**The numerical check passed on both dates.** At 44.1 kHz, fitting a
parabola around the strongest autocorrelation peak reduced mean absolute
error against a dense reading of the same sound by 3.63 and 4.98 µs.
All 17 file means improved. Four of 216 rows still missed by over 100 µs.
A small correction around one peak cannot recover a distant peak.

## Equal weight per file

Errors in microseconds. Reverse applies the same correction with its
sign flipped. The last column drops each file in turn within its date.

| May 2018 | Files | Integer | Refined | Reverse | Native 60 kHz integer → refined | 44.1 kHz gain on deletion |
|---|---:|---:|---:|---:|---:|---:|
|20|9|20.58|16.95|24.41|8.38 → 4.73|3.49–3.75|
|23|8|14.41|9.44|19.63|7.36 → 4.40|4.51–5.43|

The target was at least 1 µs on each date, positive gain on every
deletion and no increase above 100 µs. A file with just one retained
row carries the same weight as a file with 29 on May 23. Giving each
row equal weight also reduced the mean on both dates.

## Rows and exclusions

Each row uses four marked clicks. Entries under mean and median show
integer → refined absolute error at 44.1 kHz in µs. Counts exceeding
50 and 100 µs were identical between methods for every file. They
flag possible peak switches without identifying a physical cycle.

| File or date | Kept / total | Clipped | Near mark | Too few or unordered | Mean | Median | >50 | >100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|140a-2|18/32|13|1|0|12.66 → 8.82|3.86 → 0.41|2|0|
|140a-3|12/16|4|0|0|21.20 → 18.14|6.10 → 0.43|3|0|
|140a-15|8/17|8|1|0|73.89 → 69.88|5.42 → 0.63|1|1|
|140a-16|16/23|6|0|1|18.61 → 15.32|4.67 → 0.78|3|0|
|140b-11|23/34|10|1|0|19.03 → 14.34|6.49 → 0.38|3|1|
|140b-12|16/28|12|0|0|8.34 → 5.71|3.25 → 0.40|1|0|
|140b-13|14/20|2|4|0|9.05 → 5.64|3.66 → 0.25|1|0|
|140b-14|7/10|3|0|0|3.72 → 0.20|3.51 → 0.15|0|0|
|140b-25|49/79|23|6|1|18.74 → 14.55|5.82 → 0.44|2|1|
|May 20|163/259|81|13|2|18.49 → 14.69|5.00 → 0.38|16|3|
|143a-1|1/8|7|0|0|8.42 → 0.20|8.42 → 0.20|0|0|
|143a-2|3/18|15|0|0|2.53 → 0.76|3.25 → 0.82|0|0|
|143a-3|7/25|18|0|0|4.71 → 0.60|5.22 → 0.48|0|0|
|143a-4|2/6|4|0|0|5.86 → 0.38|5.86 → 0.38|0|0|
|143a-5|6/15|9|0|0|17.62 → 13.50|7.08 → 0.79|1|0|
|143a-6|2/9|7|0|0|5.92 → 0.21|5.92 → 0.21|0|0|
|143a-7|29/54|24|0|1|15.63 → 11.77|7.18 → 1.10|3|1|
|143a-9|3/5|2|0|0|54.61 → 48.07|77.28 → 70.64|2|0|
|May 23|53/140|86|0|1|15.01 → 10.84|6.45 → 0.79|6|1|

No boundary or constant exclusions occurred. The clipping screen
excluded near-rail samples anywhere in the padded windows. It removed
86 of 140 May 23 rows, limiting transfer to louder recordings.

## What this checks

Use [S04](../SOURCES.md#s04-may-recordings) by Gubnitsky, Mevorach,
Gero, Gruber and Diamant (2025), CETI and DSWP. The [plan](id-grid-plan.md)
specifies the files, thresholds, filtering and sample grids. Exclude
overlapping second views from the main comparison. After a common
18 kHz low-pass, average the absolute energy-normalized autocorrelations
of four 10 ms windows. Compare integer and three-point parabolic maxima
over 2–5 ms to the maximum after upsampling to 1.2 MHz. This reference
shares signal and noise with both methods. Its 0.833 µs step limits
interpretation of small residuals. Worksheet arrival marks supplied
the windows. Neither caller labels nor worksheet delays entered.

On 40 clean synthetic pulse pairs with known delays, mean absolute
error fell from 5.535 to 0.466 µs at 44.1 kHz and from 4.167 to 0.154 µs
at 60 kHz. The dense grid hit every planted delay exactly. All planted
delays lie on that grid. A second calculation using direct correlation
at both lower rates, SciPy FFT correlation on the dense grid and a
quadratic least-squares fit reproduced both date gains.

Only 9/13 rows in b19 and 15/19 in b21 survived, with four clipped
in each. Unique reciprocal matches by the first three gaps yielded
4 pairs for a15/b19 and 8 for a16/b21. This missed the 20 total and
5 per window requirements. No channel comparison was scored. The
result supports the numerical step in #1430 on reused audio. It leaves
caller identity, physical pulse spacing and receiver transfer open.
Next test calibrated pulses on independently clocked receivers.

## Replay

Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1 and xlrd
2.0.2. Place the 19 original FLAC/XLS pairs under the input directory's
S04 subdirectory. The script checks the repository manifests.

```sh
python3 -IB experiments/id_grid.py ../inputs
```

Per-row error vectors and file summaries list 44.1 kHz integer, refined,
reverse, then 60 kHz integer and refined. The synthetic line adds the
dense error. Row numbers are one-based worksheet lines.

## Post-score check for competing peaks

**The screen passed on these two dates.** At equal coverage, the gap
between peaks left 7 errors above 50 µs in 169 rows (4.14%). Ranking by
peak height alone left 16 (9.47%). Dropping each file in turn left
6–10 fewer such errors pooled. May 23 contributed just one fewer error.
Of four original misses above 100 µs, one remained after screening by
gap and two by height. The gap screen missed a large error in 140b-11
that height caught.

[Plan addendum](id-grid-plan.md#post-score-screen-for-ambiguous-peaks)
at 12c505a19, written after seeing the original errors. Following
[#1140](../theories/failed/coda-1140.md), compare the winning bin to
the strongest local maximum at least 50 µs away (three or more samples).
Withhold the lowest quarter rounded down in each completed file by their
height difference or by the winner's height alone. Earlier rows lose
ties. Both rankings use only 44.1 kHz waveforms after the original cohort
selection. No ranking uses the native or dense lag. This is an offline
comparison with a fixed budget. It does not supply a live threshold.

Each error cell gives counts above 50 µs / above 100 µs for the refined
delay. Both screens retained the same number per file.

| File or date | Retained / eligible | All rows | Height | Gap |
|---|---:|---:|---:|---:|
|140a-2|14/18|2/0|1/0|0/0|
|140a-3|9/12|3/0|3/0|1/0|
|140a-15|6/8|1/1|0/0|0/0|
|140a-16|12/16|3/0|3/0|0/0|
|140b-11|18/23|3/1|1/0|1/1|
|140b-12|12/16|1/0|0/0|0/0|
|140b-13|11/14|1/0|1/0|0/0|
|140b-14|6/7|0/0|0/0|0/0|
|140b-25|37/49|2/1|2/1|1/0|
|May 20|125/163|16/3|11/1|3/1|
|143a-1|1/1|0/0|0/0|0/0|
|143a-2|3/3|0/0|0/0|0/0|
|143a-3|6/7|0/0|0/0|0/0|
|143a-4|2/2|0/0|0/0|0/0|
|143a-5|5/6|1/0|0/0|1/0|
|143a-6|2/2|0/0|0/0|0/0|
|143a-7|22/29|3/1|3/1|1/0|
|143a-9|3/3|2/0|2/0|2/0|
|May 23|44/53|6/1|5/1|4/0|
|Total|169/216|22/4|16/2|7/1|

The gap withheld 47 rows, including 32 within 50 µs of the reference.
Small files such as 143a-9 had no rejection budget. An FFT correlation
and separate local-maximum scan reproduced both dates' counts. The
same-signal reference still leaves physical error and transfer unresolved.

Replay the [screen](id_grid_screen.py) with the setup above.

```sh
python3 -IB experiments/id_grid_screen.py ../inputs
```

## Additional files from the same dates

We retrieved all remaining files from the public S04 folders and checked
their hashes. The [extension](id-grid-plan.md) at 3a02d1e43 preceded
scoring on ten more launch files. As planned we excluded the overlapping
b26 view. These files supply more examples from the same encounters.
Of 359 rows, 253 qualified. The margin screen left 9 errors above 50 µs
versus 18 by height and 2 versus 10 above 100 µs, both retaining 193 rows.
All errors above these cutoffs occurred on May 20. The single May 23 file
cannot establish transfer. A second implementation of the summary
confirmed the counts.

| File | Eligible | Integer → refined mean µs | Retained | Height >50 / >100 | Margin >50 / >100 |
|---|---:|---:|---:|---:|---:|
|140b-7|8|31.81 → 28.51|6|2/1|2/1|
|140b-8|6|116.54 → 112.36|5|0/0|0/0|
|140b-27|73|78.18 → 74.01|55|3/2|1/1|
|140b-28|51|26.12 → 23.15|39|5/3|2/0|
|140b-30|17|22.48 → 17.78|13|1/1|0/0|
|140b-31|19|12.48 → 6.87|15|1/1|0/0|
|140b-33|20|24.32 → 20.02|15|2/1|1/0|
|140b-36|48|20.78 → 17.22|36|4/1|3/0|
|140b-38|3|0.73 → 0.20|3|0/0|0/0|
|143a-8|8|5.45 → 0.64|6|0/0|0/0|

Equal-file error fell from 33.89 to 30.08 µs (May 20 from 37.05
to 33.35). The count over 100 µs stayed at 15. Dropping any file
left gains of 3.61–4.18 µs and 6–9 fewer misses above 50 µs for the
margin versus height. At 100 µs the advantage was 5–8 fewer.
No source assignment follows from the numerical check.

```sh
python3 -IB experiments/id_grid_extra.py ../inputs
```

## The margin did not reliably transfer across tags

The original four-click comparison remains unscored at 12 qualifying
pairs. This separate [post hoc diagnostic](id-grid-plan.md), frozen
at bf29375a5 after the support audit, asked whether a clear peak on
one tag predicts agreement with the other tag at a single click.
**The rule failed.** In each window changing the direction reversed
which screen kept fewer disagreements above 50 µs. Both apparent
wins for margin became ties on at least one series deletion.

Reuse Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), Project
CETI and DSWP [S04](../SOURCES.md#s04-may-recordings), 20 May 2018.
The [#1185 timing procedure](caller-anchor-plan.md) links complete
series uniquely both ways by equal length, gaps within 2 ms and
onset offset within 15 ms of the other links' median. This fixes
click correspondence before waveform screening. Of nine and thirteen
links respectively, eight and thirteen had positions passing both
tags' technical screens. Count each position only once per direction.
Opposite directions reuse the same 85 positions on one deployment pair.

The first tag supplies the 44.1 kHz refined lag and ranking. The
second supplies the dense reading. Each cell gives mean absolute
disagreement in µs followed by counts above 50 and 100 µs. Both
screens retain the same number of positions. The last column gives
height minus margin counts above 50 µs when deleting each nonempty
series and reranking.

| Direction | Eligible | Kept | All | Height | Margin | Deletion range |
|---|---:|---:|---:|---:|---:|---:|
| a15 → b19 | 42/56 | 32 | 100.85 (9/5) | 11.42 (4/0) | 9.94 (3/0) | 0 to 1 |
| b19 → a15 | 42/56 | 32 | 101.21 (8/5) | 11.88 (3/0) | 74.59 (5/2) | −2 to 0 |
| a16 → b21 | 43/55 | 33 | 64.02 (11/5) | 14.94 (5/0) | 40.38 (6/3) | −2 to 1 |
| b21 → a16 | 43/55 | 33 | 42.90 (9/4) | 48.66 (7/4) | 29.21 (5/2) | 0 to 3 |

Within each series rotate the second tag's usable readings through
all nonzero shifts while keeping the first tag's selections fixed.
Cells show aligned versus shifted mean absolute disagreement in µs
and eligible positions in parentheses. Singletons cannot rotate.

| Direction | All | Height | Margin |
|---|---:|---:|---:|
| a15 → b19 | 103.30 / 78.34 (41) | 11.77 / 12.02 (31) | 10.25 / 10.41 (31) |
| b19 → a15 | 103.66 / 78.61 (41) | 12.23 / 12.67 (31) | 76.97 / 43.65 (31) |
| a16 → b21 | 65.16 / 65.12 (41) | 13.27 / 13.35 (31) | 40.36 / 40.24 (31) |
| b21 → a16 | 42.93 / 42.89 (41) | 50.08 / 50.27 (32) | 30.02 / 30.82 (32) |

The rotations give little evidence for click-specific correspondence
from lag alone. A stable delay can survive reordering. Echoes and tag
orientation can change which peak wins. Neither tag provides a verified
physical delay or caller. Independent receiver pairs on new dates with
localized sources would be needed to test generalization.

The [replay](id_grid_transfer.py) checks the four worksheet and audio
pairs against sensor-shape.sha256. A separate local calculation using
FFT correlations and quadratic fits reproduced the retained means
and threshold counts. Tested with NumPy 2.3.5, SciPy 1.17.1, SoundFile
0.13.1 and xlrd 2.0.2.

```sh
python3 -IB experiments/id_grid_transfer.py ../inputs
```
