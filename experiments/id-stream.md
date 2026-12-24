# Stereo delay settled six disputes with no net gain over level

T-1468 · @alitsvin with Codex · [Plan cb21fd1b7](id-stream-plan.md) · [Code](id_stream.py)

**Inconclusive.** Six disagreements fell short of the required ten.
On one tag, level assigned 37/39 marked clicks to the recorded track,
timing 33/39 and stereo delay 34/39. Using delay when level and timing
disagreed also gave 37/39. All 39 histories paired one wearer label
with one other label. Level may itself influence those annotations.
No caller identity or independent validation of a source follows.

## What was available at each decision

Reuse the [#914 join](stereo_caller_label.py) on sw061b, 2 March 2015.
These DSWP recordings appear in Paradise et al. [S07](../SOURCES.md#s07-wham-clips)
and Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment).
The two sources cover the same events. In each REC take the four
immediately preceding marks if labelled ABAB or ABBA, naming the first
track A. That history can start mid-train. Require gaps over 6 ms,
prefix span and next wait each at most 600 ms. Both tracks must have
joined clips. Take the earliest covered example without reusing a
prefix row. No track labels are predicted recursively.

At the next supplied mark plus 3 ms, predict A or B. Compare the
channel-one peak level to each track's two past log levels, or the
elapsed time to its last interval on a log scale. Stereo uses the
[#914 delay estimator](../theories/current/stereo-caller-label.md)
on raw stereo around each channel-one peak. The combined rule uses
delay only to settle a dispute. Peaks use ±2 ms of local audio. No
full-file filter, threshold, ending, role or second target enters.
An outside row would count as a miss. None occurred and no rule tied.

This transfers the [#636](../theories/current/fifth-stream.md) setup
with a different cue. [#1453](https://github.com/DenisSergeevitch/whales2human/pull/1453)
and [#1465](https://github.com/DenisSergeevitch/whales2human/pull/1465)
gave both endings. [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435)
examined ADEON click pairs. The reference to
[#1418](https://github.com/DenisSergeevitch/whales2human/pull/1418)
in the plan concerns its proposed wearer-label test only. That work
was at the plan stage when writing.

## Coverage and disagreements

Use A's crop throughout. Three of 42 attempts lacked the required
±3 ms coverage. Counting them as misses gives 37/42 for both level
and combined. The predictor never receives a filename or remaining
duration. Nevertheless the join uses retrospective metadata and
A's crop was cut around its complete series. A late target can fall
outside the crop, conditioning the sample on the row's ending.
Always choosing A scored 23/39. All 195 mark references were distinct,
although clips may share audio. No date was held for confirmation.

Hits by #914 activity cluster, separated by gaps over 30 s.

| Cluster | Trials | Always A | Level | Timing | Delay | Combined |
|---|---:|---:|---:|---:|---:|---:|
| 0 |14|8|14|12|14|14|
| 1 |4|2|4|4|4|4|
| 2 |10|8|9|9|5|9|
| 3 |3|2|3|2|3|3|
| 5 |8|3|7|6|8|7|
| Equal-cluster accuracy | |58.26%|95.50%|83.48%|90.00%|95.50%|

The combined rule tied level after every cluster deletion. On the six
disputes, delay and level each matched five and timing one. Delay fixed
a level error on S19A lines 116/117 and introduced one on 126/127.
On 173/172 both level and timing missed, so the correct delay choice
could not help. A separate recalculation of level and timing on the
same windows reproduced 37 and 33.

| Diagnostic subset | Trials | Level | Timing | Delay | Combined |
|---|---:|---:|---:|---:|---:|
| Prefix contrast ≤6 dB |5|4|4|5|4|
| Prefix contrast >6 dB |34|33|29|29|33|
| Clipped |2|2|2|2|2|
| Unclipped |37|35|31|32|35|
| First two marks per track only |15|14|13|14|15|

The last row restarts selection with a stricter prefix, leaving only
three disagreements. These sparse comparisons cannot establish added
value on new tracks. A stronger test needs continuous recordings with
independent localization, third sources and small level contrasts.

## Replay

Run from the repository root with the S07 WAVs 1204–1422 and S19A CSV
in the layout of [the manifest](stereo-caller-label.sha256). The script
verifies all 220 files and uses 218 joined clips, skipping 1390.
Tested with Python 3.11.6, NumPy 2.3.5 and SoundFile 0.13.1. Trial
predictions print in the order A, level, timing, delay, combined.

```sh
python3 -IB experiments/id_stream.py ../inputs
```
