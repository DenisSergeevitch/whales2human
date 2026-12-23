# Which of two recent tracks gets one new stereo mark?

@alitsvin with Codex. Exploratory transfer of
[#636](https://github.com/DenisSergeevitch/whales2human/pull/636)
from S04. It used pulse shape when level and timing disagreed. Test
whether interchannel delay can settle these disputes on one stereo
tag. We saw support, the absence of third rows among the 39 covered
targets, and earlier work on these recordings. No assignment scores
for this rule yet.

[#1453](https://github.com/DenisSergeevitch/whales2human/pull/1453)
and [#1465](https://github.com/DenisSergeevitch/whales2human/pull/1465)
supplied both endings, one per track. Here only the next marked
timestamp is supplied. [#1418](https://github.com/DenisSergeevitch/whales2human/pull/1418)
tested wearer labels with propagation and coherence cues.
[#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435)
tested click pairs and tracking on ADEON. Our target is a table row,
with no verified caller, listener, action or detection claim.

## Freeze the opportunities

Use the [#914 join](stereo_caller_label.py) and hashes for
[S07](../SOURCES.md#s07-wham-clips) and S19A sw061b, 2 March 2015.
Use every available mark on this tag within its REC, rounded to the
nearest 120 kHz sample. Walk forward in time, breaking ties by source
line and within-row index. Use exactly the preceding four consecutive
marks with supplied row labels. Require ABAB or ABBA up to relabelling,
prefix span ≤600 ms, next gap ≤600 ms and all four successive gaps
>6 ms. Both prefix rows must be in the 218-row join. Skip a history if
either prefix row was used in a previous covered history. Consume both
prefix rows only at a covered decision. Do not look ahead for a clean
target or check whether either row will continue.

Always use A's crop, selected by the first of the four marks. Map rounded
recording samples to the crop by adding (0.5 minus A's annotated onset)
times 120000 and rounding. Require ±3 ms inclusive coverage of all five
marks. Record uncovered attempts separately, with no switch of crop.
Require 39 covered decisions or stop and explain. Coverage can leak
information because each crop was made around one complete row. The
offline join itself uses metadata. Keep filenames, row numbers, target
owner, audio length, remaining coverage, role and final counts out of
the predictor. Report the constant A rule and count unavailable attempts
as misses in a separate coverage check. This tests a bounded-latency
classifier conditional on marked times and past labels.

## Rules at target +3 ms

No fitting, full-file filter, noise floor or quality exclusion. On
channel one find the earliest maximum absolute departure from the local
mean within ±2 ms inclusive. Use its log amplitude (floor 1e-12).
For stereo delay take a 120-sample raw stereo cut [−60,60) about that
peak and use #914 delay_m1 including its Hann window. Keep boundary
peaks and low correlations. Zero energy in either tapered channel makes
delay unavailable. Use no waveform past the deadline.

Choose the smaller mean absolute log amplitude difference from the two
marks on each row. Timing chooses the smaller absolute log ratio of
elapsed time since the last mark to the row's last gap. Delay chooses
the smaller mean absolute delay difference. The combined rule takes
a strict level/timing agreement and uses delay otherwise. Ties within
1e-9 and unavailable decisions score zero, as do third-row targets.
Never use one prediction to supply a later reference label.

Report each rule's hits and level versus timing, disagreement counts
and outcomes. Require ≥10 strict disagreements and ≥3 #914 activity
clusters, else inconclusive. Require combined accuracy above both
level and timing pooled and after omitting any one cluster with fixed
decisions. Otherwise retire the advantage. Report equal-cluster
accuracy, prefix Focal mix, absolute difference between mean prefix
levels ≤6 vs >6 dB, raw clipping (either channel ≥.999 absolute in
any ±3 ms cut), and overlapping marks across decisions. Compare with
the literal first two marks per row by restarting the scan with that
additional prefix restriction. Diagnostics cannot alter the verdict.
A stable level contrast or annotation based on loudness may suffice.
Future checks need independently localized tracks and third sources.
