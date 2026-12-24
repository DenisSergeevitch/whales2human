# T-1581 · Did faster clicking predict a move toward the other tag's depth?

**Retire this rule.** When the gaps on tag A got shorter, tag B moved
toward A's depth in 237 of 424 cases (56%). When they got longer, B did
so in 164 of 292 (56%). Adding the order of the gaps to a forecast of
vertical motion **raised mean squared error by 1.32%**, from 5.7962 to
5.8727. It helped on one of six dates. These are apparent sources on
paired tags. We cannot tell which clicks B heard.

@alex-karo with OpenAI Codex · [#1581](https://github.com/DenisSergeevitch/whales2human/pull/1581)
· [plan before scoring](https://github.com/alex-karo/whales2human/blob/2532bc6d422aa286d40e37eb688f00ace06b0875/experiments/depth-direction/plan.md)
· [replay](../../experiments/README.md#t-1581-click-pace-and-depth)
· exploratory reuse of [shared hunting depths](../current/shared-layer.md).

## What the forecast knew

A change in search pace might mark a useful depth for a companion.
The two animals might also be in the same part of a dive. We tested
a change **during regular clicking**. Earlier tests used a
[pause](thirty-checks.md), a [feeding buzz](buzz-turnback.md) or
predicted a [bend in either direction](click-brake.md).

Divide each 40 s block into four equal parts. Use A's median gaps in
parts 1 and 2. A 20% increase in click rate adds 0.5 m per 10 s toward
A to the forecast. Reversing the two gaps subtracts the same amount.
Use the log ratio and cap the adjustment at ±0.5 m per 10 s as in
the [plan](../../experiments/depth-direction/plan.md). Part 3 lets
the forecast see any movement that has already started.

At second 30, fix the positive direction from B's last depth toward
A's last depth. Forecast B's vertical speed between its first and last
detections in seconds 30 to 40, in metres per 10 s. Keep the same sign
if B crosses that depth. This measures a vertical component only.

The comparison uses both tags' recent motion, depths and separation,
B's three paces, A's last pace and its first two paces in sorted order.
It knows how different those paces were. The correction adds which
came first. Fit the comparison on five dates and score the sixth.
Keep both directions, overnight records and all views of each date
together. No setting changed after scoring.

| Tag pair | Scored faster / slower | Continue B | History | Add order | Cases improved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119a/b | 58 / 49 | 4.2347 | 3.9210 | 3.8470 | 58/107 |
| 061b/c | 73 / 55 | 6.0912 | 5.2515 | 5.2881 | 63/128 |
| 090a/b | 97 / 63 | 4.0317 | 3.5487 | 3.5931 | 74/160 |
| 140a/b | 80 / 45 | 12.2762 | 10.9773 | 11.1487 | 61/125 |
| 241a/b | 46 / 36 | 4.3449 | 4.9123 | 4.9783 | 41/82 |
| 215a/b | 70 / 44 | 6.4727 | 6.1666 | 6.3812 | 47/114 |
| Equal dates for error, totals for counts | 424 / 292 | 6.2419 | 5.7962 | 5.8727 | 344/716 |

Lower is better. The correction made 372 misses larger. The plan required
at least 1% less error and five date wins. Each date cleared 30 forecasts
with both signs. Reversing the correction scored 5.8052. Fitting a
nonnegative weight to the training residuals gave zero in all six fits.

## Did the order matter?

- Removing one date at a time from the score left an error increase of
  0.0489 to 0.1066. Removing the largest group (090) left 0.0829.
  The central 95% of all 46,656 ordered bootstrap samples of six dates
  gave increases of 0.0038 to 0.1507. This measures sensitivity to
  date weights with fits fixed. Six dates and possibly repeated animals
  limit what it says about other whales.
- In **812 of 999** trials, shifting the cue within each ordered pair
  did at least as well (add-one tail .813). The shifts keep the sequence
  in circular order but can cross dives. Training on the first three
  dates alone raised later error from 7.3333 to 7.4896 with the correction.
  It lost on all three.
- Moving the second clock by −2 s lost 62 cases and added 77
  (4.8726 to 4.9382). At +2 s it lost 66 and added 65 (5.6760 to
  5.7148). A stricter copy screen removed 121 (6.0625 to 6.1490).
  Each check rebuilt the sample and refit the models.
- Before issue, B was already moving toward A's reference depth faster
  on average in the group where A sped up. The part 3 means were 1.20
  versus 0.74, then 1.32 versus 0.91 in part 4. In a further check
  one bin before part 1, the means were 0.75 versus 0.89 on the 363
  and 247 available histories. These pooled comparisons use the axis
  fixed at issue. They cannot date the onset of a response.

**All four changes of direction.** This count and the two 56% rates
are descriptive checks after scoring. History got the sign right
651 times and the correction 649. Use block start on the first clock
in seconds and the last S429C row keys on A and B to find each case.

| A → B | Start | Row keys A / B | History | With order | Observed |
| --- | ---: | --- | ---: | ---: | ---: |
| 119a → b | 9400 | 2174074 / 2206939 | +0.024 | −0.172 | −2.314 |
| 090b → a | 32200 | 2538707 / 2508784 | −0.427 | +0.073 | −0.504 |
| 140b → a | 21640 | 4720239 / 4658177 | +0.081 | −0.087 | +2.114 |
| 215b → a | 16720 | 7453505 / 7419185 | +0.097 | −0.123 | +0.291 |

## Did missing clicks hide a benefit?

The [pressure check](../../experiments/depth-direction/coverage.md)
was planned **after** the primary result. We kept each forecast and
used the first and last of 100 pressure samples in the next 10 s.
[Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
covered all 488 decisions on the first three dates, including all 93
without enough later clicks. These are the same deployments. Both
products may use the same pressure signal.

| Pressure outcome | Cases | History | With order |
| --- | ---: | ---: | ---: |
| Enough later clicks | 395 | 4.2946 | 4.2961 |
| Too few or too short a span | 93 | 16.0259 | 16.3173 |
| Both groups | 488 | 6.4523 | 6.5001 |

The excluded cases were harder to predict on all three dates.
The correction helped on the 44 recovered cases on 090 but lost on
the 17 on 119 and 32 on 061. The pooled median absolute error over
all 488 fell slightly, from 1.011 to 1.008. The planned measure still
got worse. The other 31 missing cases remain unmeasured.

## Which records support this result?

[Marques and the field and annotation teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
supplied 640,116 detections on 12 tags. No repeated time within a tag.
The table gives first and last local detection times in seconds, rounded
to whole seconds. They bound the search and cannot guarantee coverage.
The [split and clocks](../../experiments/depth-direction/plan.md#data-and-split)
use [#429 via #775](pace-transfer.md). The first three dates also
have S06 views. Use no other excerpts or reannotations.

| Date | Tag extents in pair order | Directed blocks | Bad history | Possible copies | Depth cut | Lost faster / slower |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a 4520–33463, b 2650–28373 | 1290 | 1136 | 14 | 16 | 10 / 7 |
| 2015-03-02 | 061b 651–26804, c 617–20736 | 1008 | 826 | 8 | 14 | 18 / 14 |
| 2015-03-31 | 090a 2351–36318, b 396–32348 | 1574 | 1354 | 14 | 2 | 22 / 22 |
| 2018-05-20 | 140a 478–32921, b 4230–40410 | 1332 | 1180 | 6 | 14 | 1 / 6 |
| 2019-08-29 | 241a 1946–84077, b 30–80200 | 3992 | 3874 | 6 | 14 | 6 / 10 |
| 2021-08-03 | 215a 7867–56223, b 2925–33117 | 1512 | 1386 | 0 | 4 | 6 / 2 |
| Total | | 10708 | 9756 | 48 | 64 | 63 / 61 |

After the history, copy and depth screens, 840 forecasts remained.
Removing all later marks changed none of those inputs. The 716 scored
directions came from 407 blocks. An independent program grouped marks
by time and used augmented least squares. All 716 row sets matched,
with cues, outcomes and predictions within 1e−9. This checks the
calculation on the same recordings.

Both tags had to be at least 100 m deep and at least 10 m apart in
depth at their last marks. On the first three dates the pressure
checks stopped before known release flags. Median absolute differences
at those marks ranged from 0.05 to 0.82 m across tags, maximum 1.32 m.
This supports distinct depth tracks. It does not identify a caller.
Norway included [sonar exposure](next-click.md). Excluding it from
scoring still left an error increase of 0.0786.

Timing offsets use retrospective matches. [Clock drift and skips](thirty-checks.md)
remain possible. S429C lacks waveforms, sample rates, filter delays,
direct peak and echo checks, and bounds on travel time. Masking,
clipping or a third animal could change the apparent pace. The copy
screen can miss variable delays. We cannot verify attachment throughout
or establish that the cue reached B before its motion in any case.

**Next test.** On new dates, use synchronized tags with continuous
depth and independent source locations. Measure arrival on B and keep
windows even when B's later clicks are missing. Check movement before
arrival against movement after it.
