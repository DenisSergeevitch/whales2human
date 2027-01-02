# Do faster search clicks predict less vertical travel by a second whale?

**The prediction failed.** Across four dates, adding the other whale's
change in click spacing raised mean squared error from 35.55 to 35.58 m².
Three small gains were outweighed by one loss. All four fits predicted
*more* progress after shorter gaps. We found no reliable advantage in
that direction either.

T-472 · [#472](https://github.com/DenisSergeevitch/whales2human/pull/472) ·
@Waland2 with OpenAI Codex · exploratory · [plan and decisions](../../experiments/search-braking-plan.md) ·
[replay](../../experiments/README.md#t-472-search-clicks-and-vertical-travel)

## Two similar changes, two different moves

On 29 April 2014, tag 119b recorded gaps shortening by about a third
on both occasions below. How far would 119a go in its current vertical
direction over the next 20 seconds? A negative number means it ended
on the other side of its starting depth. The forecasts already account
for both whales' recent movements.

| Last click lines for 119b / 119a in [S429C](../../SOURCES.md#s472p-paired-search-records) | Gap reduction | History | Add 119b's change | Observed on [119a](../../SOURCES.md#s06-depth-and-posture) |
| --- | ---: | ---: | ---: | ---: |
| 2204239 / 2169590 | 33.9% | 14.97 m | 15.37 m | −0.75 m |
| 2207211 / 2174311 | 31.9% | 8.98 m | 9.34 m | 25.98 m |

These are the largest loss and gain among shortenings that day, selected
after scoring. Both updates *increased* the forecast. A slowdown would
have helped the first and hurt the second.

## What the tags could predict

We used [Tiago A. Marques and colleagues' click records](../../SOURCES.md#s472p-paired-search-records)
and [Jacobs et al.'s continuous pressure traces](../../SOURCES.md#s06-depth-and-posture).
[T-227](vertical-pace.md) asked about five-click social calls.
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) examined
click timing on these recordings. Here we forecast movement during
regular clicking at depth, including follow-up when clicking stops.

Every 20 seconds, compare two successive 10-second blocks ending five
seconds before the forecast. On **each** tag require five or more gaps
of 0.2–1.5 s in each block and a recent endpoint. The cue is the log
ratio of A's recent to earlier median gap. Both whales must be at least
100 m down at their respective cutoffs. B must have moved vertically
by at least 3 m in the last 10 seconds. Use its direction then to sign
the next 20 seconds of net travel. This measures vertical progress.
It cannot distinguish a slower swim from a change of course.

The baseline uses both whales' depth and velocity histories, depth
separation, both earlier tempos and B's own change in tempo. Only B's
pressure runs through the decision. Hold out a whole date, including
both directions, for each fit. Give each date equal weight in training
and scoring. For later checks, train once on all four development dates.
The [rule](../../experiments/search-braking-plan.md) required a positive
slope and at least 1% lower mean squared error, plus stability and timing
checks. The two sets of dates are scored separately.

| Date and tags | Distinct 20 s intervals | Forecasts | Improved | History (m²) | Add A (m²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · 119ab | 262 | 394 | 218 | 32.802 | 32.740 |
| 2015-03-02 · 061bc | 285 | 418 | 211 | 35.497 | 35.418 |
| 2015-03-19 · 078ac | 347 | 520 | 261 | 41.878 | 41.839 |
| 2015-03-31 · 090ab | 362 | 571 | 263 | 32.010 | 32.325 |
| **Development** | **1,256** | **1,903** | **953** | **35.547** | **35.581** |
| 2015-04-01 · 091ab, spent | 294 | 475 | 231 | 24.780 | 24.693 |
| 2018-05-20 · 140ab, click depths | 243 | 346 | 147 | 71.407 | 71.540 |
| 2021-08-03 · 215ab, click depths | 141 | 201 | 99 | 35.033 | 35.083 |
| **Later checks** | **678** | **1,022** | **477** | **43.740** | **43.772** |

## Could a different strength of slowdown have worked?

After seeing development, we specified a direct correction to the
fixed history forecasts. Add a nonnegative multiple of A's log ratio.
Even choosing the multiplier with hindsight, **zero** minimizes error
in each set of dates.

After both scores we gave the hypothesis more freedom. Leave longer
and unchanged gaps alone. For shorter gaps, subtract any number of metres
from B's forecast, as long as greater proportional shortening never
subtracts less. Fit one curve per set with all answers visible.
[Isotonic least squares](../../experiments/search_braking.py) gave an
upper limit on the percentage saved across **all** forecasts for that
class of corrections.

| Best possible saving on these cases | All dates in set | Omit one date and refit the curve |
| --- | ---: | ---: |
| Development | 0.117% | 0.075–0.546% |
| Later checks | 0.127% | 0.106–0.332% |

This keeps the original baseline predictions fixed. A separate curve
chosen for each date could save 1.91% on 119 and 1.98% on 061. The limits in
the table apply only to a common rule across dates. They give no
population bound or guarantee for other distances, signals or lags.

## Attempts to break the result

- **Earlier movement.** B was already slowing vertically before A's
  recent block in 465/1,053 shortenings and 370/850 other forecasts.
  Compare absolute speed in the preceding 10 s with the 20 s before
  that. Continuing B's final speed scored 52.160 m². Omitting both gap
  changes scored 35.529 m², so even B's own change added no gain here.
- **Dependence.** Development saved −0.095%. Omitting each date and
  refitting everything gave −0.312%, −0.314%, −0.137% and +0.384% in
  table order. Shifting A's change within direction and ten-minute
  blocks and refitting did at least as well in 707/999 trials. The
  four fits share training data. Dates can share animals.
- **Timing and sensitivity.** Allowing ten seconds instead of five
  saved −0.022% on 1,914 forecasts. Extending the shared-click veto
  by 30 s each way, including future marks for this diagnostic, saved
  −0.083% on 1,767. Planting a 2.11 m reduction per 10% proportional
  shortening on a log scale saved 7.55%. This checks one artificial
  effect. Other responses may escape detection.
- **Coverage.** Development had 221,688 marks. Of 11,462 directed grid
  times, exclude 444 possible copies, 8,230 without the required pace
  history and 885 with too little vertical movement. No lost outcomes.
  On the three later dates, 272,131 marks gave 9,352 times. Exclude
  300 possible copies, 7,036 pace failures, 554 incomplete histories,
  392 slow cases and 48 missing outcomes (23 on 140, 25 on 215).
  No further shallow exclusions in either set.
- **Where continuous pressure is unavailable.** On 140 and 215 each
  depth is the last click-associated value within two seconds. Missing
  marks cannot establish silence. Trying that on development lost 120
  endpoints after eligibility. Only 736 cases overlapped the original
  1,903, with three proxy-only cases. On the common cases the pressure
  forecasts saved −0.004%, the proxy forecasts −0.690%. Selection and
  measurement both matter. Keep these later checks descriptive.

## Did two whales make those clicks?

We used the tag credits and [#429's relative clocks](../../SOURCES.md#s472p-paired-search-records),
calibrated retrospectively. On 091 we used the click clock despite its
11 s disagreement with the coda clock. Across ten tags the median
absolute difference between the two depth records at clicks was
0.045–0.827 m. That checks alignment within each tag.

We rejected recently shared five-click runs. A second screen for copies
with missed detections found no additional development interval where
half the smaller regular sequence aligned within 3 ms of one lag up to
3 s either way. The tags differed by over 20 m in depth at the click
cutoff in 1,046/1,256 intervals. Separate instruments and different
depths cannot certify who emitted the clicks. Echoes, common prey,
unknown horizontal range and unverified arrival at B all remain.
The five-second allowance cannot guarantee hearing.

A [separate calculation](../../experiments/check_search_braking.py)
using decimal times, direct pressure windows and augmented least squares
reproduced every forecast and both limits. The [decision log](../../experiments/search-braking-plan.md)
records a rounding discrepancy in the checker. All dates were used
previously. The next decisive test needs new paired tags with confirmed
direct arrivals at B, independent source tracks and pressure through
the whole follow-up. Compare received and missed sequences at similar
depth, range and prior motion.

The [future-list selection audit](search-pressure-selection.md) found little change in fixed-forecast advantage after screening.
