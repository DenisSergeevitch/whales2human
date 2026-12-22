# T-1218 · Recorded outputs

[Page](../theories/current/vertical-line.md) · [Script](vertical_line.py) · [Replay](README.md#shape-of-the-2018-array)

`python3 -I experiments/vertical_line.py "$D" --procs 3`

```text
== The cable's sync pulse: files in which it falls within a sample of the full second, and its height
  channel 1: 30 of 30, 7 to 43 times the usual jump
  channel 2: 0 of 0 (an empty channel)
  channel 3: 30 of 30, 4 to 35 times the usual jump
  channel 4: 30 of 30, 4 to 21 times the usual jump
  channel 5: 29 of 30, 3 to 21 times the usual jump
== 28790 clicks on channel 3 in 30 files
  the click of vertical-order.md, delays to 1, 4 and 5: +44.48, -15.19, +15.92 ms; published +44.47, -15.19, +15.93
  left out below: 11353 from minute 18 on, half of them within 0.03 s of the last; 9% of those matched on 4 and 5 reach channel 3 first, both others over 12 ms later (before: 0.8%)
== Delays between neighbouring hydrophones, clicks matched at 0.85 or better
  20 m allow at most 13.0 ms at 1540 m/s
  ms:            0-12       12-13       13-14       14-15       15-15.5   15.5-16       16-16.25 16.25-16.5   16.5-16.75 16.75-17       17-17.5   17.5-18       18-20
  5 and 3:      2339         265         384        1045         602         561         106         35           2           0           0           1           0
    2736 from 13 to 18 ms; edge 16.27 ms, 25.1 m; from below 16.31, from above 16.08
  3 and 4:      3242         430         437         518         161         37           8           1           1           1          10           0           2
    1174 from 13 to 18 ms; edge 16.06 ms, 24.7 m; from below 16.21, from above 15.89
  52 sounds from the top end reach 1, 5, 3 and 4 in turn; from 1 to 4 they take 61.3 ms (median), 94 m instead of 80
== Least bend between the sections 5-3 and 3-4 that a distant source needs, median and 90th percentile
  min 0-2: 3 and 8, min 2-4: 12 and 21, min 4-6: 26 and 30, min 6-8: 28 and 31, min 8-10: 26 and 29, min 10-12: 26 and 30, min 12-14: 25 and 29, min 14-16: 24 and 28, min 16-18: 24 and 31 degrees
== Sources told apart by the delays to 4 and 5 alone, tracks of 25 or more clicks
  at the same moment and at least 1 ms apart: median 5, mostly 3 to 6, at most 6
  gaps between the clicks of a track: 4% under 0.4 s, 75% to 0.8, 12% to 1.2, 9% longer
  31 of 791 gaps of 0.8 to 1.2 s have a click with the same delays in their middle half
```

- **Exploratory.** The script was written after we had looked at the delays. There was no plan to freeze, because no whale's response is tested.
- **Independent of our detector.** The delays of one click agree with those of [#43](../theories/failed/vertical-order.md), which come from two other detectors.
- **Channel 5.** In one of the 30 files its pulse does not stand out from the noise.
- **The count of sources** is not a count of whales. Two whales less than 1 ms apart in both delays count as one. One whale whose track broke can count twice.
- **Corrected after review.** When two tracks fitted a click, the first version of the tracker favoured the one that had waited longer. So two tracks shared one click train. @DenisSergeevitch [counted](https://github.com/DenisSergeevitch/whales2human/pull/1218#pullrequestreview-6457633016) a click in the middle of 81% of the gaps of 0.8 to 1.2 s. The last line of the output now counts such gaps.
- **The end is left out.** From minute 18 on a sound ticks every few hundredths of a second next to channel 3 and reaches both neighbours later. Its match on another channel can land on the wrong tick. An internal review found that it had raised the limit between channels 3 and 4 to 16.85 ms in an earlier version of this output.
