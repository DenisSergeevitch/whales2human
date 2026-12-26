# T-199 | Which companion closed more of the depth gap?

**The forecast failed in both trios.** After a marked feeding minute,
giving the companion closer in depth a 10 m advantage raised mean
absolute error. The actual timing beat the average shifted timing.
The forecast based on movement alone did better still.

| Encounter | Trials | Marked | Motion | Marked +10 | Always +10 | Rotated | Wins / losses on marks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Norway, 18 July 2005 | 368 | 108 | 88.620 | 88.782 | 89.745 | 88.950 | 51 / 57 |
| Gulf, 11 September 2002 | 378 | 94 | 54.675 | 55.532 | 59.114 | 55.782 | 30 / 64 |

Errors are metres of difference in gap closure. On unmarked trials
the motion and marked-rule forecasts coincide. For Norway sources a,
b and c respectively, 24/132, 25/124 and 59/112 trials were marked,
with changes in error of +0.152, -0.081 and +0.444 m. For the top,
middle and bottom Gulf panels, 33/130, 24/129 and 37/119 were marked,
with changes of +1.354, +0.667 and +0.521 m.

## A paired forecast

At source minute boundary t, use the minute ending 60 seconds earlier.
Average its two edge depths to estimate the feeding layer even on
unmarked minutes. Freeze that depth. For each companion take its latest
depth by t (age under 60 s), then measure how much its absolute distance
to the layer shrinks over two sample intervals. Subtract the farther
companion's reduction from the nearer one's. A negative result may mean
a larger approach by the farther animal or a larger retreat by the nearer
one. Neither measures actual swimming range.

Project each depth by adding half the previous two-minute change,
floored at zero. Apply the same subtraction to the projections. Both
forecasts thus account for depth ordering, the layer and recent motion.
Add 10 m to the predicted contrast only for a marked minute. Also try
adding it every time and all nonzero cyclic shifts of marks within
each source's eligible sequence. Shifts preserve order but compress
time across exclusions. No fitting or splitting of a date. The
[plan](../../experiments/trio-choice-plan.md) required beating all three
alternatives on both dates.

