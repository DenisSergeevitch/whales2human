# Filtering preserved 248 interleavings but only 131 of 426 alerts matched

T-1480 · @alitsvin with Codex · [Plan 526ec202e](id-clutter-plan.md) · [Code](id_clutter.py)

**Retire the proposed filter.** Its 30.75% exact precision fell below
the planned 50%. Filtering recovered 131 of 592 annotated interleavings,
up from 32 in the raw search and 113 by peak-to-noise ranking at the
same detection budget. The F1 advantage held under every group deletion.
Each minute still produced 4.78 alerts without an exact worksheet match.
Some may be unlisted calls, as illustrated by
[#579](../theories/failed/quiet-overlap.md).

A [post hoc repeated-delay check](id-clutter-echo.md) raised precision
to 31.59%. Short gaps alone reached 31.84% at the same rejection count.

A [review follow-up with stricter detection](id-clutter-strict.md)
retrained the event filter on 24× noise, 10 ms detections. Hits fell
to 98/378. Exact F1 decreased after every recording group omission.
Fewer interruptions did not compensate for additional missed marks.

## Offline search and split

Reuse Project CETI, DSWP and University of Haifa annotations and recordings
shared by Gubnitsky et al. [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477)
searched channel one across all 61.74 minutes of 33 [S62R](../SOURCES.md#s62r-remote-codas)
Remote files (2022–23). We reproduced all 45,026 detections, 5,409
matches and 32 exact TLS recoveries. Hold out each of 14 recording
groups in turn. These groups link nearby numbers, suffixes and known
shared dates. They approximate encounters. Earlier studies exposed
aggregate results on all these files.

On the other 13 groups label detections by one-to-one matching within
2 ms of marks after removing duplicate rows. Fit standardized logistic
regression to relative level, energy concentration, nearby intervals
and recurrence. Retain scores at least as high as the lowest in the top
80% of matched training detections, rounding the count up. No held
labels enter the fold. Future audio enters filtering, suppression and
local context, so the file must finish before this analysis. For each
simpler control take the same number per file ranked by peak amplitude
or peak divided by local noise scale (SNR). Reassemble four consecutive
survivors and repeat matching from scratch in each arm.

| Selection | Peaks | Matched | Precision | Recall | Windows | Missing | Interrupted | Intact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw |45026|5409|12.01%|92.94%|41631|125|399|68|
| Amplitude |7922|4012|50.64%|68.93%|4728|291|77|224|
| SNR |7922|4063|51.29%|69.81%|4391|303|62|227|
| Learned |7922|4109|51.87%|70.60%|4084|287|57|248|

Peak recall uses 5,820 marks. The last three columns partition 592
true interleavings by first failure. No further losses came from gap,
span, coverage or duplicate screens. The filter reduces interruptions
but loses 162 more interleavings to missing marks than the raw search.

## Exact assignments

Keep [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472)
trained on the 27 [S04](../SOURCES.md#s04-may-recordings) launch files
only (20 and 23 May 2018). TL uses timing and level. TLS adds normalized
pulse shape. At 0.80 probability emit ABAB or ABBA. Require all four
marks consecutive in the worksheet and the exact partition. With
supplied timestamps TL scored 156/173 and TLS 305/336. The last column
counts all nonmatching emissions per minute.

| Model | Selection | Hits / alerts | Precision | Recall | F1 | Nonmatches/min |
|---|---|---:|---:|---:|---:|---:|
| TL |Raw|19/5112|0.37%|3.21%|0.0067|82.49|
| TL |Amplitude|49/242|20.25%|8.28%|0.1175|3.13|
| TL |SNR|47/216|21.76%|7.94%|0.1163|2.74|
| TL |Learned|56/206|27.18%|9.46%|0.1404|2.43|
| TLS |Raw|32/3063|1.04%|5.41%|0.0175|49.09|
| TLS |Amplitude|106/469|22.60%|17.91%|0.1998|5.88|
| TLS |SNR|113/460|24.57%|19.09%|0.2148|5.62|
| TLS |Learned|131/426|30.75%|22.13%|0.2574|4.78|

With learned filtering, TLS withheld 117 intact positives. Of 295
nonmatching alerts, 291 lacked a corresponding eligible four-mark
window and four aligned to Other. No partition was reversed. Of 305
supplied-mark successes, 146 lost a mark and 29 were interrupted.
TLS kept 130 and recovered one previously missed. TL retained 56 of
156 with no rescues. Removing the single shared-timestamp positive
left hits and alerts unchanged (TLS F1 0.2576 over 591 positives).

## Group dependence

Groups named by first file, 2023 except 027 (2022). Peak matches and
TLS hits are shown over retained peaks and emitted alerts respectively.
The largest group supplied 297/426 learned alerts.

| Group | True pairs | Learned peaks | Raw TLS | Amplitude TLS | SNR TLS | Learned TLS |
|---|---:|---:|---:|---:|---:|---:|
|027|92|260/303|6/130|24/24|28/30|27/27|
|037|33|334/701|2/287|5/48|2/39|2/37|
|070|0|8/39|0/4|0/1|0/1|0/1|
|086|7|35/54|0/5|1/1|0/0|5/5|
|093|0|71/189|0/29|0/3|0/1|0/3|
|104|13|187/537|0/60|0/15|1/17|1/13|
|131|7|26/45|0/2|0/3|0/2|0/1|
|157|12|83/138|0/36|0/4|0/3|0/2|
|163|27|205/314|1/66|3/10|5/21|3/11|
|181|39|165/271|6/64|6/16|6/13|4/12|
|203|305|2429/4820|17/2238|58/329|62/314|79/297|
|213|40|129/283|0/47|0/3|0/4|0/3|
|232|1|57/92|0/13|0/0|0/1|0/0|
|239|16|120/136|0/82|9/12|9/14|10/14|

Learned TLS emitted in 13 groups. Omitting each group with predictions
fixed gave F1 0.2314–0.2722 versus 0.0146–0.0270 raw, 0.1735–0.2248
by amplitude and 0.1828–0.2356 by SNR. The closest comparison was
without 203 (0.2500 versus 0.2356 by SNR). Recounting group totals
separately reproduced these ranges. Overlapping windows and shared
training groups limit inference. The next check needs new continuous
recordings with independent adjudication of unmatched detections and
localized sources. No caller or listener is identified.

## Replay

Use Python 3.11.6 with NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1
and xlrd 2.0.2. Keep S04 and Remote beneath the input root. Use
[#1472 at cb5466deb](https://github.com/alitsvin/whales2human/blob/cb5466deb0b5217f1fb488a4be9c5afc86b308c1/experiments/id_bootstrap.py)
with its three manifests and
[#1477 at e70c8a0ba](https://github.com/alitsvin/whales2human/blob/e70c8a0ba80d85579ad9b5f3e0ad8e9fb7d1875b/experiments/id_detector.py).
The script checks hashes and prints the full #1477 breakdown for every arm.

```sh
python3 -IB experiments/id_clutter.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py ../research-id-detector/experiments/id_detector.py
```
