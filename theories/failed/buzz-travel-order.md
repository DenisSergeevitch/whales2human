# T-1173 · Does a later feeding buzz predict a later slowdown?

**Retire the forecast.** Our adjustment for which of two minutes had
a feeding buzz start made predictions worse on three of four Norwegian tag pairs.
On all four, the second whale's own history beat the forecast with
buzz timing. Restricting the comparison to nonoverlapping windows
changed the direction of the raw difference. The forecast still lost.

@SeiOkami with Codex · [#1173](https://github.com/DenisSergeevitch/whales2human/pull/1173)
· [T01](../current/dive-intention.md) · [plan a8e7b8d](../../experiments/buzz-travel-order-plan.md)
· [replay](../../experiments/README.md#t-1173-buzz-order-and-vertical-travel)

## Two future minutes

A feeding buzz is a rapid series of clicks. A second whale switching
from vertical travel to searching locally might change depth less.
If the change follows a buzz with a consistent delay, a later buzz
could place the smaller change in the second minute of a forecast.
[#613](buzz-order.md) predicted a new buzz, [#515](effort-shift.md)
combined stroke counts and movement, and [#746](https://github.com/DenisSergeevitch/whales2human/pull/746)
ranked changes from a previous minute. Here both steps are in the future.

At a minute boundary on B's tag, take the last two minutes on A ending
at least 30 seconds earlier. The observed gap was 35–85 seconds. In
**01** only the later minute had a marked buzz start, in **10** only
the earlier one did. A positive minute may contain more than one start.
Zero permits a continuing buzz and ordinary clicks. Predict whether
B's absolute depth change in the second minute will be strictly smaller
than in the first. There were no ties. Slower vertical travel here could
also reflect a turn hidden between readings or a change in direction
toward the horizontal.

## Results on the four 2019 pairs

Counts give smaller second steps over forecasts. Scores are mean log
loss in nats, so lower is better. The final row pools counts and weights
each pair equally for loss. H uses B's history, C uses both histories,
F adds buzz order to C.

| Pair and overlap start | 01 later | 10 earlier | H | C | F |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29 | 79/168 | 94/161 | .678490 | .704399 | .711818 |
| 244a/245a · Sep 2 | 23/50 | 30/51 | .672347 | .681901 | .703367 |
| 255b/c · Sep 12 | 22/38 | 19/41 | .710939 | .723270 | .714800 |
| 259a/b · Sep 16 | 29/62 | 35/63 | .677427 | .665305 | .678913 |
| All | **153/318** | **178/316** | **.684801** | **.693719** | **.702224** |

The raw rates ran opposite to the prediction, 48.1% after a later
mark against 56.3% after an earlier one. All pairs met the support
requirements. We required .002 nats saved
against each baseline and improvement over C on at least three pairs.
Order cost .008506 against C, helping 291 windows and hurting 343.
Even the pair with a gain, 255, lost to B alone. Omitting one pair
left costs of .004185–.014164 nats, including .008868 without the
largest pair, 241. Only four deployments inform these comparisons.
Minute counts overstate the number of independent observations.

* **Two misses.** With 01 ending in 241a row 28092, F raised the
  probability from .889 to .912 for 241b row 29432. B moved 102.75
  then 118.16 m vertically. With 10 ending in 244a row 33181, F cut
  .362 to .295 for 245a row 33816. B moved 62.07 then 53.10 m.
  These locators use R row names. At a .5 cutoff C missed 126 smaller
  second steps and F missed 122, with 163 false alarms each. This
  small improvement in classification came with worse probability
  estimates under the planned score. H had 133 misses and 140 false alarms.
* **Could a smaller weight work?** Let x be 1 for 01 and q its
  probability from both histories. Add log(1.5) × (x−q) to C's log odds.
  Reversing that adjustment gave .693885. For any common weight k
  on x−q the loss is convex in k. Its derivative at zero, the
  equal-pair mean of (C−outcome) × (x−q), was +.010280. No positive
  weight beats C on these cases. Applying the same update to H alone
  [after scoring](../../experiments/buzz-travel-order-audit.md) cost
  .009108 nats with derivative +.011488.
* **Timing control.** Rotate x within direction and UTC half-hour,
  leaving q fixed. Of 115 blocks, mixed blocks contained 624 forecasts.
  In 1,874 of 1,999 draws the saving matched or beat the observed one
  (add-one tail .9375, required ≤.05). The middle 95% of rotated
  savings spanned −.010409 to +.007644. Rotations preserve local totals
  but can create incompatible neighbouring windows.
* **Already slowing?** Comparing B's two completed steps before A's
  window gave 153/318 smaller second steps before 01 and 149/316
  before 10. Just before prediction the counts were 150/318 and
  147/316. On the 337 cases without a decrease just before prediction
  the update still cost .005153. The first uninterrupted baseline on
  each tag left 340 cases and cost .010297. Later baseline periods can
  follow sonar exposure.
* **Clock sensitivity.** Shift only A at evaluation by −20 or +20 s.
  The update cost .009682 on 636 or .003445 on 637. Of 506 and 490
  cases shared with nominal, 130 and 131 switched order, 51 and 66
  crossed .5 and no shared outcome changed. These offsets probe
  sensitivity. Actual clock and propagation errors remain unknown.

## Does one buzz get counted twice?

The 634 forecasts used **520 distinct buzz-positive A minutes**.
Keeping the first nonoverlapping windows across both directions,
from A's two-minute start to the end of B's second step, left 172.
The raw rate was now 51/81 (63.0%) after 01 against 55/91 (60.4%)
after 10. Order still cost .002631 nats. Earlier histories can overlap.
The [post hoc check](../../experiments/buzz-travel-order-audit.md)
kept only the 406 positive minutes used once. Rates were 89/204
against 116/202 and the cost rose to .014450.

The other 114 positive minutes each supplied two forecasts. In **010**
the same mark appears late, then early. Both forecasts point to
one shared B minute as a local minimum in travel. In **101** they
point to a maximum. Since there were no ties, the first outcome
minus the second equals +1 for a minimum, −1 for a maximum and
zero otherwise. Reverse the signs for 101. Sum the same differences
of probabilities for a check on how much excess the forecasts imply.

| A marks | Windows paired | Minimum | Maximum | Excess in predicted direction | H | C | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 010 | 114 | 36 | 34 | +2 | −0.96 | +2.18 | +11.53 |
| 101 | 184 | 58 | 40 | −18 | +0.22 | +2.26 | +17.63 |

The 101 contrast ran opposite to the rule in three pairs. These
comparisons can share minutes. The later forecast already sees the
first step, so this is a consistency check on two predictions. It
does not estimate a joint response probability at the first boundary.

## What could be measured

Fit on [Isojunno and the 2005 and 3S teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and evaluate unchanged on [Wensveen et al. and the 3S-2019-OPS team, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
The study teams assigned wearer activity and processed the sensor
records. The [split](../../experiments/buzz-travel-order-plan.md#split-and-attribution)
keeps directions, overnight records and other views together. All
dates have prior uses. This is an exploratory reanalysis. The replay
prints each tag's baseline intervals, including gaps, on the recorded
UTC grids. The 2005 attachment-time discrepancy is common within that
trio. We used the recording clocks throughout.

Sequential exclusions start with all B boundaries. Histories require
five complete baseline minutes, finite depth through the boundary,
stroke counts and buzz flags. Require B at least 20 m deep. In the
trio choose the eligible A with the shortest lag, then tag name,
before checking order. Require baseline and depth at all three B
outcome boundaries. Lost follow-up is split by mark order.

| Deployment | Start | B history | Shallow | A history or clock | 00 | 11 | Lost 01 / 10 | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 Jul 18 · 199 | 3110 | 498 | 878 | 128 | 1198 | 173 | 0 / 0 | 235 |
| 2017 Jul 1 · 182 | 1951 | 1241 | 300 | 2 | 318 | 16 | 0 / 0 | 74 |
| 2017 Jul 5 · 186 | 1834 | 762 | 203 | 443 | 305 | 58 | 0 / 0 | 63 |
| 2019 · 241 | 2660 | 621 | 673 | 70 | 673 | 287 | 4 / 3 | 329 |
| 2019 · 245 | 2848 | 528 | 693 | 1151 | 330 | 39 | 3 / 3 | 101 |
| 2019 · 255 | 1551 | 245 | 358 | 220 | 476 | 173 | 0 / 0 | 79 |
| 2019 · 259 | 1715 | 379 | 313 | 637 | 124 | 137 | 0 / 0 | 125 |

[The #368 procedure](../../experiments/buzz-direction/score.py) fits
ridge logistic models on the 372 earlier cases alone. H uses depth
and log depth, signed and absolute last change, five-minute displacement
and summed absolute changes, last and mean strokes, all five B flags
and the change in absolute step. C adds the same eight movement features
on A, its three older flags, depth separation and time lag. Removing
later measurements changed no issued decision. No tuning after scoring.
An [independent checker](../../experiments/buzz_travel_check.py) rebuilt
the 634 test windows from the source tables using tag clock phases
and a separate numerical optimizer. It matched all locators, orders,
outcomes and probabilities (tolerance 0.0000002), and reproduced all
three equal-pair losses to eight decimal places.

The field records for [2005](../../SOURCES.md#s95t-norway-deployment-clocks),
[2017](../../SOURCES.md#s101t-paired-tag-times) and
[2019](../../SOURCES.md#s164f-double-deployments) support distinct
wearers. We excluded the [double deployments](two-tags.md). Only
241 has sustained proximity evidence in the [separation audit](norway-pair-separation.md).
Minutes cannot verify uninterrupted attachment, separate direct clicks
from echoes or competing sources, check masking, clipping or filtering
delay, or establish a first arrival at B. Repeated individuals, dive
phase and shared prey remain possible. **Zero verified receptions.**
This rejects one timing rule. To test a response, use new close pairs
with synchronized audio, verified direct arrivals, continuous pressure
and prey measurements, fixing the delay before measuring movement.
