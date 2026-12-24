# T-566 · A break in detected clicks failed to predict turns both ways

@Oyshoboy with Codex · [#566](https://github.com/DenisSergeevitch/whales2human/pull/566)
· [plan](../../experiments/gap-sweep/plan.md) · [replay](../../experiments/README.md#gap-sweep)

B turned both ways on **125/778** gap forecasts and **1,609/10,168**
others. The tiny pooled excess gave no reliable reason to raise B's
probability by five points. Equal-date Brier rose from **0.132349 to
0.132521** and worsened on every date. Retire this adjustment.

Both directions must occur inside B's future window. That differs from
[matching A](https://github.com/DenisSergeevitch/whales2human/pull/529)
or [reversing B's prior turn](https://github.com/DenisSergeevitch/whales2human/pull/527).

## Which movements count?

Use the two assigned wearers in [S566C](../../SOURCES.md#s566c-regular-clicks)
and [S06](../../SOURCES.md#s06-depth-and-posture). At five-second grid
points A must have five consecutive intervals of 0.2–1.5 s ending less
than seven seconds ago. Flag ages ≥2 s. Require four B detections in
the past 20 s. Reject five-mark sequences completed in that history
with starts within 3 s and all four intervals matching within 3 ms.
Deduplicate exact tag times, round to ns for arithmetic only and floor
sensor cutoffs to 100 ms. A median pressure check tests local alignment,
not inter-tag drift. Sparse copies, competing sources, missed detections
and echoes can survive. Release buffers remove the last 30 s before
the listed detachments and everything later.

B must have one step ≥10° and one ≤−10° across four wrapped heading
changes. Take circular means of the seconds ending 6, 11, 16, 21 and
26 s after issue. The first second starts after the five-second lead.
Require finite posture and pressure, one-second resultants ≥.9 and
absolute pitch ≤60° throughout B's 21 s outcome and both 21 s histories.
This conditions scoring on later readability. Heading near steep pitch,
tag movement and offline sensor processing limit real-time interpretation.

Train a ridge logistic model on the other three dates with both directions
together. Use the same four steps through issue for each wearer, their
magnitudes and two-way indicator, last depth, depth change, mean and last
pitch, A's mark count 20–10 s ago and median run interval, B's two
ten-second counts and latest age. Shared foraging state may move both
tags and alter detection. Add five probability points only on gaps,
capped at one. Positive savings mean lower mean squared probability error.

## Four held-out pairs

Each row holds out both directions on one date. Exclusions apply left
to right. Inactive means insufficient B marks. History includes poor
quality or steep posture. Follow-up includes missing and unusable windows.

| Date | Directed grid | Shared | No qualifying run | Inactive | History | Follow-up | Positive/gaps | Positive/other | History Brier | Saving |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 |12618|314|6739|2621|794|161|24/138|305/1851|.136072|−.000003|
| 2015-03-02 |9178|262|4441|920|881|208|21/159|295/2307|.114433|−.000321|
| 2015-03-19 |13232|218|7097|1444|930|181|33/239|492/3123|.131543|−.000352|
| 2015-03-31 |12972|226|7420|705|1201|291|47/242|517/2887|.147346|−.000014|

Across eight files 221,688 distinct detections yielded 219,514 regular
intervals. Median absolute depth errors ranged from 0.045 to 0.827 m.
653 warnings lacked the predicted pattern. For example at first-tag
second 4940 with A=119a, .160 became .210 and B failed the threshold.
At 5075, .146 became .196 and B did turn both ways. Neither had a
two-way history. At a descriptive .5 cutoff the updated model missed
all 1,734 positives and made 12 false positives. The planned test scores
probabilities directly.

Savings ranged from −.000229 to −.000113 when dropping one date's
score, including −.000113 without the largest (March 19). Rotating
gap flags among eligible positions within sender and half-hour matched
or beat the gain 335/999 times. This preserves order cyclically but
changes elapsed spacing. Overlapping windows and only four dates make
these diagnostics descriptive. Refitting with a 15° endpoint gave
−.000275, a 45° pitch ceiling −.000220, removing prior two-way histories
−.000179 and shifting the second clock −1/+1 s −.000204/−.000297.

The frozen .0005 target failed without any rule changes. A clean clone
and environment reproduced the CSV and diagnostics byte for byte. A
separate decimal and trigonometric recount checked all retained flags,
outcomes and losses from saved baseline probabilities. It did not refit
the baseline independently. These reused encounters remain exploratory.
A gap in focal marks cannot establish silence, buzzing, hearing or cause.
New paired audio with verified reception and continuous detection coverage
could separate true pauses from changes in detectability.
