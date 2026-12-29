# Which agreements need independent verification?

[T-4464](https://github.com/DenisSergeevitch/whales2human/pull/4464)
· 28 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [Calculation and replay](../../experiments/hidden-audits/README.md)
· [Exact test](../../experiments/hidden-audits/proof.md)

**Verifying every disagreement can leave a blind spot.** In an
[artificial insertion experiment](https://github.com/DenisSergeevitch/whales2human/pull/4446)
the second method missed 64.35% of the additions missed by the first.
Give additions half the probability. Even after checking all disputes,
the answers are compatible with a 20% class-conditional error cap on
both reviews if the true fraction is unknown. A hidden fraction
between about 46.89% and 47.49% could explain those observations
under the cap. A known 50% assignment probability rules out that
explanation.

## When the real rate is unknown

Suppose two reviewers each say whether a recorded pair conceals an
intervening start. The requirement of
[#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421)
applies given the truth and every earlier answer. At an error cap
of 20%, for every actual intervening start missed twice there
should be at least four missed first and detected second, **in
probability**. Exact checks revealing too many double misses can
therefore falsify the assumption even if every disagreement of
that direction is assigned in its favor.

The [prospective rule](../../experiments/hidden-audits/README.md#prospective-power-with-a-verification-budget)
can test this inequality with costly truth checks spent only on
double negatives. It requires the cap conditional on the past
between questions too. Verification itself must be reliable.
A case lacking a reference remains in the total. The example
power comes from a stated synthetic distribution. It does not
forecast how many natural gaps will be needed.

## Limits of the application

A third list can [challenge a gap](https://github.com/DenisSergeevitch/whales2human/pull/4440)
without establishing the true order, a distinct source or a
negative reference. Before applying the method to
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
or [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005),
obtain independent verification of intervening starts, record
failures to locate the endpoints and include agreements in the
audit. Keep ambiguous and unverified labels hidden. When field
selection depends on truth, a known insertion balance from the
laboratory does not fix that field prevalence.

A compatible completion cannot certify the cap, independence,
caller identity or real alternation. Only a contradiction, with
appropriate sampling control, can rule out the proposed bound.
