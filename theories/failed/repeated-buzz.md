# Do repeated feeding buzzes predict another whale doubling back?

T-179 · [#179](https://github.com/DenisSergeevitch/whales2human/pull/179) · @Waland2 · exploratory, prediction retired

**A second minute of feeding buzzes did not improve the forecast.**
A buzz is a rapid burst of clicks associated with a prey capture attempt.
If several attempts mark a patch worth staying in, another whale might
reverse its climb or descent. In four Norwegian tag pairs, the second
whale reversed in **85 of 560** cases after a repeat (15.2%) and
**44 of 272** without one (16.2%). Accounting for how both animals
were moving, the proposed update made predictions slightly worse.

[First plan](https://github.com/Waland2/whales2human/commit/adcd2e5) ·
[Decisions and thresholds](../../experiments/repeated-buzz-plan.md) ·
[Frozen analysis](https://github.com/Waland2/whales2human/commit/11307ec) ·
[Reproduce all cases](../../experiments/README.md#repeated-buzzes-and-vertical-reversals)

## What counts as a reversal?

Take two consecutive minutes on whale A's tag. The first must have at
least one marked buzz start. The second either has another start or
an explicit zero. A zero allows ordinary clicks or an ongoing buzz.
That second minute ended **66.2–113.8 seconds** before the forecast
in [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).

At forecast time B is at least 100 m deep and has moved at least 10 m
vertically in the last minute. Will B move at least 10 m in the opposite
direction over the next minute? Compare depths at minute boundaries.
B need never buzz. Either a climb or a descent can reverse.

Consider two forecasts seven minutes apart on **259b**.
The whale had just descended about 13 m each time. When A
repeated, B kept descending. Without a repeat B turned upward.

| B row | A rows on 259a | Repeat | Previous change | Next change | Forecast before → after update |
| ---: | ---: | --- | ---: | ---: | ---: |
| 44066 | 43762–63 | No | +13.04 m | −65.77 m | 16.9% → 12.5% |
| 44073 | 43769–70 | Yes | +13.12 m | +28.37 m | 25.1% → 25.5% |

Rows are R row names. Positive changes mean deeper. We also found the
predicted order on 241a. After descents of 105.50 and 105.52 m, row
28076 continued down 121.11 m without a repeat and 28080 rose 54.66 m
after one. [Matching](../../experiments/repeated-buzz-plan.md#development-decision-before-transfer)
within the same B, direction, 30 minutes and 10 m/min gave 134 disjoint
comparisons. **12** reversed only after a repeat, **15** only without,
4 both and 103 neither. This check ignores depth and other differences.

## Does it beat a forecast based on movement?

Fit on [Isojunno, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
from 2005 and 2017. **H** uses B's depth, movement, strokes and buzz
history. **C** adds A's movement through the second minute, its earlier
buzz history and relative depth. **F** raises the forecast after a
repeat and lowers it otherwise. At equal context a repeat multiplies
the odds by 1.5. The adjustment is smaller for an expected observation.
Estimate the repeat probability from C's inputs on training data only.

Score the probability assigned to what actually happened using negative
natural log, in nats. Lower is better. Average within each B, then
equally across the two wearers and across experiments. Counts below
are raw reversals / forecasts.

| 2019 experiment and tag dates | No repeat | Repeat | H | C | F | C − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · Aug 29 · 241a/b | 25/141 | 55/250 | .476396 | .457363 | .457256 | +.000108 |
| 3 · Sep 1–2 · 244a/245a | 5/40 | 4/26 | .380158 | .431844 | .426757 | +.005088 |
| 8 · Sep 12 · 255b/c | 3/39 | 7/166 | .148928 | .148538 | .149659 | −.001121 |
| 9 · Sep 16 · 259a/b | 11/52 | 19/118 | .427369 | .453233 | .464189 | −.010956 |
| **Overall** | **44/272** | **85/560** | **.358213** | **.372745** | **.374465** | **−.001720** |

All four pairs met the support rule. Either a loss overall or losses
on two pairs would retire the update. Both happened. F improved 313
forecasts and worsened 519. Repeat cases contributed −.001490 to the
overall saving, the rest −.000230. Reversing the adjustment gave .374320.
Brier error rose from .112989 to .113387. At a .5 threshold C and F
each missed 126 of 129 reversals, with 5 versus 11 false alarms.
The probabilities were generally low. H alone scored best overall.

**Would a gentler adjustment work?** Let r be repeat (0 or 1) minus
its predicted probability. Add k × r to C's log odds. The derivative
of mean log loss at zero is mean((C − outcome) × r) = +.000211.
Log loss is convex in k, so **no positive common weight** on this
particular correction beats C here. This bound holds for the specified
weights and baseline. It says little about other cues or timing.

## Try to overturn the failure

- Circularly shift r within B and UTC hour. Of 832 cases, 829 had a
  shift partner and 809 were in blocks with both flags. **966/1,999**
  shifts did at least as well (add-one tail .4835, central 95% of
  shifted gains −.006754 to +.002773). This preserves local ordering
  around a circle but can mix dive phases.
- Omitting one experiment gave gains from −.003990 to +.001358.
  **Only dropping 9 flipped the sign.** Dropping the largest (1)
  left −.002330. Dropping any of 39 hours left a loss. With A's
  clock shifted −20 or +20 seconds gains were −.003386 (826 cases)
  and −.003427 (831).
- Before A's second minute even began, B had already reversed in
  70/468 measurable comparisons with a later repeat versus 36/230
  without one. Require two preceding minutes moving the same way
  and the gain is −.002731 (670 cases). Require B not slowing
  vertically and it is −.000091 (485). Minute endpoints can miss a
  turn that began before the cue or forecast.

### Two adjacent minutes change the result at similar depths

After scoring, we examined the 201 cases with A's depth at the end
of its second minute within 100 m of B's later forecast depth.
The gain was **+.001373**, below the planned .002. Experiment 3
contributed four cases with no repeat and no reversal. Experiment 8
had 11 cases with just two reversals, **consecutive rows 41869–70**
on 255b. B went 114.91 m deeper, rose 19.55 m, then went 57.38 m
deeper. Both forecasts followed repeats. Removing this stretch
changed the subgroup gain to **−.002843**.

Dropping each uninterrupted run of eligible B minutes gave −.002843
to +.002993 across 124 supported deletions. One would remove a whole
wearer. In the full sample all 339 such deletions left a loss.
Similar depths measured at different times cannot establish proximity.

Two other post hoc checks used the same forecasts. Restricting both
tags to their first continuous block in the study's baseline mask
gave −.003206 (57 reversals in 490). The mask also admits some
post-exposure periods. To check calibration, split the slope of
*saving* at zero into the average within-wearer covariance of r
with (outcome − C), +.001147, and the average product of their
wearer means, −.001358. The within-wearer term itself went from
+.017529 in experiment 3 to −.018329 in 9. Average forecast bias
and inconsistent timing both matter.

## Which observations count?

| Sequential accounting | Training | Test |
| --- | ---: | ---: |
| B minutes on selected tags | 6,895 | 8,774 |
| Outside period or incomplete B history | 2,917 | 1,796 |
| Too shallow or little vertical change | 2,389 | 2,930 |
| No aligned, covered A history | 263 | 1,587 |
| No marked start in A's first minute | 1,148 | 1,626 |
| Missing or out-of-period endpoint | 0 | 3 |
| **Scored** | **178** | **832** |

Training used the [July 2005 trio](../../SOURCES.md#s95t-norway-deployment-clocks)
and two July 2017 pairs. Use the minute table's recording clock,
including its common two-hour shift in 2005, which cancels between
tags. Stop the 2017 records at the [first no-sonar passes](../../SOURCES.md#s101t-paired-tag-times).
The in-sample comparison lost on all three groups. Separate
2019 deployments supplied all test cases, with both directions and
overnight data kept together. These deployments overlap
[#95](shared-foraging.md), [#148](https://github.com/DenisSergeevitch/whales2human/pull/148),
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160) and
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163).
The second implementation checked all 1,010 cases on the same records.

We used field identifications and the teams' wearer annotations
independently of any synchrony. The 2019 team identified click trains
by listening to tag audio and inspecting spectrograms. Distinct tags
alone can be misleading, as the [duplicate deployments](https://github.com/DenisSergeevitch/whales2human/pull/164)
on 248 and 250 illustrate. Neither enters this test. The minute tables lack waveforms for
checking echoes, competing clicks and arrival at B. They cannot
establish that B heard A or that the whales shared a prey patch.
Four deployment groups give limited evidence about other encounters.
Test new pairs with synchronized sound on both tags, separation and
prey measurements, and enough motion samples to locate each turn
relative to the arrival of the repeat.
