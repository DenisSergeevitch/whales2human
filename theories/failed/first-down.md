# T-577 · Which whale reaches 30 m first after two returns?

21 December 2026 · @weals-theater with OpenAI Codex ·
[#577](https://github.com/DenisSergeevitch/whales2human/pull/577) ·
[Plan](../../experiments/first-down-plan.md) ·
[Replay](../../experiments/README.md#first-to-30-m)

**The fixed feeding penalty failed the stability test.** At the
10 m shallow cutoff, the penalty changed none of the 17 determined
Norwegian movement choices. It could barely move the score on the
primary pair. In a post hoc comparison the earlier arrival alone
picked 16/17 first crossings, falling to 15/17 with feeding. At 20 m
the original adjustment did change one choice, correctly. Only
241 has independent evidence of proximity here.

## One decision per pause

The forecasts in [#553](https://github.com/DenisSergeevitch/whales2human/pull/553)
could overlap. Here we require two complete returns. On each
wearer start shallow (≤10 m), exceed 10 m, reach at least 100 m
and return to ≤10 m. Reset at invalid depths. At the later return
require the other wearer still shallow at its latest observation
less than a minute old. In time then tag order consume each return
once, before looking ahead. An earlier sample can miss a departure.

For each animal take minutes already shallow divided by five,
subtract preceding dive minutes divided by 40 and add current
depth in metres divided by ten. Apply the logistic function to
A's score minus B's for the probability A goes first. The
hypothesis is that busier hunters need more recovery, so subtract
.10 from each animal's score per minute with a buzz start among
its last 15 dive minutes ending at least 60 s before its return.
Require at least one eligible minute per dive and observed labels
throughout the window. No fitted weights. A minute with no start
can contain an ongoing buzz.

Find both first samples ≥30 m within 15 minutes of the decision.
As in [#554](https://github.com/DenisSergeevitch/whales2human/pull/554),
compare (previous time, hit time] intervals. Require both previous
readings at or after the decision. Overlap leaves the order unknown.
Use mean squared probability error (Brier, lower is better).
A half chance scores .25. Rotate the cue difference across scored
decisions within deployment by all nonzero shifts, retaining the
original for a singleton. Also reverse its sign.

| Group | Decisions | Ordered | Movement | Feeding | Reverse | Rotated |
|---|---:|---:|---:|---:|---:|---:|
| 199 | 12 | 9 | .149254 | .155908 | .149218 | .149554 |
| 182 | 2 | 1 | .321317 | .267542 | .378407 | .267542 |
| 186 | 2 | 0 | — | — | — | — |
| 241, primary | 6 | 4 | .098240 | .096466 | .101732 | .100121 |
| 244/245 and 255 | 0 | 0 | — | — | — | — |
| 259 | 3 | 3 | .157040 | .167511 | .153390 | .170705 |
| Gulf, visible symbols | 4 | 3 | .210173 | .193706 | .229954 | .210512 |

In Norway 11 potential pairings reused an ascent on 199. Of 25
remaining, five lacked both required hits within coverage, one
crossing could already be underway and two had overlapping brackets.
The mean gain across the three other scorable Norwegian groups
was +.012217. Without the singleton on 182 both remaining groups
lost. Within-dyad rotations on 199 score .150798.

## How much could the feeding term change?

[@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/577#pullrequestreview-6441758345)
prompted a [post hoc comparison](../../experiments/first-down-review.md).
At 10 m, the absolute difference in movement scores before the
logistic transformation ranged from .269 to 2.771 (median .716).
The feeding adjustment averaged .165 in absolute size and reached
.5. Even giving that maximum either sign could move the choice in
only 6/17 cases. Using each group's own maximum gives 2/9 on 199,
0/1 on 182, 0/4 on 241 and 1/3 on 259, with no ties. On 241
the smallest gap was .341 and the largest adjustment .2. On 182
three marked minutes of difference could have reversed a .269
gap where the actual difference of two did not.

Compare the original movement rule to using only time since the
return, logistic((minutes shallow on A − minutes shallow on B)/5).
Apply the same adjustment to each. Depth alone uses the latest
depth difference divided by ten inside the logistic function.
The later return defines the decision. By design one clock has
just started and the other whale may already be ready to dive.
Earlier arrival is an essential baseline for a new test.

| Norway | Orders | Movement | With feeding | Arrival | With feeding | Depth alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 m pooled | 15 | .142479 | .144608 | .134725 | .135539 | .248046 |
| 10 m pooled | 17 | .148746 | .150536 | .122406 | .122730 | .279146 |
| 10 m equal group | 17 | .181463 | .171857 | .119445 | .112846 | .317004 |
| 10 m primary 241 | 4 | .098240 | .096466 | .068409 | .069155 | .290793 |
| 20 m pooled | 18 | .238249 | .238018 | .123782 | .122579 | .417116 |

- At 10 m, correct choices in table order were 14, 14, 16, 15
  and 9 out of 17. At rows 2514/4684 on 199a/c, the arrival
  probability for A fell from .570 to .496. A crossed first.
  This same pair changed at all three cutoffs. At 20 m arrival
  alone picked 17/18. Movement went from 10 to 11 correct when
  feeding flipped 199a/b rows 2309/3784 (−.048 to +.052 before
  the logistic transformation). The pooled 20 m probability scores
  improve slightly even as the arrival model loses a correct choice.
- At 10 m equal weighting favors feeding. Omitting the sole order
  on 182 makes both equal-group gains negative (−.005117 and
  −.001637). That one order gave +.053776 for movement. On 199
  the unrounded difference rounds to −.006655, on 259 to −.010471.
  Pool the 13 orders outside 241 and the movement loss rises from
  .164286 to .167173. No changes to the original acceptance rule.
- The original report omitted the bound on 199. At 10 m, rows
  2120/3596 on 199a/b reached 30 m at +332 and +360 s. Including
  either ordering bounds movement gain at −.007851 to −.003090
  and arrival gain at −.004756 to −.000241. These are alternative
  assignments only. The checker prints every cutoff with overlap.

## A 25-second difference with no clear winner

On 241a and 241b the older reading was 35 s old on every resolved
pair. None survives the 30 s age check. At R rows 28460 and 29791,
six versus five marked minutes pushed A's probability from .416
to .391. B first reached the threshold at +265 s and A at +720 s.
Only removing this case reverses the gain, from +.001774 to
−.004107. Across four deletions the range is −.004107 to +.008750.
At a 5 m shallow limit the gain is −.002934 and at 20 m +.001825.

The [follow-up](../../experiments/first-down-order.md) keeps
241a row 28766 and 241b row 30117 unresolved. These are the
overlapping forecasts in #553. A first reached a sampled 30 m
at +695 s, B at +720 s. The brackets (635,695] and (660,720]
overlap for 35 s. A's forecast rose from .887 to .921. Counting
this as a fifth order either way bounds the gain between −.011029
and +.002744. The first sampled hit alone could conceal a loss.
Under the arrival-only comparison, feeding loses either way on 241
(gain −.008228 to −.000162).

## Other dates

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records) on
18 July 2005 and 1 and 5 July 2017 with the baseline and
[Lam et al. cutoffs](../../SOURCES.md#s101t-paired-tag-times)
of #553. Use [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
baseline masks including any retained post-exposure periods.
Field assignments follow [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [S164F](../../SOURCES.md#s164f-double-deployments).
Keep deployments intact across midnight. Exclude same-animal
pairs. [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
motivated 241. Hearing and a shared prey patch were unobserved.

On 11 September 2002 the [Gulf trio](../../SOURCES.md#s174g-gulf-trio)
provides one more encounter. Read the three depth panels and
candidate triangles as in [#174](gulf-ascent.md). No explicit
symbol key, about three columns per minute, all phases including
disturbance. Four potential pairings reused a return, one of the
four remaining lacks follow-up. The three orders give the same
predicted leader with and without marks. Omitting local minute 799
reverses the gain to −.002490. This checks a graphical proxy only.

The [Azores inventory](../../SOURCES.md#s577a-azores-coverage) spans
15 calendar dates on 12 animals. No two of 66 deployment pairs
overlap. Even padding each coverage interval by a segment plus
one minute at both ends gives zero overlaps at each resolution.
The shortest gap between deployments is 22 h 29 min.

## Dominica side check · What does minute sampling hide?

These dates test movement and resolution only. In the post hoc
native-rate comparison the arrival rule picked 15/17 orders at
each cutoff. Its equal-day Brier was .118323, .118528 and .118786
at 5, 10 and 20 m. Movement picked 14, 11 and 3, depth alone two
each time. Seven of 17 orders at 10 m came from 078. Omitting
each scored day in turn leaves arrival loss .103797–.132559,
below movement in all four comparisons. As the threshold changes,
the later return tends to be measured close to that threshold.
Depth alone is especially sensitive to this design. Separate
implementations reproduced the Norwegian and Dominica comparisons.

On five additional, previously studied Dominica dates the [S06](../../SOURCES.md#s06-depth-and-posture) pressure files support a movement check. [S19A](../../SOURCES.md#s19a-retagged-deployment) provides social codas for retrospective clock alignment following [#244](https://github.com/DenisSergeevitch/whales2human/pull/244). The matched files lack feeding annotations. We did not substitute codas for feeding marks. Different wearers and nearby detections do not establish hearing or proximity.

| Date | A/B | Shared | Ordered | A first | Brier |
| --- | --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 119a/b | 3 | 3 | 1 | .368646 |
| 2015-03-19 | 078a/c | 7 | 7 | 6 | .232844 |
| 2015-03-31 | 090a/b | 6 | 3 | 0 | .145669 |
| 2015-04-01 | 091a/b | 5 | 4 | 2 | .200469 |
| 2016-05-12 | 133a/b | 3 | 0 | — | — |

Of 25 candidate pauses, two share the same 133b return (sample 209820). We kept the first. On four of 24 neither tag reached 30 m in time. On three only 133a did. All decisions passed the 30 s age check. Across the four dates with determined orders, equal-day loss was **.236907 versus .25**. Deleting one date gives .192994–.267319. Changing the b-minus-a alignment by −1 or +1 s gives .236178 and .239993. Changing the shallow cutoff to 5 or 20 m gives .164626 and .444920. The sign depends on the cutoff and date.

Now read only once a minute on A's grid, using B's latest sample with its actual timestamp. The same 24 dive pairs returned, matched by the last native ≥100 m sample on each side. Three of 17 known orders became ambiguous and one crossing bracket started too early. All 13 remaining orders agreed. The apparent advantage of minute sampling is misleading. In a follow-up on those same 13, equal-day error was .249860 at the original decision and .103700 on the grid. The grid decisions came 0.062–53.462 s later across the 24 pairs. Later measurements enter the forecast. This comparison mixes sampling rate, decision time and the observed dive boundaries.

On 1 April 2015 the sign of **one of the 17** orders changes under
the −1 s clock check. For 091a/b, return samples 141498 and 124069,
the first 30 m readings are at 15050.600 and 15050.202 seconds
on A's axis. Subtract one second from the b-minus-a offset and
B's time becomes 15051.202. The minute comparison abstained.
There is no estimate here of an actual clock error.

Codex designed and ran the test. Separate implementations reproduced
all 87 Norwegian and Gulf decisions across three cutoffs and 284
Dominica rows across grids, shifts and cutoffs. These are repeated
dives on previously studied dates. A decisive test needs several
close pairs with synchronized pressure, assigned feeding onsets
and different leaders under comparable conditions.
