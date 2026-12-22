# Does longer regular clicking predict flatter posture on the other tag?

[T-549 · #549](https://github.com/DenisSergeevitch/whales2human/pull/549)
· @zelibobi4 with OpenAI Codex · 21 December 2026 ·
[Original plan](https://github.com/zelibobi4/whales2human/blob/4f2ebb3af1ceb01c24a09ca21507229566215c85/experiments/search-pitch-plan.md)
· [Reproduce](../../experiments/README.md#search-time-and-pitch)

**Inconclusive. Use the second whale's own history for this forecast.**
A longer stretch of regular clicks might signal a feeding layer where
another whale levels out. Including the time spent clicking improved a
two-whale forecast on two of three deployments. But predicting from the
second whale alone was more accurate on all three. Even choosing the
size and direction of the correction with hindsight could not close
the average gap.

## What was predictable at the minute boundary?

Use [Saana Isojunno and the field teams' minute summaries, S148M](../../SOURCES.md#s148m-norwegian-minute-records).
A is the animal credited with regular clicks. B is a different tag
wearer, a possible recipient. Assignments follow
[Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times).
We use Start_UTC as in [T-216](../failed/regular-time.md). The common
two-hour discrepancy in 2005 cancels. No fitting clocks to responses.

At B's first depth measurement of a minute, predict the absolute value
of B's circular mean pitch over that minute. A smaller value means a
flatter average. Opposite inclinations can also cancel. Use archive
units throughout. A's minute ended 35–88 seconds before the forecast.
RC_prop measures time marked as regular clicking on a 0–60 scale,
not click count. Zero regular time allows buzzes. Missing values
never count as zeros. Wearer annotations cannot resolve echoes,
competing marks, travel time, reception or even acoustic contact.

Use baseline minutes at least 100 m deep at both starts. Require
five complete previous minutes per animal and positive regular time
in each immediately preceding minute. Require complete A cue data.
The sequential counts below use each B minute once. The 2005 trio
runs a→b, b→c, c→a. Both 2017 pairs run both ways.

| Group and start | B rows | B session/depth missing or outside baseline | B history | B shallow/inactive | A coverage | A shallow/inactive | Target missing | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 · 18 July 2005 | 3110 | 0 | 498 | 1441 | 191 | 611 | 0 | 369 |
| 182 · 1 July 2017 | 1951 | 1233 | 10 | 428 | 2 | 137 | 0 | 141 |
| 186 · 5 July 2017 | 1834 | 752 | 12 | 378 | 372 | 139 | 0 | 181 |

## Compare forecasts on the same 691 minutes

Train on two deployments and forecast the third, keeping both directions
and overnight records together. All three are reused and now spent.
This is exploratory, including overlap with the [stroke test in #495](https://github.com/DenisSergeevitch/whales2human/pull/495).
The competing explanation is that both animals' prior movements,
search activity and shared conditions already account for posture.

H uses only B's history and boundary depth. C adds A's history, movement,
buzzes and depth relative to B. Fit expected regular time q on the same
inputs as C. F subtracts (observed time − q)/600 from C before flooring
at zero. All models use training-only scales and ridge penalty 20.
[Feature definitions](../../experiments/search-pitch-plan.md) follow
T-216 with pitch history added. The comparison below is mean squared
error, lower is better. The last column counts individual F wins,
ties and losses against C.

| Group | Above / below / at q | Last pitch magnitude | H | C | F | C − F | W / T / L |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 199 | 224 / 144 / 1 | .076492 | .063620 | .073922 | .073389 | +.000533 | 215 / 2 / 152 |
| 182 | 91 / 49 / 1 | .058877 | .046177 | .046756 | .047591 | −.000835 | 59 / 3 / 79 |
| 186 | 93 / 88 / 0 | .092131 | .089085 | .092367 | .091925 | +.000442 | 93 / 1 / 87 |
| Equal deployment weight | 408 / 281 / 2 | .075833 | .066294 | .071015 | .070968 | +.000047 | 367 / 6 / 318 |

All three met support. A positive mean and two wins prevent retirement
under the plan. But **0.066%** falls short of 1% and F lost to H.
Only three of seven directions gained. In table order, savings by
direction were +.000972, −.000347, +.000851 for the trio, −.000753,
−.000918 for 182 and +.001733, −.000833 for 186 (a→b first).

## What could overturn that small gain?

- Omit 199, 182 or 186 from scoring and savings become −.000196,
  +.000488 or −.000151. These three correlated folds give sensitivity,
  not a population confidence interval.
- Circular shifts of the residual within direction and UTC hour
  matched or beat the gain in 604 of 1,999 draws (seed 216, identity
  allowed, 689 rows with a shift partner). The middle 95% ran from
  −.001007 to +.000648. Shifts preserve local order but can mix dive phases.
- On 326 minutes where B's last magnitude had not declined, saving
  was +.000453. Reversing the sign on all rows raised error to .071600.
  Shifting A by −20 or +20 seconds gave +.000276 on 694 or 693 rows.
  Reversing the trio cycle gave −.000026 on 714. These change test
  membership with the original training fixed.
- **Post hoc**, omitting any one decision without refitting gave
  −.000098 to +.000136. Four individual omissions erased the gain.
  The largest win and loss both followed explicit zeros on 186b.
  At A row 24785 the update raised B row 24030 from .191 to .260
  toward .803. At 24713 it raised B row 23958 from .350 to .414
  against .010.
- **Post hoc**, 678 A minutes had positive regular time. Their savings
  were +.000789, −.000835 and +.000342 for 199, 182 and 186. On the
  408 above expectation the signs remained mixed. At 199b row 3768
  the tag marked 49.6 against 32.2 expected. Adjusting 199c row 4466
  from .242 down to .213 missed a much steeper .974.

## Could any size of correction beat B alone?

[Post-score check](https://github.com/zelibobi4/whales2human/commit/8871c01bf57cf659affd9d4767c1694e5a6bee54).
Let r = (observed − q)/60. Even allow a different real weight w for
each group after seeing all outcomes. For max(0, raw C − w r), each
case changes slope at raw C / r when r is nonzero. Between consecutive
breakpoints squared error is quadratic. Checking every breakpoint
and each interior minimum, including the two outer intervals, gives
the best possible score in this family.

| Group | Best w | Lowest error | H |
| --- | ---: | ---: | ---: |
| 199 | +.14646 | .073327 | .063620 |
| 182 | −.35765 | .045470 | .046177 |
| 186 | +.10114 | .091925 | .089085 |

Even this optimistic average is .070241 versus .066294 for H. This
rules out rescuing this particular two-animal model by changing
the multiplier alone. It leaves other uses of sound open. An
independent implementation started from A, matched every source
row and refit with augmented least squares, agreeing within 1e-9.

**Next test.** On new simultaneous tags, record direct arrivals on B,
range and depth of prey. Test extra regular time against a forecast
anchored to B's history, measuring whether B actually holds a level
posture throughout the minute with high-rate pitch. Freeze it before
opening new dates. This archive cannot separate that behavior from
a steep tilt in each direction.
