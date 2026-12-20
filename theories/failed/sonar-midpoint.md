# T02 · Does a second click train split the beat?

**Repeating the last gap beat our forecast in every test set
with scoreable underwater sound recordings.** One apparent response looked
especially convincing on a single recorder. Other views put the two
sounds in the opposite order.

## What we tried to predict

Suppose a steady train B usually clicks every 600 milliseconds. Another
train A clicks 400 ms into that interval. If B tends to make room for A,
could we predict a slightly later return? We moved the forecast by a
tenth of A's displacement from the middle. In this example we predicted
610 ms. An arrival at 200 ms would move it to 590 ms. Equal gaps
on both sides of A would put the return at twice A's time. The rule
moves 5% of the way from the old forecast to that point. We fixed
that fraction before scoring.

We required four earlier pulses in each train, separated their apparent
directions, screened possible echoes and allowed 50 ms to take the
measurements. We predicted once, three quarters of the way through
the expected interval plus those 50 ms. We took the first compatible
return, including a weak or disputed one as a reason to stop looking.
The [plan](../../experiments/sonar-midpoint-plan.md) predates the scores.

This is about the time a recorder picks up a pulse. The tracks could
belong to different animals, to different species, or include echoes.
Only the recordings have names. We did not observe two identified
whales or measure either animal's hearing.

## A cheaper prediction kept winning

Mean absolute error in milliseconds, with equal weight per recording
day group. Smaller is better. The first forecast repeats the median
of B's last three gaps. The adjusted one adds the cue.

