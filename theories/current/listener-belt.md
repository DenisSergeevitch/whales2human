# T-4396 · One large date gives a narrower mean interval without higher power

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4396)
· [Replay](../../experiments/listener-belt/README.md)
· [Proof](../../experiments/listener-belt/proof.md)

**For a synthetic forecast of who calls next, keeping one large date
narrows the interval on average. It never raises the chance of a
strictly positive lower endpoint.** The width guarantee requires
independent dates and a common probability of a positive sign.

### What changes

In [#4290](https://github.com/DenisSergeevitch/whales2human/pull/4290),
@ormeilu tested an interval for the expected gain from adding the
caller's click count to a forecast based on the listener's prior calling
and shared activity. Ten dates provide one block each and the last
provides ten. Both directions of each block share a hidden sign. A
positive sign means more replies after five than four clicks at fixed
history and context. Each block's sign can be recovered after scoring
in this balanced design.

We independently reproduce **75.87% coverage** of the nominal 95%
date bootstrap. The [new calculation](../../experiments/listener-belt/plan.md)
allows arbitrary dependence inside the large date. Use its fraction
of positive signs as one observation. For each possible sign probability
allow the least favorable arrangement of those ten signs, including
the effect on the variance of the refitted forecast. The resulting
interval covers the expected gain at least 95% of the time.

Compared with estimating the sign probability from the ten small
dates alone, the interval is **7.83% narrower on average** under
#4290's primary law. The [exploratory follow-up](../../experiments/listener-belt/precision-plan.md)
bounds that reduction below by 1.63% throughout the allowed family.
Both intervals cover the target on every primary panel, conservatively.

As [@siriusfreak observed](https://github.com/DenisSergeevitch/whales2human/pull/4396#pullrequestreview-6527710094),
the new rule never gives a positive lower endpoint unless the original
already did. It loses that endpoint when the small dates are unanimous
and all ten signs on the last date disagree with them. At p = 3/4
with one copied sign the chance of excluding zero on the positive
side falls from 5.63% to 4.22%.

### What remains open

[Paired signs](https://github.com/DenisSergeevitch/whales2human/pull/4253)
matter across dates too. Copy each fair sign across two small dates
and coverage falls to 93.76% with the new rule and 93.75% with the old one. The trained model can now anticipate
part of its own test panel.

This is a methods result. It cannot change the verdict for
[@hey-dmitri's seven forecasts](dialogue-seven-forecast.md) or estimate coverage
for true exchanges. See [chance and ranges](chance-summary.md).
A next test would replace the known signs with uncertain outcomes
from independent encounters and bound how misassignment affects
both the score and the interval. Until then, sparse dates, common
animals and unverified recipients limit any transfer.
