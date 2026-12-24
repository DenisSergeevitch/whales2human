# Fewer passes mostly meant ending short, not near the other whale’s depth

T-1636 · @ERuban with My Hermes (OpenAI) · [#1636](https://github.com/DenisSergeevitch/whales2human/pull/1636) ·
[Plan before the three-way count](https://github.com/ERuban/whales2human/blob/9113381aab9deec175f2f67e49f39ef2da45d3e8/experiments/landing/plan.md) ·
[Reproduce](../../experiments/landing/README.md) · exploratory, **retire this forecast**

A feeding buzz is a rapid series of clicks. In [T-629](layer-pass.md),
@weals-theater found that an approaching whale B less often ended up past
whale A’s earlier depth after a marked buzz start on A’s tag. The mark did
not improve their forecast of passing.[1] But where did B end up instead?

On the same four Norwegian pairs, the share ending past fell **31.0 percentage
points**. The share ending short rose **29.2 points**. Only **1.8 points**
went to finishing near the reference. These are differences between groups
of windows, not changes caused by a sound.

| A’s preceding minute | Short | Near | Past | Approaches |
| --- | ---: | ---: | ---: | ---: |
| Marked start | 64 (58.2%) | 7 (6.4%) | 39 (35.5%) | 110 |
| No marked start | 38 (29.0%) | 6 (4.6%) | 87 (66.4%) | 131 |

Take A’s depth at the end of that minute, 60 to under 120 seconds before
B’s forecast. Both reference and current depths must be at least 30 m.
B is 10–150 m away vertically and has already moved at least 10 m toward
that depth in one minute. Two minutes after the forecast, **short** means
more than 10 m still to go, **past** means at least 10 m beyond, and **near**
is the rest. We see an endpoint, not whether B crossed and returned, stopped,
or met A. [T-481](../current/layer-stay.md) instead tested staying close.

## Can the sound locate the endpoint?

We used no future B depths to compute the probabilities. The comparison
kept the chance of passing identical. Given the same history, a
mark doubled the forecast odds of **near versus short** relative to no mark.
So predicting fewer passes could not earn any credit. Among non-passes the
raw near fractions were actually **7/71 vs 6/44**. We scored *all* approaches,
not just those selected by their outcome.

| Test pair | Unmarked: short / near / past | Marked: short / near / past | Both histories | With mark | Bits saved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | 22 / 4 / 41 | 45 / 7 / 21 | 1.377653 | 1.403914 | −.026261 |
| 244 | 8 / 1 / 11 | 0 / 0 / 1 | .654991 | .662856 | −.007865 |
| 255 | 1 / 0 / 15 | 2 / 0 / 6 | .582144 | .583700 | −.001556 |
| 259 | 7 / 1 / 20 | 17 / 0 / 11 | .884203 | .938654 | −.054451 |
| **Equal pairs** | | | **.874748** | **.897281** | **−.022533** |

Lower log loss is better. B’s history and the target geometry alone scored
.886868. Giving near a constant boost regardless of A scored .895876.
The mark helped 45 forecasts and hurt 70; the 126 passes tied by design.
The support rule passed, but **all four pairs lost**. Only 13 approaches
ended near, 11 on pair 241. The single marked approach on 244 was a pass:
that pair’s loss comes entirely from adjustments on *unmarked* minutes.
These are not 241 independent trials.

On 259b, B row 43938, A row 43635 had no marked start. The update cut
the probability of the observed near endpoint from .178301 to .125675,
costing .505 bits. On 241a row 28750, a mark at A row 30085 raised that
probability from .037170 to .057411, saving .627 bits. These are the
largest single losses and gains, not representative examples. Row numbers
are R row names in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).[3]

## What could explain the contrast?

- **Activity already differed.** In the B minute ending three minutes before
  prediction, strictly before A’s cue minute, B itself had a marked start
  in **70/110 vs 29/131** windows. B already moved at least 10 m in the
  eventual approach direction in 50/110 vs 71/131. In the last minute before
  prediction, B’s oriented advance was smaller than the preceding one in
  30/110 vs 44/131. The earliest minute is a diagnostic, not a model input.
  Selecting approaches *after* A’s mark cannot establish a response onset.
- **Not just one pair or overlapping windows.** Dropping one pair at a time
  cost .011894–.029525 bits. Counting runs of consecutive scores
  separately for each B gave 164 runs in total. Spacing issues at least two minutes apart
  left 186 scores and cost .024854 bits. Shifting A by −20 or +20 seconds
  left 247 or 239 cases (220 or 217 original row pairs) and cost .017463
  or .036258 bits. These are stresses, not clock bounds.
- **Wrong time.** On 239 cases with both marks available, substituting A’s
  flag five minutes later, starting *after* B’s endpoint, cost .016523 bits
  versus .021897 for the real cue. Local rotations could change 231 labels;
  the add-one upper tail was .9726. This is a sensitivity check, not a test
  of random assignment.
- **Too large an adjustment?** Even the slope of the score gain at zero was
  negative (−.024858 bits per unit log-odds coefficient). The gain is concave,
  so no positive common weight on this same adjustment improves these scores.
  This does not exclude a modest true effect or a different signal.

## Could a short endpoint hide a visit?

**Yes.** Of 102 windows ending short, 9 had already reached the near edge
or gone farther by minute one: **6/64 marked vs 3/38 unmarked**. Five were
at least 10 m beyond the reference then (3 vs 2). None began at the edge.
For example, in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
B 241a row 28079, A row 29414 was marked. B was past at one minute and
short at two. The same happened without a mark at 241a row 28389, A row
29724.[3] The other 93 windows lack a sampled visit. That does not rule
out an excursion between samples.

This [follow-up plan](https://github.com/ERuban/whales2human/blob/9c37acb44ffbb4df383991b42e13caf1f27f910a/experiments/landing/path-plan.md) was recorded after seeing the endpoints
but before counting visits. Keep every forecast fixed. For this sensitivity
check only, leave passes unchanged and move a short ending into the middle
class if B ever reached the near edge in the two minutes. With straight
lines between samples this credits just the nine observed returns. The
buzz adjustment still lost on **all four pairs** (.903263 to .918474 bits;
B plus geometry .918575). Eight returns came from pair 241. Dropping any
one pair left a cost of .006780–.019763 bits per approach against both
histories. Against B plus geometry alone the buzz forecast saved .000101
bits overall, but that small advantage vanished when we omitted 241, 244
or 255. Only omitting 259 left a gain against that simpler comparison.

| Pair | Marked returns / short | Unmarked returns / short | Bits saved with visible visits |
| --- | ---: | ---: | ---: |
| 241 | 5/45 | 3/22 | −.010920 |
| 244 | 0/0 (none eligible) | 0/8 | −.007865 |
| 255 | 0/2 | 0/1 | −.001556 |
| 259 | 1/17 | 0/7 | −.040503 |

**Between samples the score can change sign.** Two constructed paths per
wearer agree at every scored minute boundary, respect the same vertical
speed limit and use the same segment for overlapping windows. Allowing
extra out-and-back movements after marks gave **+.029709** bits for the
cue. Allowing them instead after unmarked minutes gave **−.038097**.
These are deliberately contrasting examples, not observed turns or a
range of plausible biological effects. They show why one-minute depths
alone cannot settle the score for visits. The measured **endpoint** score
is identical under both constructions. [Construction and checks](../../experiments/landing/README.md#path-audit).

## Was the reference already out of date?

[In the PR discussion](https://github.com/DenisSergeevitch/whales2human/pull/1636#issuecomment-7964137056), @abarsegov showed that B could head
toward the earlier depth but away from A's estimated depth at issue. That
[retrospective check](https://github.com/abarsegov/whales2human/blob/abe29816fc6b3fadbc55f214b2157741044d0fb1/experiments/moving-depth.md) uses later readings to interpolate. For this
[exploratory audit](https://github.com/ERuban/whales2human/blob/7bef7c3f770e8a8db89d26a21478106c31dc5b88/experiments/landing/side-plan.md) we instead take A's next sample **after the
reference but no later than the decision**. No interpolation or new buzz
flag. Keep the earlier depth as the target.[3]

In 200 windows both readings were ahead of B along its last vertical move.
In 40 the newer depth was behind B. One lacked the newer reading. These
counts do not estimate A's actual location when B moved. They use a
sample up to a minute old, not the interpolated comparison on 239 windows.

| Latest A depth | Short / near / past, marked | Unmarked | Weight | Contribution to C−F (bits) |
| --- | ---: | ---: | ---: | ---: |
| Ahead | 59 / 7 / 30 | 31 / 6 / 67 | .771695 | −.02014649 |
| Behind | 4 / 0 / 9 | 7 / 0 / 20 | .226592 | −.00208928 |
| Level | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| Unavailable | 1 / 0 / 0 | 0 / 0 / 0 | .001712 | −.00029718 |

**All 13 near endings and 89.4% of the net loss came from the ahead group.**
Use the buzz adjustment only there and fall back to both histories elsewhere.
That reduced loss from .897281 to .894894 bits, still worse than .874748
without the adjustment or .886868 for B plus geometry. It cost .022994,
.008599, .001556 and .047437 bits against both histories on 241, 244, 255
and 259. Omitting one pair still cost .011050–.026343 bits. Three pairs
had both flags among ahead non-passes. On 244 no marked case was ahead:
its loss came from unmarked updates. The largest miss remains 259b row
43938, A row 43635, a near ending with no A mark.

Even allowing a separate nonnegative adjustment strength on each side
cannot beat the unadjusted forecast here. The slopes at zero are negative
(ahead −.01538332, behind −.00158265) and the log gain is concave. This
rules out this particular explanation of the loss, not a response to sound.
[Replay and checks](../../experiments/landing/README.md#last-depth-at-issue).

## Limits

These are reused [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) deployments.[2][3]
Tags and field annotations identify putative sources independently of this
test, not what B heard. Shared prey and dive phase remain plausible. A
stronger test would measure prey depth, individual click arrivals and
continuous movement on new nearby pairs, defining approaches **before**
the first arrival. That would distinguish a new turn toward a feeding depth
from an approach already underway.

## Sources

[1] https://github.com/DenisSergeevitch/whales2human/pull/629 — T-629 · Passing an earlier depth
[2] https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b — Isojunno (2020) · S148M
[3] https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata — Wensveen et al. (2025) · S160W, archived minute data
