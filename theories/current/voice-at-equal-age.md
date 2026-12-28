# T-2934 · Pulse spacing agrees with 50 of 72 near-direction references and one age-matched rival

**When the two earlier calls started within five seconds of one another, pulse spacing repeated within 0.100 ms for 50 near references versus one far reference.**

The [earlier forced choice](../../discoveries/who-clicks.md) used
distinguishable reference spacings. This check does not require such
separation. Match two earlier calls by their ages, with a near delay
within 0.3 ms of the query and a far delay at least 1 ms away. Score
whether either reproduces the interval between pulses **inside**
a click. The two clocks here are different: the inter-hydrophone
delay locates a direction and the pulse interval describes the sound.

Of 944 measured runs, 439 fall below the coda threshold, one further
row fails the flags and 133 fail the pulse screen. Of the remaining
371, 299 lack the comparison. There are 41 distinct reference pairs
in 72 comparisons. Near wins 49 and loses none, both pass once and
both miss 22 times. The latest near reference alone agrees in 150/205
where one exists.

* The difference is 19 vs 0 in 28 queries with both references at
  most ten seconds old and 31 vs 1 in the 44 remaining comparisons.
* Even when the near reference is older, it agrees in 21/34 against
  1/34. Rematching to one second gives 17 vs 0 in 23. Removing turning
  and loose rows and rematching gives 39 vs 5 in 56.
* Dropping 19 July leaves 6 vs 0, from just two distinct reference
  pairs across 22 July and 18 September. The planned diagnostic passes
  but the support outside that encounter is very thin.

In the [overlap examined in #2924](https://github.com/DenisSergeevitch/whales2human/pull/2924),
index 803 differs from its near reference by 0.006 ms. For 804 the
difference is 0.341 ms and even the distant reference is closer
(0.190 ms). A stable group average cannot certify this individual
case. Changing geometry, a repeated path and another animal with
similar spacing can all confound a local comparison.

## Scope and checks

A separate implementation reproduced the matches, paired failures, omissions and sensitivity counts. Distinct reference pairs were counted after scoring to show reuse.

Repeat the same-age comparison where both callers have independently measured tracks.

[S08](../../SOURCES.md#s08-hawaiian-array) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934). [Plan](../../experiments/voice-at-equal-age/plan.md) · [Replay and credits](../../experiments/voice-at-equal-age/README.md) · [All counts](../../experiments/voice-at-equal-age/result.txt).
