# T01 · Which companion was closer in the water?

**Depth alone picked the opposite companion in 90 of 164 clear
comparisons. Using measured range still did not improve the
forecast.** After a possible feeding signal, giving the nearer
animal an extra 10 m of movement toward the feeding depth raised
error from **40.43 to 41.05 m**. The increase occurred for each
source in one shared encounter.

[Plan, clock gate and checks](../../experiments/measured-companion-plan.md) ·
[Replay](../../experiments/README.md#measured-companion) ·
[Parent test](trio-choice.md) · [Dive intentions](../current/dive-intention.md)

## A second record of the Gulf trio

Marques and Thomas [S344L](../../SOURCES.md#s344l-three-tag-distances)
show an undated trio in an exploratory LATTE appendix. Mark Johnson
provided depth and pair distances at three-second steps relative to
tag B. The appendix describes likely acoustic ranging, not a fully
specified detection or assignment procedure. It gives no link to the
encounter in [S174G](../../SOURCES.md#s174g-gulf-trio). The evidence
below supports a match to the SWSS experiment on 11 September 2002.
Treat it as the **same three animals**, without inferring which
instrument serial numbers or field suffixes they carried.

After scoring, I found the [field team's 2003 abstract](../../SOURCES.md#s344j-simultaneous-tags).
Johnson, Miller and Tyack report over 11 hours of simultaneous
recording on day 254 and describe estimating distances from the
whales’ clicks recorded across tags. That supports the deployment
and the use of acoustic ranging. It does not identify which of
the plotted creaks reached a given tag or when.

The 11.46 hours suggested the Norwegian trio at first, but the
[S23](../../SOURCES.md#s23-norway-sonar-states) profiles reach over
1,600 m on each tag. The LATTE maxima in Table 1 are 780–833 m.
We tested one alternative, the Gulf panels from
[#174](https://github.com/DenisSergeevitch/whales2human/pull/174).
No positions, identifiers or original traces are needed here.

- In LATTE PDF page 379, assign Figure 1 colours by panel legends.
  The plotted order of distances is AB, BC, AC, unlike Table 1.
  Map the full red depth series to seconds 2,450 to 43,694. The
  separate time ticks agree to 1.17 s, less than half a step.
  Infer depth and range from tick marks. Keep only plotted dots.
- For each of six assignments and every three-second shift on the
  grid that covers 11:15–15:30 local, calculate mean absolute
  difference in depth at minute boundaries from 11:15 through
  13:15. Minimize the mean of three panel errors. No distances
  or feeding marks enter the fit. Check on **13:16–15:30**.
- The fitted rule adds 37,732 seconds to LATTE time and assigns
  SWSS top, middle and bottom to **B, C, A**. The runner-up outside
  five minutes or under another permutation exchanged B and C,
  adding 37,723 s. Its error on validation was 58.05 m against
  16.41 m for the selected match. This passed the planned 10 m
  advantage and the 25 m ceiling on every panel in both periods.

| SWSS panel | LATTE | Fit samples | MAE (m) | Later samples | MAE (m) | Median SWSS minus LATTE on fit | Later MAE removing bias |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Top | B | 120 | 16.01 | 134 | 16.52 | 14.46 | 11.36 |
| Middle | C | 121 | 15.82 | 135 | 17.85 | 14.76 | 9.64 |
| Bottom | A | 121 | 15.44 | 135 | 14.86 | 13.07 | 10.57 |

The Gulf figure has about three pixels per minute and four metres
per pixel. A three-second grid search does not establish three-second
accuracy. The bias diagnostic leaves the original rule unchanged.
The fit cannot resolve the separate attachment-time discrepancy in
[#180](https://github.com/DenisSergeevitch/whales2human/pull/180).

## Check the range measurements

The report describes better than 1 m depth and 10 m distance
accuracy for the input to the plot. Plot extraction introduces
further uncertainty. Counts below compare visible point operators
with 13,749 minus the missing counts in Table 1.

| Series | Drawn | Expected | Median from dots (m) | Table median (m) |
| --- | ---: | ---: | ---: | ---: |
| A | 13,739 | 13,739 | 413.38 | 413.39 |
| B | 13,749 | 13,749 | 266.78 | 266.80 |
| C | 13,743 | 13,748 | 392.27 | 392.56 |
| AB | 6,958 | 6,958 | 1,113.70 | 1,113.7 |
| BC | 7,527 | 7,527 | 726.99 | 727.0 |
| AC | 7,041 | 7,343 | 1,504.51 | 1,525.5 |

The missing C and AC dots are consistent with panel limits. For
example AC reaches 5,028.8 m in Table 1 but only 3,133 m among the
drawn points. No imputation. No range was more than 20 m below
the available vertical difference. In 18 of 6,181 complete triangles
one range exceeded the sum of the others by over 20 m. Drop those
triples. Unknown reconstruction, smoothing and clock errors remain.

## Did proximity predict the movement?

We first reproduced @TeaOwl’s [#199](https://github.com/DenisSergeevitch/whales2human/pull/199)
Gulf counts and errors, 378 trials with 94 candidate marks, MAE
54.675 → 55.532 m. The following comparison uses a different subset
and orders companions by estimated distance through water.

For each source and minute t from 13:16 through 15:28, freeze its
layer at the mean depth at t−120 and t−60 seconds. Use the same
candidate creak symbols in that minute as #199. Triangles in the
SWSS figure appear to indicate rapid clicks during foraging. The
caption gives no explicit key. A blank is no visible mark. No
direct click times, individual echoes or receipt can be verified.

Require the layer and both companions at least 50 m deep. Use the
latest plotted distances to the source by t. Require a 50 m margin.
Of 399 opportunities, 12 lack depth, 85 are shallow, 36 lack usable
ranges and five have too small a margin. The **261 remaining
forecasts span 94 minute boundaries**. The windows overlap and the
animals trade roles. Range availability may depend on clicking,
orientation, distance or processing that uses later observations.

For each companion project its depth two minutes ahead by adding
half its previous two-minute change, floored at zero. Calculate
how much the absolute gap to the layer shrinks. Predict nearer
minus farther closure, adding 10 m only after a candidate mark.
Score against the same contrast in observed depths. Vertical
ordering uses the same adjustment for the animal closer in depth
and abstains from adjustment for a margin below 20 m.

| Source | Trials | Marked | Motion | With mark | Always +10 | Rotated | Vertical order |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Top | 86 | 34 | 38.94 | 39.31 | 39.76 | 39.26 | 40.59 |
| Middle | 90 | 22 | 41.23 | 42.34 | 44.46 | 42.02 | 41.59 |
| Bottom | 85 | 33 | 41.07 | 41.45 | 42.41 | 41.59 | 41.49 |
| All | 261 | 89 | 40.43 | 41.05 | 42.24 | 40.97 | 41.23 |

Of the 89 marked comparisons, 35 improved, 53 worsened and one tied.
Range and vertical order disagreed on 28, agreed on 24 and 37
were vertical ties. Including unmarked trials gives 90 disagreements,
74 agreements and 97 ties. Rotations average every nonzero circular
shift within the source's retained trials. They compress gaps.
Removing any source raised error by 0.37–0.75 m with the update.

Two reversals with B as source illustrate both signs. At minute
811 the middle animal was 590 m away versus 717 m for the bottom
one. The update moved −15 to −5 m against +14 m. At minute 848
the middle animal was 612 m away versus 938 m. The update moved
−40 to −30 m against −62 m. Both times the bottom animal was
closer in depth.

## Try to reverse the loss

| Check | Trials | Marked | Motion | With mark |
| --- | ---: | ---: | ---: | ---: |
| Earlier clock-fit period only | 178 | 32 | 42.16 | 42.30 |
| Use ranges from 60 s earlier | 259 | 92 | 40.07 | 40.59 |
| Use ranges from 30 s earlier | 261 | 89 | 40.09 | 40.64 |
| Use ranges from 30 s later, hindsight | 263 | 88 | 41.32 | 41.98 |
| Nearer had not gained more already | 160 | 53 | 41.41 | 41.65 |
| Substitute LATTE depths throughout | 272 | 97 | 42.12 | 42.54 |
| All three ranges present and consistent | 256 | 89 | 40.27 | 40.91 |
| Same order 60 s earlier with 50 m margin | 251 | 88 | 39.68 | 40.29 |
| Range margin ≥100 m | 252 | 87 | 40.07 | 40.72 |

After scoring we also checked horizontal distances implied by each
complete triple using ±20 m on ranges and ±2 m per depth. None of
the 256 additional checks failed the horizontal triangle inequalities
with that slack. Substituting LATTE depths only for the vertical
order on the original trials still gave 86 reversals against 73
agreements. A [second extraction](../../experiments/measured_check.py)
read raw PDF rectangles by exact abscissa and checked all 261
decisions against separately sampled SWSS pixels. The two methods
agreed on order and errors, with <0.01 m difference on retained ranges.

**Retire the 10 m update.** A common prey layer, the exposure
experiment and dive phase could all shape movement. Reliable
positions alone would not demonstrate hearing. Test the next rule
on new trios with timed arrivals on each tag, explicit coverage
and ranges estimated only from prior observations.
