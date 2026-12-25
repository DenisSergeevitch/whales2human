# T-1153 · Do uneven search clicks warn of a bend in another whale's depth trace?

**Retire this prediction.** Adding the unevenness of one tag's clicks
increased error by 0.14% on the 2018 recording and reduced it by 0.61%
in 2021. We required a 1% reduction on each. Moving the cue to the
next eligible block did better on both dates. The timing of the cue
therefore adds little support for the proposed warning.

@SergeyRolich with Codex · [#1153](https://github.com/DenisSergeevitch/whales2human/pull/1153)
· [T01](../current/dive-intention.md) · [plan 0e3d1c7](../../experiments/click-brake-plan.md)
· [replay](../../experiments/README.md#t-1153-depth-bends)

## What counts as a move?

During a pursuit, changes in prey movement might lead A to vary the
time between search clicks and B to change vertical speed. A steady
climb or descent draws a straight line on a depth plot. Measure how
far B's middle depth falls from the line between its first and last
depths over the next ten seconds. Choose the click closest to halfway
in time, earlier on ties. The outcome is log(1 + absolute difference
in metres). This can detect a change of vertical speed without a
reversal. It cannot identify a horizontal turn.

In each 40 s block on the first tag clock, measure the population
standard deviation of log intervals on A at 10–20 s. Predict at 30 s
for 30–40 s, leaving a full ten seconds to observe ongoing movement.
Use both tags' three earlier ten-second bins of depth, vertical speed,
bend, click count, span and pace, plus B's three earlier dispersions
and A's first. Compare ridge forecasts with and without the cue,
standardizing only on training rows and penalizing squared slopes
by 10. A negative added coefficient means fall back to history.
The fitted coefficient was +.012858 per training SD. Shift only
the cue one eligible block forward within direction, wrapping at
the end. This retrospective control can cross dives.

## Separate dates and the limits of the clocks

Use [Marques and the field and annotation teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [#775](pace-transfer.md)'s implementation of
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)'s
second clock estimates. These recordings are separate from the
Norwegian stroke study [#1144](https://github.com/DenisSergeevitch/whales2human/pull/1144).
All dates have prior uses. This is exploratory. The [plan](../../experiments/click-brake-plan.md)
groups related views and names every tag. No fitting on the later
dates. Repeated animals or social groups across dates remain possible.

A and B denote putative sources on separate tags. The offsets add
2,093.46 and 13,570.05 s to tag b on the two test dates. They rely on
retrospective alignments. Reject histories where ≥4 delays in a 4 ms
window within ±3 s cover ≥20% of the smaller click count. Truncating
both streams at decision time changed zero retained histories.
Neither this screen nor distinct tags establish separate emitters.
No audio, sample rate, filter delay, attachment audit or bounds on
drift and direct travel are available in these rows. Echoes, clipping,
masking and missed peaks remain possible. Even the ten-second buffer
cannot certify arrival before motion. Abstain on reception in all cases.

## What survived the screens

Count directions separately. Require ≥6 marks per bin spanning ≥6 s,
internal gaps .25–1.5 s and finite depths. Apply the shared-delay
screen to history alone. B follow-up must meet the same bin rules.
Missing or irregular follow-up is an abstention. The forecast is
conditional on continued detection, which can itself depend on movement.

| Date | Invalid history | Possible copies | Lost follow-up | Scored |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 fit | 1136 | 14 | 27 | 113 |
| 2015-03-02 fit | 826 | 8 | 41 | 133 |
| 2015-03-19 fit | 4550 | 4 | 192 | 590 |
| 2015-03-31 fit | 1354 | 14 | 58 | 148 |
| 2018-05-20 Dominica | 1180 | 6 | 29 | 117 |
| 2021-08-03 Azores | 1386 | 0 | 24 | 102 |

The test tags supplied 137,890 and 84,000 click rows respectively.
Opposite directions share blocks. Mean squared errors weight the two
directions equally within date. Only two test encounters support
the range of changes above. Dropping either leaves the other alone.

| Test | Blocks | a→b / b→a | History | Added | Shifted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica | 70 | 58 / 59 | .027060 | .027098 | .026962 |
| Azores | 61 | 55 / 47 | .025248 | .025093 | .024375 |

For example, at block start 28280 s in Dominica (last history rows
4671062 and 4733872), the addition raised .222 to .245 against .019.
At 23040 s in the Azores (7461454 and 7432542), it raised .321 to
.333 against .090. A second implementation regrouped the source by
ten-second bin and reproduced every test locator, cue and outcome
and all errors from the saved predictions. No thresholds changed.

## Could movement or selection already explain the difference?

Below vs at least the training median dispersion, follow-up was lost
in 15/57 vs 14/89 cases in Dominica and 1/16 vs 23/110 in the Azores.
Mean log bends before the cue, in the buffer and in the target bin
were as follows. Earlier means include all eligible histories.

| Date | Lower dispersion | Higher dispersion |
| --- | --- | --- |
| Dominica | .187 → .249 → .255 | .203 → .195 → .200 |
| Azores | .202 → .195 → .246 | .184 → .188 → .176 |

The ordering in the target was already present in the buffer.
Shared prey and dive phase remain plausible. Depth is sampled at
click times, so a different sampling pattern can also change a bend.

- Excluding the four-tag training date left 394 training cases and
  changes of −0.09% and +0.32% in error saved. Requiring only three
  delays and 10% to reject possible copies left 98 and 90 test cases
  with savings of −0.66% and +0.65%.
- Shifting the second tag −2 s before refitting made the coefficient
  negative and both updates zero (117 and 102 cases, 110 and 93
  shared with nominal). At +2 s, savings were +0.18% and +1.05%
  (116 and 96 cases). Among 110 and 87 common decisions, the update
  reversed sign 15 and 5 times. These shifts illustrate sensitivity
  without measuring clock error.

Next use new paired recordings with independent continuous pressure,
verified attachment, localized clicks and measured direct arrivals.
Sampling pressure on a fixed grid would decouple the endpoint from
B's next clicks and allow scoring even if those clicks stop.
