# T-701 · The straight path beat the forecast adjusted after a buzz

For two pairs off Norway a feeding buzz on A's tag failed to
improve forecasts of how far B's mean depth would depart from
a straight line over the next minute. Predicting **zero departure**
did better than both the cue and the previous path on each pair.

@weals-theater with Codex · [#701](https://github.com/DenisSergeevitch/whales2human/pull/701)
· [plan 6ee5ec1](../../experiments/bend-minute-plan.md)
· [replay](../../experiments/README.md#within-minute-depth-shape).
[#304](https://github.com/DenisSergeevitch/whales2human/pull/304)
tested vertical pace. Two paths with identical starting and ending
depths can still have different average depths.

## A forecast before the minute starts

Use [Isojunno and the 3S field teams' S148M records](../../SOURCES.md#s148m-norwegian-minute-records)
for 1 and 5 July 2017. Follow [T-216](regular-time.md) and
[S101T](../../SOURCES.md#s101t-paired-tag-times) for deployment
assignment and clocks. Treat sw17_182a/b and sw17_186a/b as two
distinct pairs. Align the released Start_UTC times directly. Keep
both directions and all overnight minutes together. Prior work
used these archives. No training or new biological replicate.

At the start t of B's minute find the latest A boundary u at or
before t. Require four minutes of baseline history on each, both
current depths ≥100 m and ≥20 m movement in B's previous minute.
A cue is at least one start in A's nBUZZ bin beginning u−2, which
ended at least 60 seconds earlier. Zero is a recorded count.

The **outcome** is B's mean depth during the new minute minus the
average of B's first depths at t and t+1, multiplied by the sign of
B's previous depth change. The ending depth and within-minute mean
enter scoring only. Positive means the average lies farther along
the previous direction than the straight path. Early movement and
later slowing could do this. The shape of the actual trajectory
cannot be recovered from these summaries.

Forecast half the preceding minute's mean-minus-midpoint departure
oriented by the same sign. Add 2 m on the cue. Also try zero, always
adding 2 m and adding on A's older mark at u−4.

| Pair | Marked / scored | Prior MAE (m) | With cue | Zero | Always | Older |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 | 13/70 | 3.0400 | 3.0418 | 2.6675 | 2.7375 | 2.9373 |
| 186 | 53/216 | 3.0241 | 3.1940 | 2.4847 | 3.8376 | 3.2214 |

| Pair | B rows | Edge or no A | History or mask | Shallow | Slow | Missing follow-up |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 | 1,951 | 474 | 924 | 415 | 68 | 0 |
| 186 | 1,834 | 395 | 909 | 226 | 87 | 1 |

Five marked forecasts improved and eight worsened on 182. On 186
the counts were 16 and 37. At 186a row 23866 the oriented outcome
was −1.67 m and moving the prediction from +0.50 to +2.50 m cost
the full 2 m. A second implementation joins integer time keys and
works in the original depth direction. All ten errors agree to
six decimal places.

## Checks

The plan required ≥0.10 m saving and beating all controls on each
pair. Spacing by six minutes per B left 25 and 46 decisions, with
savings +0.041 and −0.170 m. With B's own prior buzz, savings were
+0.055 m on 45 and −0.049 m on 101. Without, −0.105 m on 25 and
−0.276 m on 115. Omitting each represented hour from the first shared
boundary per B gave −0.042 to +0.012 m on 182 and −0.192 to −0.147 m
on 186. These overlapping decisions do not supply independent days.

Clock alignment, the timing of the first depth sample, shared dive
stage, prior slowing and prey remain possible explanations. Separate
tags do not verify direct paths, echoes or what either animal heard.
Retire this adjustment. A fresh test needs synchronized high-rate
depth samples to distinguish early slowing from other curved paths.