- At [S23](../../SOURCES.md#s23-norway-sonar-states) CSV row 1487 on
  199a, b was nearer (2445) than c (3110). The observed contrast was
  -174.29 m. The forecast moved from -23.03 to -13.03 m. Row 1500
  went the other way, from -94.91 to -84.91 against -63.01 m.
- In [S174G](../../SOURCES.md#s174g-gulf-trio) top panel minute 673,
  motion and the measured contrast both gave 134 m. The update introduced
  a 10 m error. At minute 692 it helped, moving -44 to -34 against -32 m.

## Coverage and checks

Count the first failed test in companion order. Require at least 50 m
for the layer and both recipients, and two consecutive minute steps each
for history and follow-up. Missing color means unavailable depth. A tie
means the two distances differ by less than 20 m.

| Trio | Boundaries | Source history | Layer | No overlap | Shallow or missing | History | Follow-up | Tie | Used |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Norway | 2306 | 6 | 826 | 238 | 835 | 0 | 0 | 33 | 368 |
| Gulf | 885 | 6 | 129 | 49 | 122 | 11 | 8 | 182 | 378 |

Omitting each source in turn left error increases of 0.039 to 0.286 m
in Norway and 0.597 to 1.012 m in the Gulf. Dropping cases where the
nearer companion had already closed more over the preceding two minutes
left 164 and 137 trials. Errors rose from 97.249 to 98.038 m and from
53.263 to 54.314 m respectively. Moving marks one minute earlier or
later raised error against each corresponding baseline in both trios.
With a stricter Gulf symbol match (36 of 37 pixels), 84 marks remained
and error rose from 54.675 to 55.426 m.

Minutes overlap and animals change roles. Omitting a source keeps it
as a companion. Two reused dates give little information about
uncertainty across encounters.

## What the marks can tell us

Norway uses [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
relative starts through 199b plus 13 h 30 min. As in [#100](buzz-depth.md),
a common two-hour shift cancels. With asynchronous samples, part of the
first recipient interval may have elapsed at prediction. The buzz bin
ends before either latest sample. Its label cannot establish feeding depth.

For the Gulf we inspected Figure 5.7.6 and used the calibration from
[#174](https://github.com/DenisSergeevitch/whales2human/pull/174).
The caption mentions creaks without an explicit symbol key. Triangles
are candidates. One pixel represents about 20 s horizontally and 4 m
vertically. Triangles overlap, and 10 m spans only 2.5 pixels. All
phases including exposure remain. Shared disturbance, dive stage and
prey may affect both trajectories. We rely on the teams' assignments
to wearers. We cannot resolve competing clicks, echoes, travel time
or hearing. An unmarked bin cannot establish silence.

@TeaOwl used Codex for design and [replay](../../experiments/README.md#t-199-trio-choice).
A second calculation from the same extracted minutes independently
joined the timelines, checked all 746 targets and forecasts and
enumerated every shifted label per case. Mean errors agreed to five
decimals. This checks arithmetic on reused observations. Unlike
[#102](https://github.com/DenisSergeevitch/whales2human/pull/102),
which reweighted one recipient's stretches, this comparison keeps
both companions together. Seek synchronized positions and measured
prey layers on new dates.

## Why did actual timing beat the average shift?

After seeing the failed forecast, we [planned a control check](../../experiments/trio-choice-plan.md#rotation-audit-after-the-result)
at 0c22949. The same 746 trials and predictions stay fixed. This checks
how unusual the timing advantage was among offsets on those dates.

Allow each source its own circular offset, now including zero. Enumerating
all combinations gave 465,027 of 1,833,216 (25.4%) in Norway and 201,364
of 1,995,630 (10.1%) in the Gulf with error at most the observed error
(within 1e-9 m). These are fractions of shifts, not significance levels.
The trials overlap and shifting ignores real gaps between eligible rows.

A second control kept the same source, nearer companion, sign category
of the motion forecast (positive or other), and source depth change
over the marked or unmarked minute (below -30, within +/-30, above
30 m). Within each group every possible shift including zero gives
each row the group mark frequency on average. Apply that frequency
to the difference in absolute errors with and without the 10 m update.
Singletons and groups with only one label stay unchanged.

| Trio | Marks in mixed groups | Rows in mixed groups | Source-only excess error | Change removed by grouping | Remaining excess error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Norway | 102/108 | 337/368 | 0.166 | -0.129 | 0.295 m |
| Gulf | 94/94 | 316/378 | 0.248 | -0.038 | 0.286 m |

Positive excess means a worse control than actual marks. The source-only
column differs slightly from the original comparison because it includes
zero. Grouping made the average control worse in both trios. The residual
remained positive omitting any one source (0.235 to 0.359 m in Norway,
0.128 to 0.470 m in the Gulf), although it was negative for the middle
Gulf source alone. The strict Gulf reading gave 0.284 m overall.

Thus preserving these coarse movement conditions did not explain away
the average advantage. It remains possible that the timing tracks other
aspects of the dive or shared prey. Even the actual marks lost to motion
alone. An independent calculation read the original row output, rebuilt
depth-change groups from CSV lines and image columns, counted offsets by
sorting one source's errors and explicitly rotated marks in each group.
The counts agreed exactly and mean errors agreed within 1e-9 m.

## Between two clicking companions

**A whale between two others in depth ended up on the faster side
of its own motion forecast 25 times and on the slower side 25 times.**
Moving the forecast 10 m toward the faster list increased mean absolute
error from 22.09 to 23.61 m. This fails the [planned rule](../../experiments/trio-pace-plan.md)
on the one date with support. [#3367](https://github.com/DenisSergeevitch/whales2human/pull/3367) В· @TeaOwl with Codex В· exploratory.

We reversed the roles in [#199](https://github.com/DenisSergeevitch/whales2human/pull/199).
Ask which way **one** recipient B would move given two companions
on opposite sides in depth. Use the same dates as above. At B's
minute boundary, project its depth one minute ahead by adding half
its last two minutes of travel. Compare with adding another 10 m
toward the shorter median gap between clicks. Count consecutive
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
detections 0.2 to 2 s apart, both in the minute ending 30 s before
prediction. Require ten gaps per companion, at least a 1.1 ratio
of medians and at least 20 m separation on each side.

### Can we put the records together?

Use Marques and Thomas [S344L](../../SOURCES.md#s344l-three-tag-distances)
Figure 1 for Gulf depth at three-second intervals, independent of
whether B has clicks listed at follow-up. Mark Johnson provided the
measurements. The match to SWSS is [inferred](measured-companion.md).
Use the **diagnostic** times and offsets from @weals-theater's
[#996](gulf-tag-depth-clock.md). Its nominal clock failed. The check
below reuses its data and cannot validate a second-accurate alignment.
For Norway use the [S23](../../SOURCES.md#s23-norway-sonar-states)
minute depths with [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
relative starts above. This includes exposure periods.

Compare each depth with the nearest detection within 1.5 s, taking
the earlier on ties. Match rival lists on the same depth samples.

| Date and suffixes a, b, c | Distinct times | Matches | Median absolute depth errors (m) |
| --- | --- | --- | --- |
| Gulf 2002 | 48448, 35509, 44602 | 7606, 5435, 6314 | 2.49, 5.05, 4.31 |
| Norway 2005 | 7252, 22212, 28882 | 57, 198, 234 | 0.13, 0.17, 10.65 |

Collapsed one repeated time on Gulf a and 24 on b. No conflicting
depths. On 4,144 to 4,722 common Gulf samples per comparison the
assigned lists scored 2.75вЂ“5.54 m vs 37.78вЂ“66.66 m for alternatives.
Norway failed. Comparisons involving a had zero to 15 common samples
against 20 required. This limits checking even though individual
depth errors were small.

### What remained to predict?

| Screen in order | Gulf | Norway |
| --- | ---: | ---: |
| Boundaries across all three recipients | 2064 | 2306 |
| Missing B history or current depth | 10 | 6 |
| Missing follow-up | 4 | 3 |
| Missing companion depth under 60 s old | 0 | 362 |
| Any whale shallower than 50 m | 1056 | 1537 |
| No qualifying pair on opposite sides | 808 | 294 |
| Too few intervals | 60 | 104 |
| Too similar a pace | 76 | 0 |
| Scored | 50 | 0 |

Of 104 Norwegian opportunities, list a alone fell short on 88,
b alone on eight and both a and c on eight. No inference of silence.
In the Gulf, a, b and c supplied 3, 24 and 23 recipient decisions
across 32 runs of adjacent minutes. Faster was deeper 35 times,
shallower 15 times. This passed the count requirements.

| Gulf rule | Cases | Motion | Toward faster | Toward slower | Nearer depth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Planned | 50 | 22.089 | 23.605 | 24.263 | 23.377 |
| Both current and earlier available | 26 | 25.225 | 27.026 | 25.940 | 26.203 |
| List times в€’15 s | 49 | 23.453 | 23.787 | 26.311 | 24.806 |
| List times +15 s | 53 | 24.306 | 25.682 | 26.297 | 26.349 |
| Post hoc minimum gap 0.4 s | 34 | 26.196 | 25.990 | 29.632 | 29.883 |

Errors in metres. The minute-earlier contrast scored 27.582 on
the 26 shared cases. The 10 m rule helped on 20 and hurt on 30
of the original 50. At local second 49422 on b it pushed 10 m
deeper when the outcome was 38.83 m shallower than projected.
At 74982 on a the outcome was 13.55 m deeper and the same push
helped. Removing one recipient increased error over motion by
1.26вЂ“1.70 m, removing one occupied hour by 0.79вЂ“2.00 m.

**Could a smaller push save the required metre?** After scoring,
multiply each observed depth minus its motion forecast by +1 when
faster is deeper and в€’1 otherwise. Absolute error after a constant
push equals distance from that signed residual to the push size.
Any median minimizes their sum. The middle values were в€’0.698
and +0.105 m, so zero already minimizes error. Even fitting to
the shifted outcomes could save at most 0.159 m at в€’15 s and
nothing at +15 s. The stricter gap check flips the sign but saves
only 0.206 m even at its optimum.

A separate PDF reader, decimal interval scan and direct search
over residual breakpoints reproduced the cases and scores. It
caught one stale-depth handling error in the initial sensitivity
runs, recorded in the plan. List density can reflect detection
conditions, echoes or other whales. The 30 s buffer cannot verify
arrival or who heard a click. Shared prey, dive phase and prior
acceleration remain alternatives. These dependent minutes from
one encounter cannot establish an absence of response. A fresh
test needs synchronized audio with direct arrivals and continuous
movement on all three tags.
