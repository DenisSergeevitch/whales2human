# Reproduce the nearer-click comparison

[Result and limits](../../theories/current/nearer-click.md) ·
[First plan](plan.md) f277b42edb · [Stereo control](challenge.md)
1885d574df · [Power comparison](level.md) 0cb0a6c7cd.
The stereo and power plans follow results, as noted in each.
The [review follow-up](noise.md) checks the background on the original
audio following the [noise plan](noise-plan.md) and [later guard](phase-bound.md).
The source tree before this work was f9507f9a93. All encounters are exploratory.

## Material and credit

* [S04](../../SOURCES.md#s04-may-recordings), Guy Gubnitsky, Yaly Mevorach,
  Shane Gero, David F. Gruber and Roee Diamant (2025), Dominica Sperm Whale
  Project and Haifa. Use their original May 20 and 23, 2018 annotations
  and 60 kHz mono recordings. The 27 launch pairs are pinned in
  [inputs](../inputs.sha256) and [audio](../may-audio.sha256). Exclude
  sw140b clips 19, 21 and 26. Replace sw140b by sw140a in a sensitivity
  check only. Flag three codas on each sw140 view with matching gaps.
* [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI, DSWP and
  University of Haifa annotators, 2022–23 Remote, all 33 original
  [pinned pairs](../paired-opening.sha256), 96 kHz. Collapse 78 exact
  duplicate rows from 1,184. CETI22-027 has two channels and all other
  files one. Use the first for tilt. No separate dataset licence identified
  for these or the May folders. Link only.
* [S07](../../SOURCES.md#s07-wham-clips), Orr Paradise, Pranav
  Muralikrishnan, Liangyuan Chen, Hugo Flores García, Bryan Pardo,
  Roee Diamant, David F. Gruber, Shane Gero and Shafi Goldwasser,
  WhAM 2025, DSWP audio, CC BY 4.0.
  [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant (2026), DSWP reannotation.
  Use the [pinned 120 kHz block and CSV](../stereo-caller-label.sha256),
  one deployment on 2015-03-02. The inferred crop join and exact PCM
  overlap checks reuse [T-3208](../recheck-s07-interchannel-spectral-tilt-locality/plan.md)
  by @SeiOkami. We have 71 uniquely matched overlaps in 148 components
  with no unresolved or inconsistent shifts. Repeated samples are views
  of one recording. An inferred crop match does not verify an emitter.

No training partition, held-out sites or newly reserved dates. Keep S01,
S06 and the same-day tag views with the same Dominica encounter.
[Remote coverage](../../theories/current/remote-shortage.md) dates only
some excerpts, including CETI23-109 on March 4 and 225 on March 13, 2023.
Group all Remote files together for interpretation. The file bootstrap is
a sensitivity analysis. No licences for republishing source tables are
presumed. Keep all per-event outputs private.

## Run

Use Python with assertions enabled, FFmpeg, ffprobe, xlrd, NumPy, SciPy
and pandas. Tested on Python 3.10.11, FFmpeg N-118886, xlrd 2.0.2, NumPy
2.2.6, SciPy 1.15.3 and pandas 2.3.3. The existing T-3208 module is read
from this checkout. Run from the root. Set M to a directory containing
data/*.flac and labels/*.xls, R to the folder of Remote WAV/XLS pairs,
W to the S07 folder of numbered WAVs, T to the S19A retagged CSV path
and O to a new private output directory.

~~~sh
python experiments/tilt-boundary/measure.py "$M" "$R" "$W" "$T" "$O"
python -I experiments/tilt-boundary/score.py "$O"
python -I experiments/tilt-boundary/stereo.py "$W" "$T" "$O"
python -I experiments/tilt-boundary/level.py "$O"
python experiments/tilt-boundary/check.py "$M" "$R" "$W" "$T" "$O"
~~~

The reader verifies checksums before measuring each archive. Expect
2,082 codas including the alternate tag. The private inventory records
file, row, clip/mark locators and quality dispositions. Cases and results
record both errors, roles, lags, wins, omissions and ranges. Stereo
replays the parent, checks the original 836/811 sample sizes and
recalculates powers from the WAVs by direct Fourier sums. The level
script measures the two-coordinate rule on those selected interleavings.

The last command reopens all workbooks, recalculates the continuous
recordings' click gates and powers using periodograms, checks cross-tag
screens, calls the parent exhaustive stereo overlap recount and enumerates
the primary interleaved and boundary choices in a separate loop. It
shares decoding and pulse labels. Use the same software to avoid small
differences at floating-point thresholds. The first development check
mistook a view flag for a missing measurement. The corrected check
remeasures flagged rows and excludes them during selection, as scored.

## Accounting

The first two tables cover the primary views. The final stereo duplicate
screen labels 15 marks before other exclusion reasons in this inventory.
The parent applies it after other reasons and reports five additional
duplicates. Both orders leave 1,240 usable marks.

| Click disposition | S04 | S62R | S07 |
| --- | ---: | ---: | ---: |
| Available marks | 3,952 | 5,820 | 1,310 |
| Cross-view risk | 13 | 0 | 0 |
| Neighboring mark | 601 | 1,124 | 25 |
| Near rail | 772 | 0 | 13 |
| Weak band | 22 | 967 | 5 |
| Duplicate or incomplete | 0 | 0 | 27 |
| Measured | 2,544 | 3,729 | 1,240 |

| Consecutive within-row pairs | S04 | S62R | S07 |
| --- | ---: | ---: | ---: |
| All | 3,282 | 4,714 | 1,092 |
| Outside 50–1,000 ms | 441 | 548 | 213 |
| Masked endpoint | 1,033 | 1,689 | 71 |
| No eligible rival | 1,653 | 2,266 | 622 |
| Scored | 155 | 211 | 186 |

For consecutive separate rows, 647/1,073/208 opportunities lose
320/531/135 to overlap or insufficient gap, 0/0/61 to different
components, 262/439/2 to geometry and 26/30/1 to signal screens.
This leaves 39/73/9. The alternative strict comparison differs on a
single Remote boundary at exactly 754 ms. Interchanging the target
direction changes the Remote gain from 1.0703 to 1.0725 dB.
No interleaving changes. See [challenge](challenge.md) for the tolerance
and [plan](plan.md) for selection, scoring and exclusions.
