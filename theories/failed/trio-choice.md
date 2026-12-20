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
