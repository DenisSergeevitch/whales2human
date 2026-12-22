# Does one voice miss its expected pace in the same direction as another?

[T02](../current/shared-rhythm.md) · @vezmenov · [#460](https://github.com/DenisSergeevitch/whales2human/pull/460)
· [Plan and corrections](../../experiments/shared-error-plan.md)
· [Replay](../../experiments/README.md#shared-continuation-errors)

**Retire the quarter adjustment.** After three clicks, the wearer's
opening and own recent timing predicted the next two gaps better than
adding another voice's timing error on the seven development dates
and both May dates. On the other six scored dates, adding the voice
appeared to save **3.21 ms**. All of that saving came from five calls
on one date. The model badly underestimated a slow five-click type
there. Adding A let the forecast rise by another 20 ms, the same
amount every time. This does not identify a shared timing change.

## What was predictable at click three?

Use the outcome of [@ilyakaznacheev's #44](https://github.com/DenisSergeevitch/whales2human/pull/44).
For a call with at least five marked clicks, forecast the average
of gaps three and four at click three. The first two intervals can
be much longer. Repeating gap two can therefore be a poor comparison.
A [post hoc check on #44](https://github.com/DenisSergeevitch/whales2human/pull/44#issuecomment-7901825188)
suggested capping gap two at a training median. We include that
comparator. No historical archive calls enter this fit.

1. From Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
   take the densest tag each development date, breaking ties by name.
   The 2,199 eligible openings give a date-balanced outcome median
   of 171.9625 ms. Remove the entire scoring date before computing
   either the median or the 25 nearest openings. Rank by summed
   absolute differences of gaps one and two, tie by CSV line.
   Predict the median outcome of those 25. This adapts the method
   in [@TeaOwl's #384](third-gap.md) and
   [#387](https://github.com/DenisSergeevitch/whales2human/pull/387)
   to a two-interval target.
2. Error means observed minus this nearest-opening prediction.
   Add a quarter of the most recent usable earlier wearer error,
   clipped to ±20 ms. Look back 30 s from B1 on the same record.
   Require that earlier fifth click before B1. If unavailable
   use zero. Floor the resulting **own** forecast at 20 ms.
3. Choose A by latest nonwearer onset strictly before B1 and
   within 5 s. Require A5 at least 100 ms before B3. No fallback.
   Add a quarter of A's error clipped to ±20 ms to the own forecast.
   Thus an unexpectedly slow A predicts a slower B. All times are
   arrivals on B's tag. A role can pool animals. No proof of hearing.
4. Use absolute errors in ms averaged within date and then across
   dates. Require a 1 ms saving in each panel, superiority to all
   three simpler forecasts, positive after each date omission and
   superiority to at least 95% of circular shifts. Minimum 20 updates
   across at least two dates. All recordings had been studied before.
   The rule was fixed before these scores. The transfer panels were
   kept apart until after the development check.

## Results and challenge

| Panel | Wins / scored | Gap two | Capped | Nearest | Own | Own + A | Saving | Best possible¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 133/297 | 170.087 | 28.011 | 15.580 | 14.136 | 15.907 | −1.771 | .098 |
| Later | 24/48 | 69.826 | 39.113 | 28.489 | 24.722 | 21.514 | +3.208 | 3.720 |
| Later without 12 Apr 2016 | 19/43 | 80.188 | 21.048 | 5.123 | 4.602 | 4.753 | −.151 | .464 |
| May | 24/56 | 125.555 | 27.817 | 17.160 | 15.964 | 17.275 | −1.311 | 1.395 |

¹ Maximum saving on these exact scored cases with one sign-preserving,
nondecreasing correction to the fixed own forecast, bounded by 20 ms.
Zero error must give zero correction. Give this rule all answers in
advance. For each sign separately, sort by absolute A error. To add
a further amount of correction, the rule can affect only some suffix
of this order, keeping equal inputs together. Each case saves one
unit of absolute loss per unit added up to its desired correction,
then costs one. Integrate the largest weighted suffix saving between
successive breakpoints, allowing an empty suffix. As every rate
only decreases, the best suffix can only shrink, taking the shorter
suffix in ties. The optimum is feasible. A second calculation uses
integer dynamic programming over all correction breakpoints. Absolute
loss is piecewise linear, so a minimizing ordered fit can take its
values at those breakpoints or the bounds. Both calculations agree.
This ceiling applies to this baseline, information and weighting only.

| B date or tag | n | Saving, ms | B date or tag | n | Saving, ms |
| --- | ---: | ---: | --- | ---: | ---: |
| 2014 106a | 8 | −.907 | 2015 091a | 18 | +.044 |
| 2014 114b | 12 | −1.953 | 2015 097a | 7 | −.369 |
| 2014 119b | 2 | −7.248 | 2015 100a | 7 | −.770 |
| 2015 061b | 131 | −.192 | 2016 103a | 5 | +20.000 |
| 2015 078a | 22 | +.392 | 2016 115b | 0 | — |
| 2015 085a | 83 | −1.649 | 2016 133a | 4 | −.464 |
| 2015 090a | 39 | −.836 | 2016 134a | 7 | +.804 |
| 20 May 2018 | 43 | −1.521 | 23 May 2018 | 13 | −1.101 |

On **12 April 2016**, S19A B lines 3123, 3128, 3208, 3212 and
3216 contributed +100.000 ms of the later panel's +96.601 ms
summed saving. The other 43 together lost 3.399 ms. As
[@siriusfreak pointed out in review](https://github.com/DenisSergeevitch/whales2human/pull/460#pullrequestreview-6435166594),
all five B calls, their five A cues and five previous B calls
are the same slow type. Checking `guy_coda_type` gives 5R3 for
all 15, with gaps of 244.68–336.88 ms. This label is for diagnosis
only. The 25-neighbor model predicted just 151.16–160.75 ms for
the five B openings. Both previous B and A errors were large enough
to add the maximum 20 ms every time. Rotating A errors inside these
records cannot break that offset. At 3216 the prediction moved from
175.663 to 195.663 ms, still well below 282.479. Simply repeating
B's second interval gave 18.015 ms mean error on that date against
105.323 with A.

The following **post hoc** checks use only the previous B error
for the correction, with the same nearest estimate and 20 ms floor.
They show how the choice of baseline changes the comparison. They
are not predictions tested on fresh examples.

| Own error weight | Clip, ms | Development MAE | Later MAE | May MAE |
| ---: | ---: | ---: | ---: | ---: |
| 1/4 (original) | 20 | 14.136 | 24.722 | 15.964 |
| 1/4 | 40 | 14.250 | 22.541 | 15.964 |
| 1/2 | 40 | 13.141 | 21.243 | 14.883 |
| 3/4 | 20 | 12.013 | 24.669 | 14.715 |
| 1 | 20 | 11.876 | 24.934 | 14.967 |

Doubling both weight and clip matches applying the own correction
twice on these cases. It beats the update with A in all three panels.
A larger weight at the original clip helped on development, but even
full weight could not remove the large later bias.

In May, sw140b sheet 11 line 13, A raised the forecast from
207.99 to 225.10 ms when the outcome was 173.98. On the same
sheet line 18 it helped, moving 130.64 to 145.33 toward 194.89.
Giving each case equal weight yields −.779, +2.013 and −1.423 ms.
Dropping any date from scoring with predictions fixed gives savings
of −2.131 to −.858, −.151 to +4.003 and −1.521 to −1.101 ms.
Whole-date sign-flip upper tails are 126/128, 22/64 and 4/4.
Dates can share animals. Overlapping training folds also limit
interpretation of these tails.

Rotate the A errors independently within each REC or sheet, including
zero offset. Of 44, 17 and 11 groups, 35, 14 and 10 permit movement.
Upper tails with one added to numerator and denominator over 999
draws were .685, .034 and .915. Without 103a the later tail is
still .037 despite losing to Own. Beating misplaced cues is weaker
than improving B's forecast. Reversing the correction after the
development miss gave +.607, −3.914 and +.036 ms, with ceilings
2.217, .227 and 1.334. Neither fixed direction transferred.

## Which marks survived?

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
on #384's development tags, then the first alphabetical tag with
wearer marks on each remaining date. Use Gubnitsky et al.
[S04](../../SOURCES.md#s04-may-recordings) first sheets on 20 and
23 May as in [#448](https://github.com/DenisSergeevitch/whales2human/pull/448).
The launch inventory already omits duplicate views. Exclude eight
nonbinary sheets and sw140b clip 27 and sw143a clip 8. Use one
record or sheet per prediction. Screen wearer credits against other
tags that day on both first intervals within 2 ms. Check conflicting
marks within 2 ms of used clicks including tied starts. A competing
mark must have arrived by B3, even for the check on B3 itself.
Read each series up to its first nonpositive gap or last available
column. Thus line 156 has no usable gap and cannot supply A5. Line
396 declares 54 clicks but supplies only 39 consecutive positive
gaps. Its opening remains usable. The labels and call boundaries are retrospective.

| Group | Wearer | Credit | B clash / overlap | No A | A5 absent or late | A clash | Unknown B5 | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 950 | 52 | 49 / 0 | 332 | 187 | 28 | 5 | 297 |
| Later | 198 | 17 | 14 / 0 | 64 | 38 | 11 | 6 | 48 |
| May | 228 | 5 | 1 / 1 | 111 | 45 | 2 | 7 | 56 |

A missing fifth mark does not establish a stop. Dropping later
collisions at B4 or B5 gives 289, 44 and 56 cases, with savings
−1.779, +3.161 and −1.311 ms. Require also a pulse spacing
difference ≥.20 ms (first three medians or May sheet summary)
and the figures become 148, 15 and 29 with −2.147, +3.986 and
−.997 ms. This cannot identify either source.

**Corrections.** Before transfer we removed a possible future read
in the overlap screen and grouped equal residuals at half-nanosecond
precision. Development rows and scores did not change. After transfer
we found that both readers treated 65535 as a pulse measurement.
The invalid subset had 150 and 17 cases, savings −2.140 and
+4.009 ms. Requiring all three valid values changed seven spacing
fields, four subset memberships and **no primary forecast**.
See the [revision log](../../experiments/shared-error-plan.md).

Next test on separate groups with known individuals and real-time
marks. Calibrate on the recipient's recent rhythm first. Seek
occasions where the other voice and that calibration disagree.
