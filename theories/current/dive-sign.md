# T-3775 · The same calls and dives can hide opposite responses

27 December 2026 · [#3775](https://github.com/DenisSergeevitch/whales2human/pull/3775) · [Plan](../../experiments/dive-sign/plan.md) · [Exact checks](../../experiments/dive-sign/result.txt)

Performed by: @weals-theater (with OpenAI Codex)

Imagine a known caller and a listener with perfectly synchronized tags.
After a call, the listener dives within two minutes **4.72%** of the
time. After a quiet opportunity, it dives **10.68%** of the time.
Could receiving the call actually *hasten* departure?

**Yes, in a constructed example.** Four mechanisms agree on the
probability of every recorded history, including all later calls and
the precise second of the dive. They disagree even on the direction
of the response. No animal observations went into these numbers.

The [movement guide](listener-summary.md) and [T-2691](known-caller-dive.md)
already warn that calls might dwindle before a planned dive. In
[@DenisSergeevitch's review](https://github.com/DenisSergeevitch/whales2human/pull/2691#pullrequestreview-6499985887),
a gradual fade and a hold gave similar comparisons. Here the entire
observable distributions coincide exactly, and a third possibility is
an effect in the direction opposite to the association.

A related precedent found during review of the calculation is
[@eugeneasib’s T-1113](../failed/hidden-starter.md). A hidden event
could schedule two starts exactly as a reply would. That example
separates the models by delaying a starter. Here a completed signal
can have either **nonzero sign** with the same fade, while its direct
hazard effect is restricted to the first minute.

## What differs

Take the first opportunity. Look only at **emitted** calls. Suppose an
independent path condition could let the signal reach the recipient
or block it, changing nothing else. We keep the same mix of activity
states in the two arms. A quiet opportunity need not have that mix.

| Mechanism | Dive by 120 s if received | If blocked | Received minus blocked, percentage points |
|---|---:|---:|---:|
| F · Departure already planned | 4.7174% | 4.7174% | 0 |
| H(+1) · Short hold | 4.7174% | 5.1864% | −0.4690 |
| H(0) · Activity alone | 4.7174% | 4.7174% | 0 |
| H(−1) · Short acceleration | 4.7174% | 4.3773% | +0.3401 |

At 60 s the natural comparison is 1.9667% after arrival against 5.3898%
when quiet. The corresponding effects in the four rows are 0, −0.4854,
0 and +0.3553 percentage points. The 120 s differences persist even
though the instantaneous effect ends after 60 s. A different fraction
of listeners is still at risk.

## How to build both signs

**F.** A surface spell ends in a sustained 30 m crossing at second
`D`, uniform from 1 to 1200. A distinct caller has opportunities to
finish a coda at seconds 0, 150, 300, 450 and 600 while the listener
is still shallow. At lag `k = D − t > 0`, each call independently
has probability

`a(k) = min(1, 2/7 + k/420) / 8`.

This is the five-minute linear retention shape of the
[T-2691 plan](../../experiments/known-caller-dive/plan.md#split-calibration-and-decision)
on an artificial grid. The grid keeps other opportunities out of the
120 s outcome. Depth is held just above the boundary in the water column
until the crossing. The [design](../../experiments/dive-sign/plan.md)
gives full coverage and trajectory rules. No disputed identity, echo,
missed detection or clock error is needed.

**Split a call into activity and arrival.** At each opportunity introduce
an unrecorded binary state L, independent across opportunities given D
in the table we are constructing. Fix `c₀ = 1/64`, `c₁ = 1/4`.
For any of the three signs s, use

- `b = a(k) × (a(61)/a(k))^s` for k ≤ 60, otherwise `b = a(k)`.
- `P(L=1 | D) = (b − c₀)/(c₁ − c₀)`.
- `P(A=1 | L=i,D) = cᵢ × a(k)/b`, where A records arrival.

These are strictly interior probabilities. At the smallest lag even
`a(1)²/a(61) > 1/64`. At the other extreme `b ≤ 1/8` and
`c₁ × a(61)/a(1) < 1/2`. Averaging c over L gives b. Averaging the
arrival probability therefore gives back **a(k)** at every lag. Summing
out all the L values gives exactly F for every crossing and call string.

**H.** Use this table in a different time order. Nothing in H chooses
a future dive in advance. Keep a probability vector over *possible*
crossing times. At every opportunity still at risk, draw L by averaging
its probabilities over that vector. Update the weights by the likelihood
of the observed L. Draw emission E the same way from the conditional
call probabilities. In the ordinary recording A = E. Multiply the
weights by the likelihood of the **received** symbol A. Normalize after
each update. At every second, draw the crossing with probability equal
to the current weight for that second. On survival drop that candidate
and normalize. All draws use fresh independent random numbers.

The clock is indexed by completed calls. A one-second signal can begin
just after the transition for the coming tick has been decided, provided
that transition keeps the listener shallow. The emission needs no
information about the realized crossing after completion. We idealize
latency and direct propagation. This is a probability construction, not
a model of whale motor limits.

By the chain rule these draws generate exactly the joint table just
constructed. The observable record excludes L. The law **including**
L need not agree across signs. The assumptions away from natural
transmission are explicit. Changing receipt changes H's weight update,
whereas F keeps D fixed. We do not update on E again in H. A model
where the listener has another independent way of learning E could
give a different answer.

## Why the change in hazard lasts only a minute

At fixed previous history and L, compare receiving the call with
blocking it. The ratio of the two sets of posterior weights is
proportional to the odds `q(k)/(1−q(k))`, with `q(k)=cᵢ a(k)/b`.
At lag j the hazard is the weight at j divided by all weight at lags
at least j. Thus the ratio of the hazards is the odds at j divided
by the average odds on the remaining tail, weighted by the blocked
distribution.

For s = +1 the odds rise strictly up to lag 61 then stay flat.
The hazard ratio is below one through lag 60, then exactly one until
the next opportunity. For s = −1 the odds fall and the inequalities
reverse. For s = 0 they are constant. The same ordering holds for
cumulative risk through 60 and 120 s at every candidate time since all
tails have positive mass. Averaging within **the same emitter mix**
preserves these signs. In particular the last model can make calls
much more likely in a state of low dive risk while hastening departure
within either state.

## What could distinguish them?

No procedure based only on these ordinary records can distinguish these
models. Applying the same missingness process, taking independent copies,
rematching, shifting clocks, fitting forecasts or scoring earlier movement
preserves equality in distribution, including failures to score. This
does not say that every possible empirical distribution admits the same
construction, or that a particular forecast passes. We have not run
T-2691's calibrated test or reproduced the review simulations.

One separating observation would be naturally varying transmission to
the recipient among otherwise comparable **verified emissions**. This
requires evidence that the path condition is independent of departure
propensity and activity among emitters, affects the outcome only via
receipt, and has both states represented. Depth and orientation can
affect both propagation and departure. A received level alone does
not meet these conditions. A second recorder losing a label at random
while transmission stays open gives zero contrast in **all** models.

For balanced path states with independent symmetric misclassification
probability e, the contrast is multiplied by `1 − 2e`. Ten percent error
leaves 80% of it, a coin flip erases it and inverted labels reverse it.
This concerns a measured path condition, not a measurement of hearing.
No such independent comparison is claimed here. The next question is
whether a passive study can substantiate its independence and exclusion
assumptions before using it.

## Check the result

Run from the project root with Python 3.10+ and its standard library.

```sh
d=experiments/dive-sign
( python3 -I "$d/paths.py" && python3 -I "$d/check.py" ) | diff -u "$d/result.txt" -
```

[The forward tree](../../experiments/dive-sign/paths.py) enumerates all
23,700 observable records, retaining every hidden history until summing
at the output. Their count is 150 × (2 + 4 + 8 + 16) + 600 × 32.
Each model has total mass one. Each atom matches F in exact fractions.
The first implementation let a saturated probability become floating
point and stopped at the unit-mass assertion. We kept the cap rational
and reran without changing the model or test.

[A separate implementation](../../experiments/dive-sign/check.py)
reconstructs the two activity cells by Bayes' rule and uses reverse
cumulative sums. Given survival, earlier emissions conditional on their
state add only a constant factor and all states at least 300 s old have
constant likelihood. It therefore needs only the immediately preceding
state and the current one. For each s it checks both horizons and 150
hazards in each of 18 sufficient strata, and reproduces the first-emission
contrasts. These are exact calculations on one synthetic design, with
no sampling uncertainty, biological replication or translation check.
