# T01 | Does a feeding buzz tell us which whale's depth to follow?

**Inconclusive on a second trio.** When two companions were at
different depths, picking the one with a marked feeding buzz gave
**68.02 m** mean absolute error for a third whale's depth two minutes
later. Averaging the two forecasts gave **67.80 m**. On 12 September
2019 the three recipients contributed **15, 1 and 104** informative
minutes. The [plan](../../experiments/buzz-choice-plan.md) required
five each. The 2005 [failed forecast](../failed/buzz-depth.md) stands.

The buzz rule rarely differed from a simpler alternative. In **115 of
120** cases, picking the whale that buzzed meant picking the deeper
whale. [Five exceptions](#when-the-shallower-whale-buzzed) show how
little room this sample leaves to separate sound from depth.

[T01](dive-intention.md) · [#333](https://github.com/DenisSergeevitch/whales2human/pull/333)
· @9yocat-rgb with OpenAI Codex · [Run and verify](../../experiments/README.md#which-depth-to-follow)

## Which observations count

A feeding buzz is a rapid series of clicks associated with a prey
capture attempt. We used the **start** of at least one such series
in a minute, as assigned to the wearer by the team of
[Wensveen et al. (2025), S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
They inspected spectrograms and listened to the recordings. A zero
means no marked start. There are no individual click times or direct
and reflected paths here to check that the potential recipient heard
the sound. It could have been following the same prey or dive cycle.

The [3S field report, S164F](../../SOURCES.md#s164f-double-deployments)
counts three tagged animals on 12 September (printed p. 88). We used
sw19_255b, c and d. Table 3.1 and pp. 54–55 put **a and b on one
animal**. The report repeats a tag-on position and GPS file label
for c and d, and the Fig. 3.12 caption names c twice. Deployment
times and transmitters differ and the plot labels both tracks.
At 235 aligned baseline minutes c and d differed in 102 buzz flags
with a median absolute depth gap of 537.30 m. This argues against a
copied series. Assignment still relies on the field team. See also
[the double-tag check](../failed/two-tags.md).

The study reports **depth sensor failure** on d during baseline
(Table 1, note 2). We used only its 235 included minute boundaries
from 09:00 through 12:54 UTC. The study's
baseline mask can include post-exposure periods. The trio overlap
precedes its scheduled trials (report p. 25). Of 554 distinct local
records used for the informative cases, including histories and
targets, 31 flag unidentified pulsed sonar in the preceding two hours.
None flag test pulses or a no-sonar run. A common disturbance remains
possible.

## Forecast fixed before scoring

This is an exploratory transfer of
[#100](https://github.com/DenisSergeevitch/whales2human/pull/100).
It asks which **source** to follow. [#199](../failed/trio-choice.md)
chose between recipients. [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
used paired wearers. Other work has used b and c. Here d supplies a
third animal. We held out the four deployments 254a and 255b/c/d
together, including records across midnight. This uses up one trio
encounter for testing. The
[Gulf test](https://github.com/DenisSergeevitch/whales2human/pull/334)
uses a different recording.

Take each wearer in turn as the potential recipient B. The other
two are the candidate sources, called donors here. At forecast time
*t*, B must be at least 50 m deep with uninterrupted minute
depths from *t*−120 to *t*+120 s. Future readings serve only to check
coverage and score the endpoint. For each of the other two whales,
use the complete minute ending in (*t*−120, *t*−60] s. Require both
edge depths, a binary annotation and **one positive of the two**.
The edge average approximates that whale's depth. Nominal end lags
were 60, 76.8 or 103.2 s. The margin protects ordering subject to
clock error. It cannot establish an arrival time.

Project B by adding half its previous two-minute depth change to
its current depth, floored at zero. From that projection move up to
10 m toward each of the two depths separately. **Shared** averages
these predictions. **Buzz** chooses the marked one. **Swap** chooses
the other. Score where they differ by at least 10 m. In all 120
informative cases the moves were opposite full 10 m steps, so
Shared equalled B's motion forecast. All comparisons already require
one positive minute. We test what knowing **whose** minute adds.

First exclusion per B, using the study mask throughout.

| B | Total | Outside mask | Shallow | No past | No follow-up | Missing donor | Neither | Both | Low contrast | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 255b | 1,059 | 205 | 271 | 4 | 2 | 395 | 62 | 49 | 56 | 15 |
| 255c | 492 | 19 | 113 | 2 | 2 | 179 | 73 | 31 | 72 | 1 |
| 255d | 260 | 25 | 37 | 2 | 2 | 0 | 56 | 17 | 17 | 104 |
| All | 1,811 | 249 | 421 | 8 | 6 | 574 | 191 | 97 | 145 | 120 |

## What changed the error

Mean absolute error in metres. A positive saving favors Buzz over
Shared. Wins and losses use the same comparison.

| Recipient or check | Minutes | Shared | Buzz | Swap | Rotation | Saving | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 255b | 15 | 79.97 | 83.38 | 76.64 | 84.38 | −3.41 | 5 / 0 / 10 |
| 255c | 1 | 168.92 | 158.92 | 178.92 | 158.92 | +10.00 | 1 / 0 / 0 |
| 255d | 104 | 65.07 | 64.93 | 66.47 | 64.17 | +0.15 | 53 / 0 / 51 |
| Informative | 120 | 67.80 | 68.02 | 68.67 | 67.49 | −0.22 | 59 / 0 / 61 |
| Include low contrast | 265 | 77.85 | 77.97 | 78.22 | 77.74 | −0.12 | 59 / 142 / 64 |
| Disjoint targets | 67 | 73.17 | 72.58 | 74.43 | 72.55 | +0.59 | 36 / 0 / 31 |
| Trim final 30 min of d | 94 | 70.71 | 69.40 | 73.32 | 68.81 | +1.31 | 53 / 0 / 41 |
| Donor clocks −60 s | 123 | 68.28 | 68.48 | 69.13 | 68.21 | −0.20 | 60 / 0 / 63 |
| Donor clocks +60 s | 122 | 69.15 | 69.60 | 69.82 | 68.78 | −0.45 | 58 / 0 / 64 |
| No approach by t | 52 | 69.84 | 74.99 | 65.85 | 74.01 | −5.16 | 13 / 0 / 39 |
| No approach by t−180 s | 42 | 79.89 | 84.62 | 75.94 | 82.44 | −4.73 | 11 / 0 / 31 |

The plan required 30 total and five per B before treating a
nonpositive saving as failure here. A candidate needed at least 1 m
saved, better scores than Motion, Swap and rotation, and the planned
robustness checks. We kept the original minimum for each recipient.

- The 120 cases used 118 distinct marked minutes. Removing one B at
  a time left savings of −2.57 to +0.24 m, one UTC hour −0.91 to
  +0.44 m and one occupied quarter-hour −1.02 to +0.71 m. These are
  sensitivity ranges within one encounter. There is no independent
  estimate of variation across new trios.
- Rotate which of the sorted donors was marked through each B's
  ordered informative cases. This keeps label counts and cyclic
  order, breaking alignment with real time. Of 15 × 1 × 104 offsets
  including the original, **1,028 of 1,560** tied or beat Buzz.
  These offsets reuse observations and need not be equally plausible.
- Keeping the earliest non-overlapping targets per B and using each
  mark once flipped the sign. So did dropping cases that used d
  after 12:24, whether donor or recipient. The 26 removed cases cost
  Buzz 5.75 m on average. Neither positive subset beat its mean
  rotation. We do not know which pressure readings, if any, were
  faulty. Clock shifts reselect eligible cases. The negative shift
  takes a newer minute and spends the timing margin.
- Even choosing the best common weight on Buzz **after** seeing
  the targets saved only 0.046 m against Shared on the 120 cases
  (error 67.753 m). Absolute error is linear between target crossings.
  The scorer checked every crossing and both endpoints. Since every
  Buzz move is ±10 m from Shared, the two middle values of
  `(target − Shared) / (Buzz − Shared)` give the tied range of
  best weights, approximately 0.219 to 0.298. This bounds only these
  blends on the fixed sample.

### Two checks against shared circumstances

**Same two sources, another recipient.** For 254a, from a separate
experiment, we used its latest boundary at or before *t* with a lag
under 60 s and required the very same donor minutes. The mapped tracks occupy
different areas (S164F Figs 3.11–12). This gives no measured range or
guarantee of inaudibility. It also compares post-exposure 254a with
pre-exposure recipients (CEE08 and CEE09, study experiments 7 and 8).
Of 120 attempts, 42 were too shallow and 18 had low contrast. In
60 matched cases using 56 distinct 254a minutes, Buzz cost less
locally. Local error rose from 60.79 to 62.44 m and 254a error from
81.13 to 85.10 m. This passed the planned comparison of savings
despite both forecasts getting worse.

**Prior activity.** Nine other 2019 deployments supplied 8,867
training windows with no overlapping test dates. We used one tag
each for 248 and 250 and omitted the 253 retagging. For each whale
we found the 50 most similar minutes by depth, recent changes,
strokes and prior buzz starts ([scales and tags](../../experiments/buzz-choice-plan.md)).
We used their median depth change for B and weighted the two moves
by each donor's estimated odds of buzzing from its history at bin
start. All 120 test cases had history. B's own history gave
54.05 m, the weighted prediction 53.70 m and using the
actual mark 53.43 m. B's recent activity can already overlap the
buzz. Stroke estimates near the surface are uncertain (S160W methods).

The **post hoc** challenge gave 53.98 m with equal weights, 53.53 m
choosing the more likely donor and 53.37 m for mean rotation (758 of
1,560 offsets tied or beat the mark). The 0.27 m gain over weighting
stayed positive dropping any quarter-hour (+0.17 to +0.32 m) or
trimming d (+0.33 m), but became −1.48 m without d as B.
This small gain depends on one wearer.

## When the shallower whale buzzed

**Post hoc.** In [the 2005 replay](../failed/buzz-depth.md) using
[Isojunno et al., S23](../../SOURCES.md#s23-norway-sonar-states)
and [Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
relative starts, Buzz lost to Shared, 43.39 vs 40.53 m. A common
two-hour shift preserves the comparisons. We did not join archives.
A rule that always picked the deeper donor scored 44.00 m.
Buzz beat it on **all seven** disagreements (one, five and one
for a, b and c, seven distinct marks across five quarter-hours).

In 2019 the deeper rule scored 67.97 m. Buzz won **two of five**
disagreements, five marks across three quarter-hours. Here are all
five, with one-based S160W `mtab` locators and absolute errors in metres.

| Recipient row | Marked donor row | Deeper | Buzz |
| --- | --- | ---: | ---: |
| b 14432 | d 15897 | 135.25 | 155.25 |
| b 14492 | d 15957 | 71.65 | 91.65 |
| b 14493 | d 15958 | 47.64 | 27.64 |
| d 15787 | c 15324 | 151.69 | 131.69 |
| d 15959 | b 14489 | 7.01 | 12.99 |

A forecast can change its absolute error by at most the distance it
moves. The two rules coincide elsewhere and differ by 20 m on each
disagreement. Even perfect outcomes for Buzz could therefore save
at most **7 × 20 / 211 ≈ 0.66 m** in 2005 and **5 × 20 / 120 ≈ 0.83 m**
in 2019 against choosing deeper. This limit concerns a different
comparison from the planned 1 m test against Shared.

## Why the direction check gives away the answer

**Post hoc.** The original check keeps B only if its preceding
two-minute change does not point toward the **marked** depth. If B
is descending, that depth must be at or above B. The projection is
deeper than B. If both donors passed, both moves would go shallower
by strictly positive amounts up to 10 m. Their difference would
be under 10 m, which excludes the case. The reverse holds for ascent.

So after selection, take the shallower donor if B is descending and
the deeper if ascending. Of 211 informative cases in 2005, one
donor qualified in 203 and neither in eight. In 2019 the counts were
117 and three. The marked donor passed in **98 and 52** respectively.
B was moving in every retained case. This direction rule reproduced
all 150 choices and their errors without reading the mark **once the
subset was known**. It cannot pick the subset in advance. The main
comparison never applies this restriction.

Checking motion from *t*−300 to *t*−180 s avoids overlap with the
source minutes. All had history. Of 120, zero, one or both donors
passed in 13, 103 and four cases. Of 42 retained cases, three had
zero change and the rule matched 39 of 39 moving cases. This earlier
agreement is empirical. Either donor would have passed at c 15406.

At d 15774, B had been rising and c's earlier buzz minute was
deeper (15311). Projecting a slower rise cut error from 10.18 to
0.18 m. A minute later at
15775, the same choice (15312) raised error from 0.53 to 10.53 m.
The forecast windows overlap. Neither example dates a response.

## What would settle the question

On new trios with synchronized tags, check a direct arrival at B
and measure range. Match dive phase, local prey and activity **before**
arrival. Choose windows without using which donor buzzed, then require
examples where each depth carries the mark for each recipient.
Compare with prior motion, both depths, choosing deeper and rotated
marks by held-out encounter. These records establish neither
reception nor causation.

Codex implemented [the first plan](https://github.com/9yocat-rgb/whales2human/commit/047a863cc74dade9206f0a5e92ca4fa1697495d9),
froze [the scorer](https://github.com/9yocat-rgb/whales2human/commit/c999fe0273a1fc7a6100a5629df6935e7e33611f)
and recorded the [selection and history](https://github.com/9yocat-rgb/whales2human/commit/b1b54c0c307f32df0ff79ab12f1851a97455c6ac)
and [depth-only](https://github.com/9yocat-rgb/whales2human/commit/fa1b95c183f34d3156e0b1c5981d1b867c425dda)
checks after scoring. A [second implementation](../../experiments/buzz_choice_audit.py)
joined by elapsed time from each donor end. It matched every
informative row and error on both dates and all 120 history predictions.
This checks the calculation on the same recordings.