| Test observations | Scored returns | Days with ≥10 | Median | Adjusted | Last gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| H · [Hawaii](../../SOURCES.md#s08-hawaiian-array) | 17 | 1 | 23.03 | 24.77 | **11.17** |
| B · [Norway](../../SOURCES.md#s09-whalesonic), buoy B | 424 | 3 | 31.71 | 34.18 | **27.01** |
| C · Norway, other buoy in the same deployments | 563 | 3 | 48.80 | 48.43 | **30.03** |
| X · Norway, additional time on B | 445 | 4 | 44.24 | 44.54 | **33.39** |

**All three Norwegian rows are exploratory.** The nominal half-metre
array model produced zero pairs. A separate check on recorded speaker
signals suggested an effective scale near 0.40 m but missed the required
coverage. We show the rescaled results and preserve the failed primary
measurement. [Calibration and species checks](../../experiments/midpoint/audits.md)
include other species among the detector's hits.

The only improvement over the median, 0.37 ms, fell short of our
0.5 ms target. Remove the December 18–19 group with one return and
it becomes a 0.70 ms loss. The 17 Hawaiian returns all came from one
encounter already used in [F01](rapid-invitation.md). January 11
supplied 327 of 424 returns on buoy B. Treat the complementary views
and extra windows separately. They share days and can share the same
animals. No comparison reached the planned five well-populated days.

Could random draws in the control have decided the result?
We [counted all possible shifts](../../experiments/midpoint/README.md#verify-the-uncertainty-without-a-random-seed)
of the cue phases within recordings, bounding the effect of
rounding. Even the most favorable comparison has more than 35%
of shifts matching or beating the actual pairing. We required
at most 5%. The control tests these assigned tracks only.

A different approach in [Dominica](../../SOURCES.md#s120-dominica-pulse-intervals)
used pulse spacing *inside* each click as a possible source marker.
Among 52,822 systematically collected rows we found two qualifying
pairs and **zero** scoreable returns. Two apparent successes in the
separate first-click records reused pulses in opposite roles. The
same correction also helped predict a gap that had already happened.

## Could a different correction size save it?

On the scored returns, even changing the size of the shift cannot
produce the planned 0.5 ms improvement over the median in the proposed
direction. This follows from the [shape of the absolute-error score](../../experiments/midpoint/limits.md).
It applies to one common multiplier on these fixed measurements.

We also let every unresolved return land wherever it would help the
adjusted forecast most. At the planned adjustment the last gap still
wins by at least **1.25, 6.70 and 3.93 ms** in the three Norwegian
sets. It wins after dropping any one day in each. Hawaii has too
many unknowns to say this. A missing target and a *wrong* target
are different risks. With the other unknowns already this favorable,
a single wrong target could reverse the first Norwegian comparison.

A smaller [timing error](../../experiments/midpoint/limits.md#what-if-a-recorded-return-time-is-off-by-3-ms)
can also matter. Keep the forecasts fixed and allow each scored
return to move by up to 3 ms either way. The apparent 0.37 ms
improvement over the median could range from a 0.08 ms loss to
a 0.55 ms gain. The last gap still wins on all four scored sets.

What if the same peak also helps predict a later gap? Allow
[all prior marks to move too](../../experiments/midpoint/limits.md#what-if-the-same-peak-also-supplies-a-previous-gap).
With the same scored rows, the last gap still wins on H, C and X.
On B we could manufacture a win over **both** clocks by moving
1,050 of 1,765 marks by up to 3 ms using the answers. Checking
all competing marks preserved all 544 assignments and statuses.
The resulting 0.40 ms gain over the median becomes a 0.52 ms loss
without the sole December 1 score. Even the most favorable shifts
cannot beat the last gap on any of B's three days with ten or more
scores. These shifts are hypothetical.

Perhaps we picked a poor starting forecast. **Adding the same
correction to the last gap itself** also increased error in all
four tests, by 4.90, 2.84, 0.55 and 0.42 ms. We also checked
how far A fell from the [time predicted by its own pace](../../experiments/midpoint/audits.md#was-the-cue-surprising).
Adding a tenth of this difference to a forecast based on prior
activity saved 0.68 ms on B.
Removing a single November 30 return erased that gain. On the
additional windows the same feature cost 1.27 ms.

## The pulse that came too soon

On January 11, B's three gaps were 653.98, 621.23 and 591.13 ms.
A arrived 443.32 ms into the next interval. We predicted 634.50 ms.
B returned at 548.75 ms. Here is the delay from that A pulse to that
B return on each local clock under the original assignments.

| [WhaleSonic](../../SOURCES.md#s09-whalesonic) station | Arrival of the proposed reply |
| --- | ---: |
| Rec-B | 105.43 ms **after** the cue |
| Rec-A | 71.14 ms **before** it |
| Rec-C | 584.86 ms **before** it |
| Rec-D | No accepted full match |

With uniform sound speed and direct paths, a response to a pulse
cannot precede that pulse at another receiver. Could we have picked the wrong clicks?
**Yes.** The three waveform checks failed here. A separate blinded
analysis found multiple routes. At Rec-C all its plausible complete
pairings still gave reversed order. At Rec-A both orders remained
possible. Even a long timing match can admit another explanation
after two surrounding pulses are removed. See the [arrival audit](../../experiments/midpoint/opposite-order.md).

We also cut both Rec-B and Rec-A recordings off at forecast time.
Given the earlier four-pulse matches, the estimated 111° separation
of the sources at Rec-B and the stated error and motion allowances,
a reply could first register **at least 127.95 ms** after the cue,
even allowing up to 50 m of extra sound path. A 105.43 ms return
would be too early. If the real angle were 90°, a counterexample
would fit the earlier timing constraints. This [two-station check](../../experiments/midpoint/angular-limit.md)
uses neither Rec-C nor Rec-D. It remains conditional on the bearings
and assignments. We selected this case after seeing the results.

A [wider travel check](../../experiments/midpoint/prior.md#packet-78-at-two-deadlines)
kept all 25 alternatives. Using only the earlier whole-second
spacing and the smaller bearing angle reduced the bound to 122.915 ms.
There is a deadline caveat. The final half-second block was available
at issue but ended 3.93 ms into the 50 ms processing interval.
If that whole interval must be reserved, the shorter history gives
14 weak alternatives and no strong one. We then have to abstain.

## Even the sign of the correction can change

In a separate search across all 424 returns, 308 had enough information
for at least one angular check. Even after subtracting 30° from each
estimated angle and allowing 50 m of extra path, 25 would be too early
for a response **if** the acoustic assignments and error limits held.
January 11 supplies 24 of those 25. None of the 424 had a unique
joint assignment in the blinded reconstruction.

There is a problem even before the return. In 73 cases we could rerun
the full search for B's four prior pulses by forecast time. The cue
fell in the first half of the beat at Rec-B in 36 of them. In **four
cases on three days**, the earliest possible arrival at the moving
source was already in the second half under the same assumptions.
The correction would point the wrong way if it was meant to track
the midpoint there. This result needs no match to the cue on the
other buoy. Selection of those 73 still depended on a scored return.
[See the four examples and the assumptions](../../experiments/midpoint/angular-limit.md#which-half-of-the-beat).

We then [hid the return labels](../../experiments/midpoint/prior.md)
and went back to all 527 and 693 live opportunities. We widened
the search and reserved the full processing interval. Only two of
the four original examples still had coverage. Both kept the sign.
A third B example came from a case with no detected target.
Across the two views that gave 3/30 and 3/31 early cues forced
past half. Requiring full margins for both detectors left 3/26 and
2/29. These are selected timing checks on the same deployments.

## Which event were we forecasting?

The largest timing contradiction also has an alternative explanation.
In [case C1](../../experiments/midpoint/slip.md) the proposed reply
reached a buoy **185.94 ms after** the cue. Matching just the
previous three pulses of both trains on the second buoy gave
96 combinations. In every one, under the stated error and motion
assumptions, the cue could reach the candidate recipient only
**after** it had clicked, by at least 431.69 ms.

Change the second buoy's assignment of three pulses. A different
chronology fits the primary arrivals and all 19 angle comparisons
within 30°. The animal could have received the cue **25.85 ms
before** clicking. This alternative requires different extra path
lengths on successive sounds and fails the original delay filter.
Neither reconstruction tells us what actually happened.

In that construction we issued the prediction **60.34 ms before**
the buoy registered the return, but **33.41 ms after** the source
emitted it. In a separate [clock audit](../../experiments/midpoint/deadline.md)
the earlier matches would put emission before the forecast in
72/314 and 101/418 checked returns. Deliberately misaligned
recordings readily raised the same warning. These counts cannot
estimate the rate of past emissions. They explain why the intended
test of an animal needs its own clock.

## What survives

Retire this timing adjustment. The [shared-rhythm question](../current/shared-rhythm.md)
remains open. The independent-clock explanation is sufficient to
produce apparent gains even on constructed data. An animal might
also change its pace while searching for prey, as documented by
[Fais and colleagues](../../SOURCES.md#s-fais15-foraging).
A study of [dwarf sperm whales](../../SOURCES.md#s-austin26-dwarf-sperm-whales)
examines exchanges of bursts in a different species.

A decisive next test needs new encounters with two independently
assigned animals. Record the incoming pulse **on the recipient's
tag**, verify its own emitted clicks and prior motion, register the
forecast before its next emission and compare it with its own last
gap and changing pace. Keep the geometry and matched control calls.
No conclusion about a word, intention or a general lack of coordination
follows from this failure.

[Reproduce the analysis](../../experiments/midpoint/) · [Experiment log](../../LOG.md#contributions)
