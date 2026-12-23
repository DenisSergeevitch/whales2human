# No competing seeds in either direction under detector disagreement

[Plan](id-asymmetric-plan.md) · [Manifest and replay](id-asymmetric-replay.md)
· [384 anchors](id-asymmetric-counts.txt) · [705 anchors](id-asymmetric-reverse.txt)

[Derived marks](id-asymmetric-marks.csv) · [Block recount](id-asymmetric-recount.txt)
· [Recount instructions](id-asymmetric-replay.md#check-support-without-audio)

The intended comparison is **unidentified**. Among 30 previously
unused pairs on seven dates, none of 270 aligned blocks had two
eligible early tracks on AMAR384. The reciprocal check also found
none on AMAR705. No outside trials occurred even for singletons.
The two directions share audio events and must not be added.

| Anchor | No seed | One seed | Later marks | Local calls | Residual calls | Timing required |
|---|---:|---:|---:|---:|---:|---:|
| 384 | 268 | 2 | 1 | 1 | 1 | 1 |
| 705 | 252 | 18 | 83 | 65 | 51 | 33 |

All issued suggestions agreed with the single available label. An
always-accept rule would recover every one. This cannot measure
rejection or quantify a second receiver's benefit. The two primary
windows were November 10 (one later mark) and 12 (none). With 705
anchors the confirmed calls were 11/16 on November 4, 19/58 on
November 10 and 3/9 on November 12. These fractions give coverage.

Only the 705 hourly detector was positive on 24 pairs. Those supplied
both primary singleton windows and 17 of the 18 reverse windows.
The six 384-positive pairs supplied six reverse queries, two local
calls and zero confirmed. Flags cover whole hours. Disagreement
cannot establish that either recorder missed an actual whale.

The original 384 rule requires at least five same-track marks
between seconds two and seven. No filter on the other receiver
can restore competition at this stage. In contrast #1638 had
77 multi-seed windows in 46 different pairs with both flags.
Those dates and activity levels differ. This is a feasibility
comparison, not a causal effect of agreement between detectors.
No recalibration or change to the minimum count was attempted.

The reverse test (d7360739b) was specified after reading flag and
partial detection counts. The first reverse run stopped at the
earlier 181-second audio crop. Reading the full files preserved
the original forward output byte for byte. Minus dates in the
count files denote omissions. A zero denominator is unscorable.
