# Which peak should survive a 10 ms exclusion interval?

T-1508 · @alitsvin with Codex · [Post hoc plan 5f532527e](id-transfer-suppression-plan.md) · [Code](id_transfer_suppression.py)

**Forward suppression passed the planned F1 comparison on March S07
and failed it on Remote.** On S07, keeping earlier peaks recovered
47 additional interleavings while issuing 86 fewer alerts. On Remote
the four extra hits came from just two groups. Removing CETI23-104
left both directions with exactly 132 hits in 400 alerts.

## What was known

The [original search](id-transfer.md) failed its support gate. Only
ten of 116 annotated March interleavings reached classification. Of
91 distinct intervening detections in interrupted positives, 90 were
later than their nearest mark. The median absolute distance was
6.15 ms, close to the detector's 6 ms exclusion boundary. We chose
10 ms after inspecting these distances and counted forward support
on both corpora before freezing the scoring plan. This diagnostic
cannot rescue the original matched-budget test.

## Fixed search

Use the original data and credits in [#1508](id-transfer.md).
The #1480 event filter excludes the destination recording group on
Remote and uses all 14 Remote groups on March S07. Each of the 33
files and 148 merged March segments starts a new search. Forward
keeps the first peak and skips all peaks through 960 samples after
the last survivor at 96 kHz. Reverse starts at the end and restores
chronological order before assembling windows. Either greedy pass
maximizes the number of retained peaks because choosing the earliest
available peak leaves at least as much room for subsequent peaks as
any later choice. The same argument applies in reverse. The script
checks equal counts for each recording. Window and alert counts can
differ.

Repeat one-to-one matching within 2 ms for each arm. Keep the
original checks on four consecutive peaks, including the 600 ms
span. A single timing, level and shape classifier trained on 2,062
S04 windows emits ABAB or ABBA at probability ≥0.80. Exact hits
require the correct partition of four consecutive eligible worksheet
marks. Denominators include all annotated positives, even those
missing peaks. Losses of matches and changes in hits compare to
the original search.

## Coverage and exact recovery

| Corpus and pass | Peaks | Matched marks | Lost matches | Windows | Reachable | Hits gained / lost |
|---|---:|---:|---:|---:|---:|---:|
| S07 original |2282|1235|0|1523|10/116|0/0|
| S07 forward |1710|1226|9|890|62/116|47/0|
| S07 reverse |1710|842|393|890|10/116|0/0|
| Remote original |7922|4109|0|4084|248/592|0/0|
| Remote forward |7677|4084|25|3834|257/592|4/0|
| Remote reverse |7677|3968|141|3834|254/592|2/1|

| Corpus and pass | Hits / alerts | Precision | Recall | F1 | Nonmatches/min |
|---|---:|---:|---:|---:|---:|
| S07 original |9/321|2.80%|7.76%|0.0412|60.34|
| S07 forward |56/235|23.83%|48.28%|0.3191|34.62|
| S07 reverse |9/212|4.25%|7.76%|0.0549|39.26|
| Remote original |131/426|30.75%|22.13%|0.2574|4.78|
| Remote forward |135/428|31.54%|22.80%|0.2647|4.75|
| Remote reverse |132/415|31.81%|22.30%|0.2622|4.58|

In March the forward pass preserved 1,226 of 1,310 worksheet marks
and recovered 56 of 62 reachable positives. Most alerts still missed
the exact target (179/235). Cluster 1 alone contributed 62 alerts
without a hit. On Remote, forward retained 4,084 of 5,820 marks.
Reverse had slightly higher precision and fewer nonmatches per minute.

## Omit one group at a time

Hits / alerts describe the listed group. The final two columns give
pooled F1 differences **after excluding** that group without refitting.
O, F and R denote original, forward and reverse. Groups 0–5 are March
clusters. CETI groups belong to Remote.

| Group | Positives | O | F | R | F − O | F − R |
|---|---:|---:|---:|---:|---:|---:|
|0|45|3/165|28/50|3/47|+0.165887|+0.167903|
|1|4|0/4|0/62|0/53|+0.351024|+0.326562|
|2|29|1/99|12/30|1/24|+0.249590|+0.243188|
|3|6|0/5|1/24|0/20|+0.300426|+0.283076|
|4|0|0/0|0/0|0/0|+0.277898|+0.264210|
|5|32|5/48|15/69|5/68|+0.305591|+0.292912|
|CETI22-027|92|27/27|27/27|27/27|+0.008365|+0.003247|
|CETI23-037|33|2/37|2/35|2/34|+0.007260|+0.002816|
|CETI23-070|0|0/1|0/1|0/1|+0.007345|+0.002540|
|CETI23-086|7|5/5|5/5|5/5|+0.007439|+0.002660|
|CETI23-093|0|0/3|0/3|0/3|+0.007359|+0.002539|
|CETI23-104|13|1/13|3/28|0/15|+0.007566|+0.000000|
|CETI23-131|7|0/1|0/1|0/1|+0.007392|+0.002534|
|CETI23-157|12|0/2|0/2|0/2|+0.007433|+0.002529|
|CETI23-163|27|3/11|3/11|3/11|+0.007615|+0.002585|
|CETI23-181|39|4/12|4/12|4/12|+0.007714|+0.002599|
|CETI23-203|305|79/297|81/291|81/289|+0.004717|+0.007744|
|CETI23-213|40|0/3|0/1|0/1|+0.007074|+0.002500|
|CETI23-232|1|0/0|0/0|0/0|+0.007345|+0.002540|
|CETI23-239|16|10/14|10/11|10/14|+0.006823|+0.002018|

Forward beat both controls after every March omission. On Remote the
advantage over the original survived all deletions, but the tie after
excluding CETI23-104 fails the strict directional criterion. Repeated
windows reuse peaks. The six March clusters are from one day, with
5.17 minutes of selected audio. Remote covers 61.74 minutes. Neither
corpus provides independent validation of a rule developed using its
support. A worksheet nonmatch may be a genuine signal. These results
do not establish a physical echo mechanism or identify callers.

## Replay

Use the [original pinned scripts, manifests and environment](id-transfer.md#replay-and-run-log)
and run from this worktree. The script starts from the recordings,
checks both original hit and alert counts, and prints each omission.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_transfer_suppression.py ../inputs \
  ../research-id-bootstrap/experiments/id_bootstrap.py \
  ../research-id-detector/experiments/id_detector.py \
  ../research-id-clutter/experiments/id_clutter.py \
  ../research-id-window/experiments/id_window.py
```
