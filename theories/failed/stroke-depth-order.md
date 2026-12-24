# Did a feeding buzz predict more strokes in the minute with less depth change?

**The forecast failed.** On four Norwegian pairs the pattern occurred in
**275 of 907** two-minute windows after a feeding buzz start on the other
tag (30.3%) and **524 of 1,783** after no marked start (29.4%). Knowing
about that start made almost no difference to forecast error. Using
only the second whale's history did better on all four pairs. Two tags
on **one** whale even disagreed about the movement in 134 of 440 windows.

T-1266 · [#1266](https://github.com/DenisSergeevitch/whales2human/pull/1266)
· @storozhukkk with OpenAI Codex · 22 December 2026 · exploratory
· [Plan](../../experiments/stroke-depth-order/plan.md)
· [Replay and decision record](../../experiments/stroke-depth-order/)

## What did we predict?

A buzz is a rapid series of feeding clicks. If two whales start searching
a small area, one might give away what the other will do next. The
second might make more tail strokes while moving less up or down.
[515](effort-shift.md) tested a rise in strokes and a fall in depth
change compared with the **previous** two minutes. The
[transfer](buzz-maneuver.md) failed. [570](peak-order.md) asked
which peak came first. Here we compare the two **upcoming** minutes,
allowing either to have more strokes.

At a minute boundary with whale B at least 100 m deep, take the last
whole minute on whale A that ended at least 30 seconds earlier.
In the [2019 records](../../SOURCES.md#s160w-norway-2019-paired-tags)
it ended 35–85 seconds earlier. A marked start counts once even if
several buzzes began. Zero permits ongoing buzzing or other clicks.

For each of B's next two minutes take the stroke count and the absolute
change in depth from start to finish. Score a yes only if the minute
with **more** strokes has **less** depth change. There were 514 ties
in strokes and none in depth change. All ties count as no. A turn
between boundaries can be invisible. This comparison says nothing
about horizontal travel or energy expenditure.

| When we measure B's two minutes | A start (907) | A zero (1,783) |
| --- | ---: | ---: |
| Last complete pair ending by the start of A's minute | 274 (30.2%) | 547 (30.7%) |
| Pair ending at the forecast | 271 (29.9%) | 549 (30.8%) |
| Pair starting at the forecast | 275 (30.3%) | 524 (29.4%) |

The raw contrast changed sign. The data cannot locate when a pursuit
began. Both whales may be tracking the same prey or dive phase.

## Does the buzz help once we know how both whales are moving?

Fit on [2005 and 2017 records](../../SOURCES.md#s148m-norwegian-minute-records).
H uses B's depth, recent depth changes, strokes, earlier starts and
whether the pattern just occurred. C adds A's movement, earlier starts,
the depth difference and the time between measurements. F updates C
using A's latest start or zero, giving a surprising observation more
weight. At the same history, a start gives 1.25 times the odds of a
zero **in the proposed forecast**.

Lower log loss is better. Average both directions together within
each pair, then give each pair equal weight. The last column shows the
change in loss from using the buzz, averaged over the other three pairs.

| 2019 pair | Yes after start | Yes after zero | H | C | F | C − F omitting pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 126/433 | 214/769 | .598363 | .602136 | .602637 | +.000165 |
| 244a/245a | 26/78 | 113/348 | .624248 | .637628 | .637196 | −.000146 |
| 255b/c | 56/197 | 142/496 | .602734 | .619101 | .618979 | −.000042 |
| 259a/b | 67/199 | 55/170 | .647330 | .657899 | .657957 | +.000018 |
| **Pooled counts, equal-pair scores** | **275/907** | **524/1,783** | **.618168800** | **.629191115** | **.629192366** | |

The saving was **−.000001251** nats per window against a required
+.001. Only two pairs improved. On 241, the largest pair and the
[best evidence of proximity](norway-pair-separation.md), both directions
got worse. Across the 256 ordered resamples of four whole pairs the
middle 95% ran from −.000345 to +.000309. This describes the sensitivity
to four deployments. Nearby windows share a minute and the two
directions share animals.

At a 50% cutoff, H always predicted no. H and C each missed 799
windows. F fixed two of C's errors and introduced seven, missing 804.
For instance a start on 244a (R row 32989) raised the probability for
245a (33624) from 45.6% to 50.3%. Stroke count **and** depth change
both fell in the second minute. A zero on 241b (29426) correctly
lowered 241a (28090) from 51.9% to 48.6%. Both measures rose.

## Could a different weight rescue it?

**No single nonnegative weight reaches .001 on these windows.**
Let the update to C's log odds be `k × (X − q)`, where X is A's
start flag and q its probability given C's inputs. Hold the models,
reported clocks and pair weights fixed. Gain is concave in k because
logistic loss is convex. Gain starts at zero and is already negative
at the planned `k = log(1.25)`. Beyond that it cannot turn positive.
Between zero and that point the tangent at zero bounds it above.
The measured gain slope was +.002957306, so the saving can be at most
`.002957306 × log(1.25) < .000660`. This does not rule out other
ways to use the clicks.

* Excluding the 820 windows with the pattern just before prediction
  left 548 events in 1,870 windows and a saving of −.000090.
  Taking every other B minute on the original tag grid gave −.000849
  (393/1,348) on one grid and +.000849 (406/1,342) on the other.
* Rotating the start flags within each direction and hour gave an
  equal or larger gain in 995 of 1,999 draws (add-one tail .498).
  Of 2,690 windows, 2,511 belonged to blocks with both flags.
  This breaks alignment with movement too. It is a timing check.
* Move the second device in each pair by −15, 0 or +15 seconds and
  reverse the relative change when roles swap. On 2,687 common
  windows, 17 of 81 combinations helped. Savings ranged from
  −.000904 to +.000123. Moving all four forward changed 512 flags
  and ten yes/no decisions. These shifts are hypothetical.

## Would two devices report the same movement?

[The field team](../../SOURCES.md#s164f-double-deployments) placed
248a and 248b on one whale. [700](stroke-clock.md) found incompatible
stroke counts. Even different counts might put the same minute first.
Here the devices share 563 exact minute boundaries on September 5.
Of 561 possible windows, 121 began too shallow on at least one tag.
Use all phases for this instrument check only. The study masks exclude
248a. The staggered grids on 250 cannot give the same comparison.

| Same 440 windows | 248b yes | 248b no |
| --- | ---: | ---: |
| 248a yes | 68 | 58 |
| 248a no | 76 | 238 |

Of 134 disagreements, 118 involved different stroke rankings alone,
nine different depth rankings alone and seven both. At rows 34309
and 34873 both tags put the larger depth change second. One counted
more strokes in the first minute, the other in the second. Keeping
either depth series fixed and swapping only the stroke series changed
**129 of 440** labels.

After scoring, we checked whether ties or overlapping windows explained
the disagreement. With no ties on either tag, 77 of 286 still differed.
The two grids of disjoint windows gave 62/219 and 72/221. Neither
device establishes the true movements. These fractions from one whale
cannot be assigned to the four test pairs as error rates.

## What would settle the biological question?

The teams assigned calls to wearers independently of our test. These
minute summaries cannot verify attachment throughout, separate direct
arrivals from echoes, check drift or demonstrate hearing. The negative
result retires this particular forecast on reused recordings. On new
nearby pairs, synchronize both tags using independent arrivals, verify
a buzz reached B before the movement began, measure prey and validate
the stroke order against independently timed strokes.
