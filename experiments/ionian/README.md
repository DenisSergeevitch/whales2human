# T-3400 · Find the Ionian recordings behind the plots

26 December 2026 · @Waland2 with OpenAI Codex ·
[Result](../../theories/current/ionian.md) ·
[Original plan](https://github.com/Waland2/whales2human/blob/955955e303ff170f25f2ef0d0b0da01465b3d46d/experiments/ionian/plan.md)
· [Reading rules and failed crops](plan.md) ·
[After the first score](diagnostics.md)

These tables are derivatives of **Caruso et al. (2015)**,
[S3400C](../../SOURCES.md#s3400c-ionian-pulse-spacing-plots), and
**Di Mauro et al. (2025)**,
[S3400M](../../SOURCES.md#s3400m-ionian-track-examples). Both papers
and the plot archive are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
We read the numeric fields, measured the plotted marks and compared
filename clocks with the tracking examples. Keep all dates and views
together as retrospective material. No train/test split, reserve or
animal identities. The tracking examples may reuse these recordings.

## Start with the small tables

Python 3.11 or later, from the repository root, no packages or downloads.

```sh
python3 -I experiments/ionian/recount.py
```

This checks each pair classification and all 30 clock scenarios in
integer units of 0.00005 ms. Expect 1,833 plotted starts, 186 with
eligible energy labels, 73 with a candidate pair, ten agreements counting
single views and **four** with both folders. None of the four has both
delays on the paper chart in both views. This part takes transcribed
numbers, pixel hits and daily coverage as given.

* [labels.csv](labels.csv) has 394 views on 210 starts. Keep every
  available view at 2005 times with an eligible energy or waveform
  label, a clipped field, or a named or shifted hour in the test.
  Filter `clock_test=named` to see all 22 views for 11 alternative
  figure starts. Look up the same timestamp and folder in the full
  `views.csv` for both ZIP paths. Clocks have no assumed time zone.
* `family` gives the folder number. `extra` distinguishes the September
  suffix in the full index. `count` is the displayed number of extracted
  sounds. `energy` and `waveform` preserve visible red and blue values in
  display order, in ms, separated by spaces. A blank is no readable
  number. `clipped` names any field with additional partial text.
  No meaning or exclusion is assigned to LOW, HIGH or GOOD.
  `loads` counts exact-name Loaded entries in the months with logs.
  `axis_ref` tests pixel identity with the 2006 timing legend. A zero
  can include the same scale rendered differently.
* `pair` uses the [screen](plan.md) on each view. `fig7` gives one
  coverage bit per energy value, even on an ineligible companion.
  For example, 1 0 0 0 means only the first is near a Fig. 7 dot.
* [days.csv](days.csv) counts unique starts including attempts,
  paired starts, load attempts and completed loads, starts with plots,
  views per folder, shared traces and distinct starts passing the tests.
  `all_agree` includes single views. `both_agree` requires both folders.
  Blank cells mean no comparison or no log.
* [scenarios.csv](scenarios.csv) uses three two-track and five other
  slots for each interpretation. Add `offset` hours to every slot.
  `found` counts slots with plots, `any` a pair in some view, `every`
  a pair in each, `agree` matching delay intervals in every available
  view. The August and October contributions show the effect of
  dropping the other date. Missing plots contribute no success.

## Rebuild from original inputs

Allow about 0.8 GB outside the checkout. The ZIP remains compressed.
Tested with Python 3.12.16 and Pillow 13.0.0. The script checks all
[three SHA-256 digests](audit.py) before reading any plots. Use the
exact published versions, including the two PDFs. Human steps were
reading the clocks and number conventions in the plan, reading the
automatic column of Caruso Table 1 and identifying the glyphs and
flags. Those decisions are encoded so replay needs no extra annotations.

```sh
set -eu
D=$(mktemp -d)
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install Pillow==13.0.0
curl -fLsS 'https://zenodo.org/api/records/33202/files/NEMO-OvDE_Dataset.zip/content' -o "$D/NEMO-OvDE_Dataset.zip"
curl -fLsS 'https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0144503&type=printable' -o "$D/caruso.pdf"
curl -fLsS 'https://mdpi-res.com/d_attachment/jmse/jmse-13-00682/article_deploy/jmse-13-00682.pdf' -o "$D/di-mauro.pdf"
"$D/env/bin/python" -I experiments/ionian/audit.py "$D" "$D/out"
for name in labels scenarios days
do
    cmp "experiments/ionian/$name.csv" "$D/out/$name.csv"
done
```

With an existing archive, pass `--archive PATH_TO_ZIP` and put the
two PDFs in the input directory. No source code or links from inside
the ZIP are executed. The four additional CSVs in the output directory
let you trace any disagreement.

| Local output | Unit | Rows |
| --- | --- | ---: |
| views.csv | One pair of plots, paths, SHA-256 per panel, readings, crop flags, axis digest prefix | 3,987 |
| loads.csv | Exact log key with slash replaced by underscore, including trailing spaces and attempts | 864 |
| clocks.csv | One distinct 2005 start across plots and logs, counting alternative filenames together | 1,915 |
| traces.csv | One 2005 start with both standard-size views, pixel counts and shifted checks | 1,316 |

## What the counts mean

**Coverage.** All 7,974 PNGs pair up. No repeated bytes within
either panel type. In 2005, 477 starts have folder 2 alone, 40 have
3 alone, 1,315 have one of each and one has three views. At Sep 19
09:00, counts are 250 in folder 2, 7 in folder 3 and 242 in folder
3's wide `_2` pair. None has a printed delay. In 2006 there are 837
more pairs on 16 dates. The closest distinct plotted starts in 2005
are eight minutes apart. That does not establish coverage of the gap.

Three text logs list 480, 120 and 238 completed loads for August,
September and October. Respectively 37, 26 and 18 have **no** plot.
All 757 plotted starts in those months match a loaded name. Of 26
extra October attempts, 25 repeat a clock under another filename,
including Oct 14 12:00 and 13:00. At both hours the 1X ending appears
on a Loading line, the 20X ending on the completed load and both plots.
Oct 7 12:00 has an attempt only. Three shifted hours without plots
(Aug 9 06:00, Oct 13 23:00, Oct 14 02:00) have load records.
Neither 1,914 plotted-or-loaded starts on 89 days nor 1,915 including
attempts recovers the published 2,128 recordings on 93 days.

**Visible numbers.** The 50-extraction rule follows Caruso pp. 7–9.
Here each cell gives views / numeric labels. A view with several
labels remains one view.

| Set | Views with ≥50 extractions / all | Energy raw | Energy eligible | Waveform raw | Waveform eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005 folder 2 | 1,501 / 1,793 | 44 / 62 | 33 / 48 | 9 / 12 | 3 / 3 |
| 2005 folder 3 | 832 / 1,357 | 288 / 542 | 176 / 341 | 29 / 35 | 18 / 18 |
| 2006 | 575 / 837 | 315 / 636 | 242 / 512 | 35 / 39 | 24 / 24 |

Caruso reports 1,357 recordings with short events, 156 with 183
selected energy IPIs and 16 with waveform results. The 1,357 folder
3 views cover 1,356 starts. Among eligible energy positives, views
with one to four numbers are 89, 41, 14, 32 in folder 3 and 23,
5, 5, 0 in folder 2. Neither matches either reading of 26 doubles
and one triple (183 if inclusive, 184 if disjoint). We cannot
reconstruct the paper's final selection from the boxes alone.
Table 1 names no file keys. At hundredth-ms precision 13 of its 15
automatic values fit the 512 October 2006 numbers with multiplicity.
4.48 and 5.18 are missing. This checks availability only.

**Precision and failures.** All 1,326 legible numbers are within
0.00005 ms of the 96 kHz sample grid. With the nominal 0.3 ms
separation alone, 93 clocks have a pair in some view and 16 agree in
all available views. Using the last visible digit for rounding error
instead of padding decimal places reduces the main 73 to 72 (Jun 11
21:15, 4 and 4.5208). Both alternatives retain the four agreements
across folders. Two count labels missed by the intermediate crop
were recovered, 1,236 on Apr 25 and 45 on Aug 16. Of the three
clipped views, the May 26 view has only two extractions. Discarding
starts with clipping leaves two of the four agreements.

**Chart resolution.** Of 341 eligible folder 3 labels, 185 land near
Fig. 7 red pixels versus 184 and 179 shifted −1 and +1 day, 24 and
14 shifted −7 and +7 days. Folder 2 gives 22/48 versus 21, 21, 2
and 2. A day spans about 5.4 pixels, less than the six-pixel tolerance.
This chart cannot resolve hours. In the [post-score check](diagnostics.md)
on multi-label views, the first and second slots match in 75 and 29 of
87 folder 3 views, 3 and 2 of ten in folder 2. More than one value
can hit the same dot.

**Independent calculation.** Another Codex pass on the same files
joined by ZIP header offsets, read thresholded glyphs instead of
full intensities and checked the wide pair by eye. All 3,987 count,
delay, clipping, axis and status readings agreed. Separate array
comparisons and a nearest-red-pixel search checked the traces, extra
dot and chart result. A detached rerun regenerated all seven CSVs
byte for byte. These are calculation checks on shared recordings.
