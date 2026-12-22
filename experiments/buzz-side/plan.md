# If one tag records a feeding buzz, which one will it be?

@storozhukkk with OpenAI Codex · 2026-12-22 · exploratory, before scoring

[T-547](../../theories/current/buzz-within.md) reported a small post hoc
gain for forecasting a new burst of feeding clicks from the other tag.
[T-1208](../../theories/current/buzz-placement.md) separated when from
how often within one dive. [T-1006](../../theories/failed/buzz-timing.md)
compared two future minutes on **one** whale. Here forecast one future
minute on **each** whale from a common cutoff. If a recent start by A
specifically favors a start on B, moving odds toward the other whale
should help predict **which** tag records a start when only one does.
A shared feeding opportunity could raise activity without helping pick
a side. Each animal's own persistence is a second rival.

## Recording split and clock

Use the digest-checked [T-368 reader](../buzz-direction/score.py). All
groups have appeared in earlier work, including the above scores and
[T-1230](../../theories/current/buzz-history.md). I checked the published
outcomes, related open PRs, source and clock documentation before this
plan. I have not scored this joint forecast. No fresh test is claimed.

| Use | Source | Whole deployments, UTC dates including overnight views |
| --- | --- | --- |
| Fit | [S148M](../../SOURCES.md#s148m-norwegian-minute-records) | 199a/b 2005-07-18/19, 182a/b 2017-07-01/02, 186a/b 2017-07-05/06 |
| Evaluate | [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) | 241a/b Aug 29–30, 244a/245a Sep 1–3, 255b/c Sep 12–13, 259a/b Sep 16–17, all 2019 |

Use the field assignments in [S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S164F](../../SOURCES.md#s164f-double-deployments). One fixed pair per
deployment. Omit 199c, 254a, 255d, same-animal pairs 248/250, other tags
and all alternate views. Keep both directions together. Only 241 has
[strong evidence of sustained proximity](../../theories/failed/norway-pair-separation.md).
A start is a wearer annotation, zero may include an ongoing buzz.
Summaries cannot verify attachment throughout, competing peaks, echoes,
direct arrivals, hearing, drift or prey. No inferred silence.

Match each left tag minute start to the nearest right start within 30 s
on the recorded 0.1 s grid, choosing the earlier on ties. No reuse.
Call these the two target minutes. For each tag leave one whole minute
unseen before its target and take the five completed minutes before
that gap. Issue both forecasts when the later history ends, at least
30 s before either target. Require baseline histories with first depths,
stroke counts and start flags, and both first depths at the gap boundary
finite and ≥20 m. Only that first depth is visible from the gap. Score
later only if both gaps and targets remain in baseline and both target
flags are known. Tabulate losses to follow-up by cue. Change all later
marks to check eligibility and predictions. Count 00, 10, 01 and 11
outcomes for every flag combination. A pair of offset bins cannot
identify the first click or a race winner.

## Freeze the forecast

Stack both recipient directions with equal weights. Use the ridge
logistic fit of [T-547](../buzz-within/score.py), training-only scaling,
slope penalty 10, unpenalized intercept. H predicts a target start
from own boundary depth, one- and five-step depth changes, latest and
mean stroke count, latest two flags and five-minute flag sum. C adds
the partner's same three depth and two stroke features, previous four
flag sum excluding its latest flag X, penultimate flag, absolute depth
gap and signed boundary difference (own minus partner in seconds).
Estimate q, the probability of X, from the same C inputs in training.
F adds log(1.5) × (X − q) to C log odds. Also report D applying the
same increment to H. The pair of baseline forecasts already sees both
latest flags through each whale's own history. The test asks whether
**using each flag across whales** helps.

Issue independent Bernoulli probabilities as a working joint forecast
for all four outcomes. Score the negative natural log probability
of what happened. Split it exactly into loss for the number of positive
tags (0, 1, 2) and, only for singles, loss for the correct side given
one. Conditional left log odds equal left minus right logits. No
future count is supplied at issue. A common boost to both logits
cancels from the side score. Average side loss per single within each
deployment, then weight the four deployments equally. Also report
full and count losses per window, and all side misses by source row
at a 50% cutoff (ties pick left).

## What would defeat it?

Require ≥20 singles and both sides represented per test pair or call
support inconclusive. Retire if F fails to reduce mean side loss by
at least .002 nats versus **both** H and C, or beats C on fewer than
three pairs. This small hurdle is about the size of the earlier
single-tag gain. For a candidate also require lower full loss than C,
positive side savings vs C after every omission and every ±15 s or
zero right-clock choice per pair, and a larger saving than at least
95% of 999 rotations of the two increments together within consecutive
scored runs (seed 241, zero allowed). Otherwise inconclusive. Clock
changes rematch windows with fits fixed. Report changes, all 256 ordered
pair resamples and the side-loss slope at zero update. Nonnegative
slope rules out any positive common weight on this contrast by convexity.
Compare opposite-side singles before the cue, in the gap and at target
after a single cue. Use the latest paired bins ending before either cue
for the pre-check. These comparisons are descriptive, never predictors.

Run `python -I experiments/buzz-side/score.py D --details cases.csv`
with the two pinned originals in D and output outside the checkout.
Freeze code before evaluation. Check counts and scores independently
from source rows. Preserve misses and deviations. A convincing result
would still need new close pairs with verified arrivals and prey data.
