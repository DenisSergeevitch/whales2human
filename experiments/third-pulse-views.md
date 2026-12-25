# T-187 · Which part of a click transfers between receivers?

@bojlahg · Exploratory · [Original question](../theories/current/third-pulse.md)
· [Plan and later controls](third-pulse-views-plan.md)

**A correction using the middle window reduced the error on both pairs
of May recordings. The previous click on the target tag did even better
once it was available.** The two tags disagreed about the dip on both
complete seven-click codas. Neither had a unique wearer assignment.
These observations concern the received waveform. They do not recover
the emission or identify its angle.

## What the two tags heard

We used [Gubnitsky et al., S04](../SOURCES.md#s04-may-recordings)
from May 20, 2018. Files sw140b 19 and 21 were excluded as duplicate
views in the [original analysis](third-pulse-plan.md). Here we use
them specifically as second views of sw140a 15 and 16. The two
blocks share a day and were previously inspected. They do not
supply new encounters or paired views of the original 28 sevens.

The separate [receiver comparison in #202](https://github.com/DenisSergeevitch/whales2human/pull/202)
by @ildarshidullin-png also uses 15/19 and 16/21. It compares spectral
shape across event pairings. Here we compare early and late energy
within each click. These analyses share May recordings and cannot
count as independent replication.

Compare three 2 ms windows at 0, 3.35 and 6.70 ms relative to each
mark. Each window has its own mean removed. This avoids leaking late
samples into early measurements and differs from the full-segment
mean in the original dip test. Window numbers refer to times.
Changing arrival paths may change which pulse falls in each window.

For each window measure the B minus A level in dB. Reconstruct B's
third level by adding the first difference to A's third level, or use
the second difference instead. The shifted control takes the second
difference from the next eligible click, wrapping within its coda.
These are masked reconstructions on annotated calls. No listener
behavior or real-time detection is implied.

| Recording pair | Codas / clicks | First | Second | Shifted second | Average | Linear extrapolation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 15 / 19 | 5 / 29 | 2.946 | 0.813 | 2.111 | 1.724 | 2.625 |
| 16 / 21 | 10 / 39 | 2.815 | 0.970 | 1.421 | 1.828 | 1.574 |
| CETI22-027 stereo | 42 / 169 | 0.032 | 0.035 | 0.036 | 0.029 | 0.059 |

All entries are mean absolute errors in dB, averaged within coda first.
The last two columns use the mean of the two differences or twice the
second minus the first. Nothing was fitted. The first two columns
also measure disagreement between receivers in the third/first and
third/second ratios. First/second disagreement was 2.65 and 2.02 dB
on the tags. Later windows therefore changed together more closely.

- On 15/19, 9 matched rows had 56 clicks. The timing span rejected 15
  clicks, rails rejected 11, and one remained in too short a group.
  On 16/21, 13 matched rows had 55 clicks, 12 hit rails and four were
  left in short groups. Requiring strong late windows changed neither
  set. No alternate candidate met the match rule for a retained row.
- Dropping one coda at a time left a minimum advantage over the first
  and shifted controls of 1.22 and 0.83 dB on 15/19, and 1.55 and
  0.30 dB on 16/21. With worksheet spacing the second-window errors
  were 0.85 and 1.05 dB. Subtracting the coda mean of each difference
  reduced the first versus second errors to 0.90 vs 0.45 and 0.70 vs 0.24.
- Only two and four codas, respectively, had exactly one wearer flag.
  Their errors fell from 1.24 to 0.96 and from 3.18 to 1.19 dB.
  The first block lacks the planned minimum of three in this subset.
  Flag disagreement, clock offsets and echoes prevent source attribution.

## Two counterexamples to a receiver-independent dip

A hit requires both endpoint ratios to exceed the mean at positions
four and five. The table gives those two margins in dB, with signs
calculated before rounding. Both sevens came from 15/19.

| Sheet rows A/B | A | B | Reconstructed B using second window |
| --- | --- | --- | --- |
| 2/2 | +0.525, −0.190 | +0.605, +0.508 | +0.744, +0.230 |
| 6/6 | +0.307, +1.270 | −1.294, +0.994 | −0.499, +1.097 |

The correction reproduced the classification on B in these two cases.
That requires the early and middle windows on B. The measured margins
are small in several places. These cases cannot validate a universal
rule. Off-axis reception is plausible given [Schulz et al.](../SOURCES.md#s187d-aspect-of-coda-clicks).
No heading, source location or direct path is known here. Sensor response,
motion, multipath and alignment could also produce these differences.

## Does the other tag add information?

After the main test, replacing the third/second ratio on A with that
of its next click gave similar errors of 0.84 and 1.00 dB. Using B's
next ratio gave 0.43 and 0.27. This prompted a separate previous-click
test. Omit the first retained click in each coda for all three methods.
Add a predicted third/second ratio to B's current second level.

| Pair | Clicks | Current A | Previous B | Current A plus previous B−A ratio difference |
| --- | ---: | ---: | ---: | ---: |
| 15 / 19 | 24 | 0.819 | 0.352 | 0.487 |
| 16 / 21 | 29 | 1.020 | 0.235 | 0.380 |
| CETI22-027 | 127 | 0.033 | 2.305 | 0.049 |

On the tags, the previous local ratio beat both cross-tag estimates.
For example, the cross-tag correction barely changed the original
error on 15/19 rows 10/8 (1.443 to 1.440 dB). The evidence favors a
stable local decay pattern over a need for the other receiver on
each click. This result requires occasional late measurements on B.

## Separate checks and failures

- [S62R](../SOURCES.md#s62r-remote-codas) CETI22-027 has two different
  channels. We do not know their physical separation. Of 447 clicks
  in 89 eligible-length rows, 12 had nearby marks, 219 failed the
  early signal screen and 47 remained in short groups. The late screen
  left 21 clicks in six codas with errors of 0.025 vs 0.024 dB.
  The 0.10 dB improvement criterion failed here, so the result did
  not transfer across all blocks.
- [S07](../SOURCES.md#s07-wham-clips) supplied 219 stereo 120 kHz
  clips. None had identical channels. Exclude 56 repeated peak windows,
  three rail cases, one edge and 25 weak cases. Of 134 retained peaks,
  104 improved, with mean error 0.461 vs 0.317 dB. Removing the largest
  gain gave 0.434 vs 0.314. These are technical checks on peaks.
  Partial duplicates can remain and peak identities are unknown.
- Simply switching to third/second on single recordings did not
  [rescue transfer](third-pulse-transfer.md). The original wearer data
  gave 23/28 vs 11.86 rotations, but only three cleared 0.5 dB at both
  ends. CETI23 gave 28/106 vs 36.43, compared with 32/106 vs 33.14
  using the first window. This changed feature is not a correction
  for an unknown angle.

The next discriminating test needs tracked orientation and calibrated,
synchronized receivers looking at the same localized caller. Keep a
local previous-click comparison and reserve complete new encounters.

## Reproduce

Use the original [S04](../SOURCES.md#s04-may-recordings) first worksheets
and FLACs in [this manifest](third-pulse-views.sha256) plus
[CETI22-027](paired-opening.sha256) WAV and XLS. Keep data outside
the checkout. S04 accepts flat files or `labels` and `data` subfolders.
The second command also needs the [transfer inputs](third-pulse-transfer.md#reproduction)
and optionally the numbered [S07 files at the pinned revision](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be).
The stereo check verifies a combined SHA-256 of the 219 numeric names
and digests in numeric order. With FFmpeg on PATH and Python 3.11 in
a virtual environment run

```sh
python -m pip install numpy==2.2.6 scipy==1.15.3 xlrd==2.0.2
python -I experiments/third-pulse-views.py "$D/S04" "$D/Remote"
python -I experiments/third-pulse-controls.py "$D/S04" "$D/Remote" --stereo "$D/S07"
```

The first command prints all retained sheet row pairs, click numbers,
the five errors in table order and all seven-click contrasts. Omit
`--stereo "$D/S07"` to skip the clip check. No manual adjustments.
Codex wrote the tests and independently recounted the main and
previous-click errors using integer sums of squares from raw audio.
The counts and errors agreed to four decimals in all three blocks.
