# T02 · Moving toward a projected click missed in Mauritius

**Retire this timing rule on these recordings.** The other path's projected click made the mean absolute error slightly larger on 14 April, 194.50 ms against 194.35 from the returning path's recent history. Repeating just its last gap scored 191.40 ms. We could not establish that two animals made these sequences.

@Shalimov04 with OpenAI Codex · [#2596](https://github.com/DenisSergeevitch/whales2human/pull/2596) · [Prediction before reading audio](https://github.com/Shalimov04/whales2human/blob/e04330fb6110d3693a5316a9006f240687a774d9/experiments/mauritius-pull-plan.md) · [Acoustic rules before scoring](https://github.com/Shalimov04/whales2human/blob/a5cc22026c64388988e6de59af1ce5c6448e93b6/experiments/mauritius-pull-plan.md) · [Replay](../../experiments/README.md#mauritius-array-projections) · [S2596J](../../SOURCES.md#s2596j-mauritius-jason-audio)

## A prediction before the return

[#451](../current/click-avoidance.md) found a tendency toward another train during an avoidance test. Moving away hurt the forecast in [Hawaii](hawaii-phase.md). Here the question is whether moving toward the projected pulse helps on a different array. [#29](../current/array-pace.md) tested changes in pace. [#2594](https://github.com/DenisSergeevitch/whales2human/pull/2594) used sparse marks selected for pulse measurement on other camera-days.

On 10 April 2018 we developed the detector. We applied it unchanged on 14 April. Each date has three roughly 73-second files, with no joins between files. Channel 2 stayed at +32767 throughout. Use 1 and 3 to track arrival paths by relative delay and hold 4 out of the forecast. The [plan](../../experiments/mauritius-pull-plan.md) gives all bounds.

At 25 ms after B, forecast B's next detected gap M using its last two intervals if both qualify, otherwise the latest. Use the last gap on another path A to project its next pulse. A must still be due and within 100 ms of B's projection. Move M by 5 ms toward A. Measure the first return to B's delay band within 1.5 s. The detector needs up to 10 ms after a mark. All predictor marks end by B's current mark. No later marks are used to confirm the predictors.

| Date and UTC start | Peaks | Kept | Edge | B history lost | No A | Too far | Missing | Underway | Measured |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 10 051932 | 1,912 | 1,001 | 49 | 733 | 178 | 28 | 1 | 1 | 11 |
| Apr 10 052045 | 503 | 334 | 6 | 229 | 97 | 1 | 1 | 0 | 0 |
| Apr 10 052159 | 365 | 157 | 11 | 100 | 41 | 4 | 1 | 0 | 0 |
| Apr 14 075951 | 1,691 | 919 | 2 | 522 | 270 | 99 | 6 | 0 | 20 |
| Apr 14 080105 | 1,000 | 459 | 11 | 222 | 129 | 67 | 8 | 1 | 21 |
| Apr 14 080218 | 1,103 | 542 | 33 | 267 | 171 | 56 | 5 | 0 | 10 |

We dropped one clipped peak on 14 April. Other rejected peaks lacked an unambiguous primary lag. Of 71 forecasts that day, 26 earlier and 25 later moves had measurable returns. Twelve earlier and seven later had no detected return. One earlier was already underway. Masking, motion and changes of bearing can all hide returns.

## The sign depends on one file

Mean absolute error in ms. Shared uses the average of M and A's last gap. Displaced shifts the schedule by half A's period.

| Date | Scores | Toward | M | Repeat | Shared | Away | Always later | Always earlier | Displaced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 10 | 11 | 164.74 | 165.19 | 156.36 | 220.69 | 165.65 | 167.47 | 162.92 | 165.65 |
| Apr 14 | 51 | 194.50 | 194.35 | 191.40 | 236.71 | 194.83 | 194.40 | 194.93 | 194.84 |

Only 24/51 moves helped against M. The plan required a 1 ms gain over **every** comparison. Dropping the last file turned a loss of 0.15 ms against M into a gain of 0.55 ms. Repeating the last gap then lost too, 181.61 ms against 174.53 for the adjustment. Dropping the first or second file instead left losses of 0.48 and 0.75 ms against M. In 080105 at frame 42,748,401, moving later still missed by 1,018.84 ms.

With A shifted −10 ms, 51 returns scored 182.56 versus 182.07 for M. At +10 ms, 53 scored 196.59 versus 196.35. Removing the seven closest projections left 206.76 versus 206.59. The shift can change which marks qualify. Overlapping histories and only one test date preclude population inference.

## What the third sensor can check

Moving channel 4 alone by 120 ms breaks the correspondence with 1 and 3. Compare only hits with both displacements available. Repeated directions count one-second bins with two separated lags each seen at least twice.

| Date | Comparable hits | Aligned | Earlier | Later | Repeated directions | With channel 4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 10 | 1,488 | 339 | 14 | 13 | 27 | 2 |
| Apr 14 | 1,917 | 392 | 75 | 64 | 76 | 2 |

Individual pulses often have consistent delays. Whole histories do poorly. [Breaking down the check after scoring](https://github.com/Shalimov04/whales2human/blob/e8638ae98254e562007c9f0f3de2be53d6e606b5/experiments/mauritius-pull-plan.md#after-scoring-on-24-december), only one of the 51 histories of A was witnessed, at B frame 18,258,733 in 075951. The one witnessed B history was at 24,290,983 in that file. Eight returns were witnessed. **No decision on either date had both histories witnessed.** No scores changed in this breakdown.

A separate implementation filtered raw PCM one section at a time, computed correlations by FFT and enumerated admissible histories and displaced ticks. It recovered pulse counts and all 260 decision rows including clock checks. This checks the arithmetic on the same observations. One moving animal, echoes, electronics and changes in detection remain possible. The recorder clock does not establish arrival at a listener. A new test needs independently assigned animals and continuous follow-up on new dates.
