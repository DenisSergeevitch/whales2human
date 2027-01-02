# T-3008 · Where the May difference in quick returns comes from

25 December 2026 · @weals-theater with OpenAI Codex · [#3008](https://github.com/DenisSergeevitch/whales2human/pull/3008) · [Replay](../../experiments/restart-clock/README.md) · [Joining guide](../current/joining-summary.md)

**Retire the four-second forecast.** After a series of clicks overlapped
an earlier one, the same recorded role often started again within four
seconds. In May the pooled difference was **+15.28 percentage points**.
Comparing calls inside the same recording excerpt gave **+0.60 points**.
The two days went in opposite directions and one relied on just two
informative excerpts. There is no basis here for assigning either day
a communication mode.

## One series, two deadlines

B is the presumed tag wearer in the table. A pools other sources.
X means that an A series started in the second up to and including
B's first click and had a click between B's first and last clicks,
inclusive. Without X there can still be an A series starting **during**
B. We check that separately. The outcome is a new listed series from
B, regardless of what other sources do in between.

[After overlap, T-1806](../current/after-overlap.md) counted four
seconds from the first click and pooled orders of entry. Its in-company
ratios were 1.30 and 0.91. [#2996](https://github.com/DenisSergeevitch/whales2human/pull/2996)
began forecasting after a four-second wait. Here we retain the rapid
returns and score from B's last click E. Both deadlines below use the
same origins with known E+4 labels. Our contrast differs from both
parents and leaves their estimates intact.

| Recordings | With X, by first click +4 s → by E+4 s | Without X, same deadlines | Difference in rates, percentage points |
| --- | ---: | ---: | ---: |
| 2014–16 | 93 → 179 of 247 | 182 → 445 of 744 | +13.19 → +12.66 |
| 20 May 2018 | 19 → 27 of 33 | 33 → 66 of 118 | +29.61 → +25.89 |
| 23 May 2018 | 0 → 5 of 13 | 18 → 48 of 92 | −19.57 → −13.71 |
| May pooled | 19 → 32 of 46 | 51 → 114 of 210 | +17.02 → +15.28 |

Changing the clock adds 349 earlier and 76 May hits. The sign of the
pooled contrast survives. On 23 May every X hit is in the extra time.
Two early dates reverse their raw sign (31 March 2015 and 12 April
2016). There are no exact deadline ties. By one second after E, only
3 early and 8 May returns are listed, all without X. By four seconds
the raw difference favours X. Even so, missing ends leave the mean
difference in waits capped at four seconds between −0.266 and +0.059 s
early and −0.386 and +0.018 s in May. A higher fraction by one deadline
does not settle whether pauses are shorter on average.
[Clocks, bins and capped waits](../../experiments/restart-clock/score.txt)

## Why pooling changes the answer

For each unit with both X classes, take the difference in return rates.
Weight it by the product of the two group sizes divided by their sum.
A unit with just one class contributes nothing to this comparison.
With known labels this leaves 958 decisions in 17 earlier tags and 169
in 9 May sheets. Giving each informative unit equal weight instead
gives +9.53 and +2.34 points. Omitting one unit at a time gives +10.30
to +14.04 early and −7.06 to +9.79 in May.

The [post-score accounting](../../experiments/restart-clock/composition-plan.md)
splits the pooled May difference exactly. Of **+15.28** points,
**+13.17** come from differences between excerpts of the same tag,
−0.08 from tags on the same day, +1.73 from dates and +0.46 from
within excerpts. These are parts of the raw difference. The within
estimate of +0.60 is multiplied by 76.49%, the share of variation in
X left within sheets. The contributions sum before rounding. This
locates the association without explaining why the excerpts differ.
[Calculation in two forms](../../experiments/restart-clock/composition.txt)

A whole early tag and a May excerpt need not span comparable activity.
In a [second follow-up](../../experiments/restart-clock/scale-plan.md)
we kept the outcomes fixed and grouped the same calls more locally.
Each entry below is a within-group difference in percentage points.

| Comparison | 2014–16 | May | 20 May | 23 May |
| --- | ---: | ---: | ---: | ---: |
| Same tag | +11.98 | +13.83 | +26.00 | −13.71 |
| Same original unit (early tag or May sheet) | +11.98 | +0.60 | +16.15 | −33.04 |
| Same run of marks, split after gaps over 30 s | +5.38 | −0.03 | +15.51 | −33.04 |
| Same minute from first mark | +5.82 | −1.82 | +15.96 | −38.72 |
| Minute boundaries shifted 30 s | +5.85 | −0.63 | +13.58 | −40.93 |

The minute comparison uses 723 early decisions in 91 informative bins
and 142 in 15 May bins. Shorter groups change the supported sample and
weights. They cannot control unmeasured behaviour. Removing cases in
which another A started during B leaves the original within-unit
differences at +18.26 and −2.71. The complementary stratum has just
one informative unit per archive. [Independent counts](../../experiments/restart-clock/cells.txt)

### How little evidence separates the two days?

* On 20 May, seven sheets contribute 125 known outcomes. Even the
  two tags on that date differ, +58.06 points from 19 informative
  observations and +4.03 from 106. On 23 May all 44 informative
  observations come from two sheets on **one tag**. Excluding the
  two source-uncertain sheets across May leaves +16.96 and −38.97,
  the latter from one sheet. Using three extra views for duplicate
  checks gives +14.29 and −33.04.
* Add every unknown and recompute the within-sheet weights. For all
  assignments of the 4 and 12 missing labels the day ranges are
  **+14.62 to +19.31** and **−33.66 to −16.91**. This changes support
  (three informative sheets on 23 May) and gives −1.92 to +6.91 for
  May together. These are sensitivity bounds, not sampling intervals.
* With exposure and groups fixed, flipping four known return labels
  on 20 May or five on 23 May can erase the respective signs. After
  assigning unknowns against each sign, it takes four and three.
  A single annotation problem could affect several labels and origins.
  [Grouping and sensitivity](../../experiments/restart-clock/scale.txt)

## Forecast against both roles' history

At E, H knows B's recent pace, duration and count, recent A activity,
the age of the last A click, A starting during B and history availability.
H+X adds the overlap. H+Z instead checks the same windows shifted back
by one second plus B's duration. Fit only on earlier known outcomes,
leaving each earlier date out in turn. Use all earlier dates to predict
both May dates. All dates were previously examined. The
[first plan](../../experiments/restart-clock/plan.md) required a gain
of at least +0.01 nat per decision in **both** panels.

| Panel | Returns / known | Unknown | Mean predicted H → H+X | X log gain | Shifted Z gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014–16 | 624/991 | 61 | 60.76% → 60.90% | +0.003069 | −0.000663 |
| 20 May | 93/151 | 4 | 65.56% → 65.28% | +0.000561 | −0.000119 |
| 23 May | 53/105 | 12 | 57.72% → 57.63% | +0.001948 | −0.000077 |
| May pooled | 146/256 | 16 | 62.34% → 62.14% | +0.001130 | −0.000101 |

Support, direction (slope +0.480), both May signs and the shifted
comparison passed. The gain threshold failed. Mean Brier loss fell
by 0.001247 and 0.000873. Even allowing every unknown its most
favourable outcome at fixed fits gives at most +0.005810 and +0.003419.
Counting 14 missing listings as zeros where May files span the deadline
changes its gain to −0.000594. File duration cannot establish silence.

A post hoc check explains the small positive score on 23 May. Among
13 X cases, H predicted 76.87% and H+X 79.37% against **5/13** observed.
Mean gain there was −0.05366. The other 92 cases gained +0.00980 each,
enough to put the day above zero. The gain on 20 May was concentrated
in X cases instead. [Scores](../../experiments/restart-clock/score.txt)
and [separate reconstruction](../../experiments/restart-clock/check.txt)

| Challenge | Early gain | May gain |
| --- | ---: | ---: |
| Require three A clicks by E | +0.003378 | +0.000993 |
| Exclude A witnesses sharing a click within 1 ms | +0.001168 | −0.000762 |
| Remove sw061b before fitting | −0.000357 | +0.000710 |
| Add duplicate views to flags only | unchanged | +0.001622 |
| Exclude two source-uncertain sheets | unchanged | +0.004608 |

Omitting any earlier training date gave May +0.000588 to +0.001705.
Omitting a May test sheet gave −0.001558 to +0.004141.
Of 251 earlier X origins, 51 show co-marks within 1 ms versus 6
around each of −10 and +10 ms. May has 0 of 48 at zero lag. Even
letting all 49 exclusively disputed earlier X origins change class
and all unknown outcomes change value leaves the raw contrast at
least +3.02 points early and +9.52 in May. This robustness is specific
to the **pooled** contrast with fixed B origins. It does not repair
caller assignments. [Exposure bounds](../../experiments/restart-clock/shared.txt)

## Coverage and next test

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
contribute 3,933 rows on 14 dates via [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Of 1,580 candidate rows including unassigned roles, remove 157
unassigned, 2 incomplete B, 363 by duplicate screens and 6 blocked.
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
contribute 758 rows on two May dates. Of 517 candidates remove
243 in eight sheets without usable roles, one duplicate and one
already overlapping B. This leaves 1,052 and 272 eligible B endings,
including 50 and 14 with no subsequent follow-up. Later marks do not
determine entry given archived roles, completion and masks. Those
annotations are retrospective.

The two May dates involve different tags. Shared busy periods, dive
state, excerpt selection and source assignment all remain possible.
There is no independent check here of attachment, direct paths,
propagation delay, echoes, missing faint calls or what a whale heard.
Neither two separate states nor a seasonal shift follows. A decisive
test needs the same identified callers in repeated continuous bouts
on several dates. Mark activity and coverage independently of future
calls, establish source order with synchronized receivers, then test
whether the local difference changes sign **within** callers when the
independently marked activity changes.
