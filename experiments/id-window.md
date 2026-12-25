# Training on detected windows missed 76 previous hits and gained three

T-1486 · @alitsvin with Codex · [Plan 0e2b4e27b](id-window-plan.md) · [Code](id_window.py)

**Retire the proposed rule.** Adding event quality to a model trained
on detected windows gave 58 exact matches in 160 alerts. Precision
rose from 30.75% in #1480 to 36.25%, below the 50% target. Recall
fell from 22.13% to 9.80%, below 15%. Reducing nonmatching alerts
from 4.78 to 1.65 per minute came at a large cost.

## Why hold out two groups?

Reuse the 33 [S62R](../SOURCES.md#s62r-remote-codas) Remote files
from 2022–23 and the 27 [S04](../SOURCES.md#s04-may-recordings)
launch files on 20 and 23 May 2018, from Project CETI, DSWP and
University of Haifa annotators, shared by Gubnitsky et al. Prior
studies used these recordings. The detector sees the whole file.
Worksheet agreement cannot establish who emitted a click.

The [#1480](https://github.com/DenisSergeevitch/whales2human/pull/1480)
baseline learned a Remote peak filter but assigned four-click windows
using an S04 classifier trained at annotated times. Here we also train
the assignment model on Remote detections. Ordinary cross-fitted
training windows would leak information because the filter applied
to a training group could have learned from the final test group.

For each of 14 outer groups G, fit the peak filter on the other 13.
To build training windows for the second model, detect each other
group H using only the 12 groups excluding both G and H. This requires
14 outer fits and 91 distinct inner fits shared across directions.
Scale features and set the peak retention cutoff inside each fit.
The code checks exclusions, caches local audio features, and checks
for shared cuts across groups. It matches cached test features exactly
against fresh #1480 extraction and verifies alignments against
[#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477).

Match within 2 ms and train to recover exact ABAB and ABBA worksheet
partitions. Include every other candidate as Other, even detections
without a worksheet match. Those could include unlisted calls.
The inner pools ranged from 1,274 to 4,131 windows. All outer models
used the same 7,922 survivors of 45,026 detected peaks. Of 592 target
interleavings, 287 lost a mark and 57 had intervening detections.
Only 248 reached the classifier among 4,084 windows in 61.74 minutes.

## Exact recovery

TLS uses timing, level and normalized waveform similarity. TLSQ also
takes four held-out peak logits, their minimum and mean. Both use
the same unweighted softmax fit. The primary rules require a pairing
probability above 0.50. The old baseline and fixed sensitivity use
at least 0.80. F1 equals twice the hits divided by alerts plus 592.

| Rule | Hits / alerts | Precision | Recall | F1 | Abstained | Nonmatches/min |
|---|---:|---:|---:|---:|---:|---:|
| #1480 |131/426|30.75%|22.13%|0.2574|3658|4.78|
| TLS |46/143|32.17%|7.77%|0.1252|3941|1.57|
| TLSQ |58/160|36.25%|9.80%|0.1543|3924|1.65|
| TLS at 0.80 |15/37|40.54%|2.53%|0.0477|4047|0.36|
| TLSQ at 0.80 |15/37|40.54%|2.53%|0.0477|4047|0.36|

TLSQ emitted in eight groups and cleared the 50-alert, five-group
minimum. All 102 incorrect TLSQ alerts lacked an eligible corresponding
window. No matched Other or reversed partition occurred. TLS likewise
had 97 unsupported alerts and gained one hit while losing 86 versus
#1480. The baseline had 291 unsupported alerts and four matched Other
errors. Excluding the single shared-time positive left all hit counts
unchanged (TLSQ F1 0.1545). At 0.80 each new rule lost 116 baseline
hits and gained none.

## Group dependence

Groups use the first file number, 2023 except 027 (2022). Each model
cell gives hits / alerts. Groups approximate encounters and share
training data. Single-group deletions keep predictions fixed.

| Group | Windows | True pairs | #1480 | TLS | TLSQ |
|---|---:|---:|---:|---:|---:|
|027|113|92|27/27|8/8|9/9|
|037|274|33|2/37|1/16|1/16|
|070|3|0|0/1|0/0|0/0|
|086|31|7|5/5|0/0|1/1|
|093|56|0|0/3|0/0|0/0|
|104|308|13|1/13|0/0|0/1|
|131|19|7|0/1|0/0|0/0|
|157|70|12|0/2|0/0|0/0|
|163|218|27|3/11|0/0|0/0|
|181|126|39|4/12|0/1|1/2|
|203|2618|305|79/297|37/116|44/127|
|213|149|40|0/3|0/1|0/1|
|232|45|1|0/0|0/0|0/0|
|239|54|16|10/14|0/1|2/3|

TLSQ stayed above retrained TLS but below #1480 after each deletion.
The F1 ranges were 0.0875–0.1632, 0.0573–0.1326 and 0.2314–0.2722
respectively. Without 203, only 14 TLSQ hits remained. These ranges
describe sensitivity to shared material. No independent confirmation
or uncertainty estimate across populations is available.

## Retrospective comparison at the same alert count

After the primary scores we separated ranking from threshold choice.
For each file keep as many alerts as #1480 issued there. Rank all
detected windows by the higher probability of ABAB and ABBA. Choose
that pattern, favoring the earlier window on score ties. The baseline
ranking reproduced every original decision. Keep all fits fixed.
The quota needs a completed file and the original classifier.

| Model | Hits / alerts | Precision | Recall | F1 | Gained / lost vs #1480 |
|---|---:|---:|---:|---:|---:|
| #1480 |131/426|30.75%|22.13%|0.2574|0 / 0|
| TLS |144/426|33.80%|24.32%|0.2829|33 / 20|
| TLSQ |151/426|35.45%|25.51%|0.2967|36 / 16|

TLSQ gained 20 net hits, 15 in group 203. It missed one more than
#1480 in group 163. Across all group omissions, TLSQ gained 5–21 hits
over #1480 and 1–8 over TLS. TLS gained 4–15 over #1480. A separate
sum of group results reproduced these ranges. TLSQ still had 251
unsupported alerts and 24 matched Other windows. The ranking result
cannot rescue the frozen threshold. A follow-up should freeze a quota
on separate data and adjudicate unmatched detections independently.

A further post hoc recount confirmed the independent check on repeated
windows. Count each unordered pair of worksheet rows once per file,
crediting it if any eligible window matched exactly. The 592 positives
covered 176 distinct pairs. At the same file quotas, #1480 recovered
56 and TLSQ recovered 69, adding 16 and losing three. The gain ranged
from 6 to 13 pairs across group deletions. Without 203 it was 31 versus
25 of 73. Rows may still recur across pairs and recordings may overlap.
This measures coverage of annotated pairs, without identifying animals.

## Replay

Run from the repository root with S04 and Remote beneath the input
root. Use [#1472](https://github.com/alitsvin/whales2human/blob/cb5466deb0b5217f1fb488a4be9c5afc86b308c1/experiments/id_bootstrap.py)
and its manifests, [#1477](https://github.com/alitsvin/whales2human/blob/e70c8a0ba80d85579ad9b5f3e0ad8e9fb7d1875b/experiments/id_detector.py)
and [#1480](https://github.com/alitsvin/whales2human/blob/1bd77d7244796f0e0054042b70f0cf2027956456/experiments/id_clutter.py).
The script checks their hashes and prints every fold, deletion and
shared-time check. Tested on Python 3.11.6 with NumPy 2.3.5, SciPy
1.17.1, SoundFile 0.13.1 and xlrd 2.0.2. A second full run after
adding the retrospective comparison reproduced all primary scores.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_window.py ../inputs \
  ../research-id-bootstrap/experiments/id_bootstrap.py \
  ../research-id-detector/experiments/id_detector.py \
  ../research-id-clutter/experiments/id_clutter.py
```
