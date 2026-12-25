# T02 · Which tag recorded the clearer coda?

**Two seven-click codas stood out more on tag B. Neither had a marked
start to score in the next 0.3–3 seconds.** We can measure the difference
between recordings. Whether it predicts which whale starts next remains open.

@artkruglov with OpenAI Codex · [#1087](https://github.com/DenisSergeevitch/whales2human/pull/1087)
· [Shared rhythm](shared-rhythm.md) · [Plan](../../experiments/paired-snr-plan.md)
· [Reproduce](../../experiments/README.md#paired-tag-snr)

## What would we predict?

Suppose a third whale calls within range of two tagged whales. At the end
of its coda, choose the wearer whose recording has the higher median
signal-to-noise ratio (SNR) by at least 3 dB. Compare with choosing the more
active wearer over the preceding 30 seconds. On the same eligible codas,
would the clearer recording pick the next starter more often?

This extends the [two-listener question](https://github.com/DenisSergeevitch/whales2human/pull/1063)
to a different date with waveforms. [Arrival clarity](arrival-level.md)
weighted an opening rhythm at one receiver. [Own-cycle timing](may-own-cycle.md)
and [pulse regularity](../failed/ipi-clarity.md) tested when a wearer
starts. Here the contrast is between two recordings of **one** cue.

## What we measured

The two candidates come from the same pair of excerpts, `sw140a_Coda_15`
(A) and `sw140b_Coda_19` (B). Rows count the first worksheet header as 1.
Times in seconds start at zero in each file. Positive differences favor B.

| Rows A / B | First marks A / B (s) | Median SNR A / B (dB) | B minus A (dB) | Background A / B (dBFS) | Blocks retained A / B, of 50 |
| --- | --- | --- | ---: | --- | --- |
| 2 / 2 | 2.224417 / 3.410050 | 53.77 / 57.48 | +3.71 | −88.40 / −87.58 | 32 / 32 |
| 6 / 6 | 84.985483 / 86.172550 | 46.40 / 57.07 | +10.67 | −86.61 / −86.67 | 27 / 29 |

B was higher at all seven paired positions in each coda. Its background
was slightly **higher** in the first case and nearly equal in the second.
The digital levels have no calibration to pressure at a whale's ear.
Direction, distance, tag placement, filtering, reverberation and local
flow noise could all change the contrast. A fixed preference for B gives
the same two choices.

### Where scoring stops

Both tables mark both cues `Focal=0`. We take this as a possible outside
source only. For a strict comparison we also need an earlier such match
in the same files within 120 s, a complete history and a single supported
start after the cue. A supported start needs `Focal=1` on one side and
a reciprocal match with `Focal=0` on the other, within 100 ms of the
same elapsed time from cue onset. Both files extend past each window.

| Cue | Earlier reference | Wearer starts in prior 30 s, A / B | Next marked start of **any** role after last click, A / B (s) | Decision |
| --- | --- | --- | --- | --- |
| Row 2 | None | Neither history complete | 30.684 / 30.690 | Abstain |
| Row 6 | Row 2 | 0 / 0, tie | 33.955 / 33.957 | Abstain |

There was no marked wearer series running through either cue or starting
before 0.3 s after it. The mirrored 3–0.3 s before onset had no marked
wearer starts in the available portions. A lacks the first 0.776 s of
that control for row 2. Shifting the next starts by ±100 ms leaves the
earliest one over 30 s away. These are gaps in the annotations.

We found **zero scorable outcomes in two candidate windows**. Even the
one with an earlier reference lacks both a winner and a baseline choice.
There is no accuracy, error rate or confidence interval to report.
Removing this one date leaves no data. Counting clicks as trials would
give spurious precision.

## How we matched the recordings

We used [S04](../../SOURCES.md#s04-may-recordings) from Dominica on
20 May 2018. The Dominica Sperm Whale Project and R/V Balaena crews
collected the recordings. [Gubnitsky, Mevorach, Gero, Gruber and Diamant](https://doi.org/10.1038/s41598-025-97009-z)
describe the collection and annotations. We read the original sheets
and audio. All views and possible overlaps belong to one exploratory
date. No fitting, reserved group or new encounter. We excluded 23 May,
which has only one tag in this release.

* Four A and 17 B files give 68 file pairs. The 675 series contain
  3,986 marks. Local roles are 212 ones, 220 zeros and 243 blanks.
  Blank roles stay unknown.
* Require at least four clicks, equal counts and consecutive intervals
  agreeing within 2 ms. Of 25 possible links, 19 were unique both ways
  across files. All 19 agreed within 15 ms with the median onset offset
  of the **other** unique matches in their file pair. There were nine
  in a15/b19 and ten in a16/b21, with 98 paired click positions.
* Nine pairs had two focal credits, eight had one and two had none.
  Both pairs without a credit had at least five marks, two explicit
  zeros and no competing focal match. Nine of 19 pairs triggered a possible clipping
  exclusion in the primary window, including four with two credits and
  five with one. Both candidates passed.
* Reversing B's intervals yielded zero links. Moving the tested offset
  by ±1 s while keeping the other offsets fixed yielded zero. At 1 ms
  there were 20 links because fewer competitors survived. Both cues
  remained.
* The [earlier replay](two-tag-order.md#replay-on-20-may-2018),
  [paired spectra](../failed/sensor-shape.md) and
  [spectral changes](../failed/spectral-change.md) already used these
  recordings. We recovered 22 matches on the seven-file subset. With all
  files, A16 rows 20, 21 and 24 also match B38 row 7, B27 row 58 and
  B7 row 21 respectively. This explains the three exclusions. Matching
  within each file pair separately also gave 22, with the same two cues.

The two B minus A onset differences were 1,185.633 and 1,187.067 ms.
The largest interval mismatches were 0.150 and 0.133 ms. Across all
nine links in these files the offsets span 1,185.633–1,194.717 ms.
These differences mix file origins, clocks and paths. Sample spacing
is 1/60,000 s. We have no independent drift bound, verified direct
arrivals, attachment intervals, movement records or third caller ID here.
We cannot separate two actual listeners, verify hearing, or establish
causal order from these matches.

## How stable is the acoustic difference?

We used the 2.8–5.7 kHz band from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture).
The [calculation](../../experiments/paired_snr.py) uses a fourth-order
Butterworth design forward and backward. Estimate background power from
the median retained 20 ms block in the second ending 20 ms before onset.
Mask blocks overlapping 10 ms before to 30 ms after strong transients
in 2.5–20 kHz. Peaks in 0.2 ms mean power must reach 64 times the
background median and be at least 12 ms apart. Require half the blocks, no zero block and no sample at
or above 0.9999 in absolute value from background start to 10 ms past
the last mark. For each centered 5 ms window use
`10 log10((power − background) / background)`. Use the same positions
with positive excess on both sides, at least three and half the marks,
then subtract the two medians.

| Check | B minus A on row 2 | B minus A on row 6 |
| --- | ---: | ---: |
| 0.5 / 1 / 2 s background | +3.99 / +3.71 / +3.46 | +10.57 / +10.67 / +10.38 |
| Move marks and background 30 ms later | +4.09 | +5.85 |
| 80 ms background ending 10 ms before each click | +3.56 | +11.55 |
| FFmpeg, Hann windows, 2.8–5.7 kHz | +3.83 | +10.76 |
| FFmpeg, Hann windows, 2–12 kHz | +4.01 | +13.80 |

**A warning from the shifted controls.** At +30 ms the primary medians
fell to −2.87 / +1.22 dB and −4.55 / +1.30 dB, with seven and four usable
positions. B still won. The [second calculation](../../experiments/paired_snr_check.py)
uses total power relative to an unmasked median of 5 ms Hann spectra
with the floor held fixed. In the wider band, +30 ms gave **+5.92 and
+15.66 dB**, larger differences than at the marks. A delayed path or a
recorder effect remains possible.

**Looking for missed calls.** A separate broad-band peak search with
the same power threshold recovered all 28 individual marks within 0.084 ms. In the two response windows it
found 13 / 14 and 17 / 17 peaks on A / B, including 10 and 12 reciprocal
nearest pairs within 10 ms relative to the last cue click. We also saw
nine and twelve pairs in the two seconds before the cues, stopping 10 ms
before onset. These counts use different window lengths. A peak can be an
echo or ongoing activity. None identifies a new caller. Allowing one
missing noninitial mark added no matched cue. Two of seven unmatched
nonfocal series had plausible copies in the opposite waveform (a15.8
and b19.11), with no corresponding role confirmation.

**What was available in time?** This replay used whole worksheets and
zero-phase filters. For known marks, stopping the audio 20 ms after the
last click left both primary medians unchanged. Repeating the join with
only completed rows in the two file prefixes lost row 2 and kept row 6.
The same happened with the other files held fixed. Row 2 needed a later
reference. An online forecast would also need a way to recognize the end
of a coda and credit the source by its decision time.

## Next test

The initial results were known before the public [plan commit](https://github.com/artkruglov/whales2human/blob/4802c432242b6f3f75ed605edd7ef445a1470d25/experiments/paired-snr-plan.md).
The second sheet parse, waveform checks and shorter local background
followed the original analysis. The truncation and ±100 ms tests were
added for this replay. All 19 joins, 76 pair and setting combinations
and 392 paired click rows reproduced the local calculations, including
exclusions. The independent worksheet pass found the same 19 links and
zero marked starts in the two windows. This checks reproducibility only.

Use new encounters selected without looking at the response. Require
independent timing and wearer checks, a verified third source, comparable
recent activity and changes in which side has higher SNR within a pair.
Score both rules on identical opportunities, hold out whole encounters and
check whether the advantage survives a fixed-tag choice and shifts within
the same bout. No improvement over prior activity counts against the
prediction. With missing roles or no change of side, abstain.
