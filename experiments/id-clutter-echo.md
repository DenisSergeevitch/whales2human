# Repeated short delays explain little of the alert mismatch

T-1480 · @alitsvin with Codex · [Post hoc plan 97dc21edb](id-clutter-echo-plan.md)
· [Replay](id_clutter_echo.py)

**The flag met its narrow precision and retention targets.** Precision
rose from 30.75% to 31.59%, retaining 127/131 correct assignments.
Rejecting the same number by shortness alone kept one more correct
assignment. The repeated-delay rule lowered F1 and left 275 unmatched
alerts. The [original filter](id-clutter.md) still fails its 50%
precision target. The test cannot identify echoes.

## Frozen alerts

Reuse all 426 learned-filter TLS alerts in the [#1480 replay](id-clutter.md#replay).
The [S62R](../SOURCES.md#s62r-remote-codas) Remote files and
[S04](../SOURCES.md#s04-may-recordings) training clips come from
Project CETI, DSWP and University of Haifa annotators, shared by
Gubnitsky et al. The screen uses the existing offline predictions.
No new training, reassembly or tuning follows rejection.

Of 299 predicted ABAB windows, 101 matched exactly. All 127 ABBA
windows (30 matches) remain untouched. In ABAB, the second detection
might repeat the first after a short delay, and the fourth repeat
the third. Flag both gaps ≤50 ms differing by at most 1 ms. The two
tracks could instead have similar rhythms. The worksheet can also
omit real calls.

## Rejection controls

All rules operate on the 56 ABAB alerts with both gaps ≤50 ms.
Compare rejection of every such alert, signed level changes agreeing
within 3 dB, and absolute normalized waveform similarity ≥0.80 in
both pairs. The last three rules reject exactly 24 alerts each by
ranking the maximum gap, level-change discrepancy or weaker similarity.
Rejections list correct / nonmatching alerts. Retention uses the 131
original hits. Recall uses all 592 positive windows. The last column
counts nonmatches per original minute.

| Rule | Rejected | Kept hits / alerts | Precision | Retention | Recall | F1 | Rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| None |0/0|131/426|30.75%|100%|22.13%|0.2574|4.78|
| Repeated delay |4/20|127/402|31.59%|96.95%|21.45%|0.2555|4.45|
| Both short |15/41|116/370|31.35%|88.55%|19.59%|0.2412|4.11|
| Similar level change |15/35|116/376|30.85%|88.55%|19.59%|0.2397|4.21|
| Similar waveforms |0/0|131/426|30.75%|100%|22.13%|0.2574|4.78|
| Shortest gaps |3/21|128/402|31.84%|97.71%|21.62%|0.2575|4.44|
| Closest level changes |8/16|123/402|30.60%|93.89%|20.78%|0.2475|4.52|
| Closest waveforms |8/16|123/402|30.60%|93.89%|20.78%|0.2475|4.52|

Only four of 14 groups contributed flagged alerts. Group 086 lost
one correct match and no mismatches, 163 lost three correct and seven
mismatches, 203 lost eleven mismatches and 213 lost two mismatches.
Removing one group at a time with fixed predictions gave a precision
increase of 0.60–1.08 percentage points and retention of 92.31–99.22%.
These are dependent comparisons on previously examined recordings.

## Disjoint alerts

Take the earliest alert in each file and skip later alerts sharing
a detection with any selected alert. There were 147 ABAB (39 correct)
and 99 ABBA (17 correct). Precision changed from 56/246 (22.76%) to
53/229 (23.14%), retaining 94.64% of correct alerts. Recall fell from
9.46% to 8.95% and F1 from 0.1337 to 0.1291. The nonmatching rate
fell from 3.08 to 2.85 per minute. At 17 rejections the shortest gaps
kept 54 correct, level change 53 and waveform similarity 51. Omitting
group 203 left retention at 89.29%, below the 90% gate in this
sensitivity check. The next test needs synchronized receivers with
independently verified propagation paths.

## Replay

Use the [same environment and pinned dependencies](id-clutter.md#replay).
The script checks the #1480 filter digest and the original alert counts,
then prints both analyses with all group deletions.

```sh
python3 -IB experiments/id_clutter_echo.py ../inputs ../research-id-bootstrap/experiments/id_bootstrap.py ../research-id-detector/experiments/id_detector.py
```
