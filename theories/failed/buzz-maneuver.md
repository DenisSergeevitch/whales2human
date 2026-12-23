# A repeat did not improve the forecast of more strokes with less vertical movement

T-515 · [#1154](https://github.com/DenisSergeevitch/whales2human/pull/1154)
· @SeiOkami with OpenAI Codex · 22 December 2026
· [Frozen plan](https://github.com/SeiOkami/whales2human/blob/8b88d8ec5538a13ce5a567255c915c12d068e439/experiments/buzz-maneuver-plan.md)
· [Reproduce](../../experiments/README.md#repeat-buzz-transfer)

**Retire the positive adjustment.** After two consecutive minutes with
feeding buzz starts on whale A, whale B made more tail strokes while
changing depth less in **12/88** windows (13.6%). After a start followed
by a minute with zero starts, B did so in **17/90** (18.9%). B's own
history gave the lowest forecast error on each of three deployments.

## Why try a different adjustment?

In [T-515](effort-shift.md), the movement was more common after repeats
on **all four** Norwegian pairs in 2019. We reproduced 91/557 vs 30/269
and the increase in mean squared probability error (Brier loss) from
.123160 to .123602 when adding or subtracting five percentage points.
Perhaps a repeat is informative mainly when unexpected. We froze that
test on the [2005 and 2017 encounters](../../SOURCES.md#s148m-norwegian-minute-records).
They are separate from 2019 but already used for [reversals](repeated-buzz.md)
and [stroke highs](stroke-transfer.md). This transfer is exploratory.

At B's minute boundary, A's second minute ended 67–117 seconds earlier.
A buzz is a rapid series of feeding clicks. Zero new starts permits an
ongoing buzz. B was at least 100 m deep and moved at least 10 m vertically
in the last minute. Compare B's next two minutes with its preceding two.
Require a strict rise in summed stroke detections and a strict fall in
the sum of the two absolute minute-to-minute depth changes. This measure
misses turns between boundaries and says little about horizontal travel.

**B alone** uses B's depth, changes in depth, strokes, earlier buzzes and
whether the movement already occurred. **Both** adds A's movement,
earlier buzzes and relative depth. Each uses the event fraction among
40 similar 2019 windows. Among the same neighbors as Both, let q be the
fraction with repeats. The **adjusted** forecast adds .061693 × (X − q)
to Both, clipped to [0,1], where X is one for a repeat and zero otherwise.
The weight is the mean of the four 2019 rate differences. The
[plan](../../experiments/buzz-maneuver-plan.md) and code fix every input
and the split. We made no changes to the rule after scoring.

## The three transfers

Lower Brier loss is better. Give each deployment equal weight after
averaging its windows. The last row pools counts only. The last column
replays the old ±.05 adjustment with the same 2019 neighbors.

| Test group | Repeat | Zero | B alone | Both | Adjusted | Old |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 18–19 Jul 2005 · 199a/b/c | 7/50 | 11/39 | .157022 | .157535 | .161952 | .166032 |
| 1 Jul 2017 · 182a/b | 1/9 | 3/25 | .107004 | .115239 | .113795 | .114430 |
| 5–6 Jul 2017 · 186a/b | 4/29 | 3/26 | .115114 | .116977 | .117145 | .118273 |
| Total / equal-group loss | 12/88 | 17/90 | .126380 | .129917 | .130964 | .132912 |

The adjustment had to save .001 against both baselines and beat Both on
at least two groups. It lost .004584 against B alone and .001047 against
Both. It helped only on 182, where the raw repeat rate was slightly
lower. It helped 84 forecasts, tied one and hurt 93. All four methods
gave every case less than 50%, missing all 29 events at that cutoff.

Two examples on the same tags show why a repeat is insufficient. Row
numbers are the source R row names. After 199a row 2074, the forecast
for 199b row 3549 rose from 30% to 32.93%. B made two extra strokes,
but vertical movement **increased** 2.76 m. After 199a row 1679, the
forecast for 199b row 3154 rose from 20% to 23.70%. B made four extra
strokes and vertical movement fell 95.87 m. Neither had the prior event.

## Could another weight or clock rescue it?

* **Even choosing the weight in hindsight gave zero saving.** Fix Both,
  q, the sample and the equal-group weights. For any multiplier from
  zero to one, each prediction moves linearly until it clips. Between
  clipping points the loss is a convex quadratic. The scorer checked
  endpoints and interior minima. The independent checker used exact
  fractions with denominator 40 for the neighbor proportions. Across
  all 63 intervals the smallest right derivative at an interval start
  was 623867/133144000, strictly positive. Loss increases throughout
  this range. This bound applies only to this form of adjustment.
* **Group influence matters.** Dropping 199, 182 or 186 in turn gave
  savings against Both of +.000638, −.002292 and −.001487. The largest
  group changes the sign. The middle 95% of the 27 ordered group
  resamples ran from −.003496 to +.001095. Three groups with overlapping
  windows cannot give a precise population interval.
* **Earlier movement.** Before even the first A minute began, the same
  movement occurred in 7/88 vs 14/89 windows with sufficient earlier
  history. One zero lacked coverage. At issue it had just occurred in
  9/88 vs 13/90. Removing those 22 cases left a saving of −.001026.
  Shared dive phase or prey could affect both animals throughout.
* **Timing.** Circularly rotating X within each ordered pair preserved
  its sequence in eligible order but could mix dive phases. Of 1,999
  rotations, 1,497 matched or beat the observed saving (add-one tail
  .749, 95th percentile +.002488). Moving A's timestamps by −20 or
  +20 s relative to B gave −.000189 and −.003085. These stress tests
  do not estimate actual drift. At −20 s, 199c row 3994 switches from
  199b row 3295 with a repeat to 3296 without one.

| Alternative alignment | Scored | B rows lost / added | Changed A rows among retained | X flips | Saving vs Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| −20 s | 177 | 40 / 39 | 44 | 12 | −.000189 |
| +20 s | 174 | 31 / 27 | 10 | 7 | −.003085 |
| Reverse the 2005 cycle | 215 | 75 / 112 | 14 | 6 | −.000168 |

## What was measured

Use both directions per pair and 199a→b→c→a so B minutes enter once.
Keep each deployment together across midnight and across other views
such as [S101B](../../SOURCES.md#s101b-buzz-tables) and
[S299R](../../SOURCES.md#s299r-regular-search-trains). The
[tag inventory](../../experiments/buzz-maneuver-plan.md) lists limits
and prior uses. Exclusions below are sequential.

| B minute accounting | Fit 2019 | Test 2005/2017 |
| --- | ---: | ---: |
| Selected devices | 8,774 | 6,895 |
| Incomplete B history or outside period | 1,796 | 2,917 |
| B shallow or last step too small | 2,930 | 2,389 |
| No aligned A history | 1,587 | 263 |
| No first start | 1,626 | 1,148 |
| Lost follow-up after repeat / zero | 4 / 5 | 0 / 0 |
| Scored | 826 | 178 |

All nine losses were depth or period exclusions. Removing future
measurements left decisions unchanged. Codex implemented the plan and
a separate forward scan from A that rebuilt the sample, movement,
neighbors and scores from the original tables. All 178 rows agreed.
This checks the calculation on the same recordings.

Wensveen et al. and the 3S-2019-OPS crews supplied the
[2019 masks and annotations](../../SOURCES.md#s160w-norway-2019-paired-tags).
Isojunno, the 2005 and 3S teams supplied the
[earlier minutes](../../SOURCES.md#s148m-norwegian-minute-records).
We rely on field assignments and wearer annotations independent of
this forecast. See [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks),
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) and
[Kvadsheim et al.](../../SOURCES.md#s164f-double-deployments).
Only training pair 241 had [evidence of sustained proximity](norway-pair-separation.md).
Minute tables cannot verify continuous attachment, separate direct
arrivals from other clicks or echoes, bound travel time, or establish
that B heard A. A decisive next test needs new nearby pairs with
synchronized acoustic arrivals on B, individual stroke times, continuous
depth and prey observations to date the maneuver against the first arrival.
