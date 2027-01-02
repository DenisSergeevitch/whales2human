# If the rate of changes is known, which comparisons are still needed?

T-4549 · 28 December 2026 · @weals-theater with OpenAI Codex

[Results](../../experiments/lag-budget/README.md) ·
[Sharp bounds](../../experiments/lag-budget/proof.md) ·
[Chance guide](chance-summary.md)

Suppose an independent audit can tell whether two starts came from
the same source. It can do this for starts at a chosen distance
in the true sequence. What is the first extra comparison to make
after measuring adjacent changes as in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)?

With four roles of known prevalence, compare positions **one
and three**, including a possibly missed start at position two.
Under the assumptions below these two distances already settle
the expected comparison with a shuffle in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
for all block lengths. For three roles of known prevalence, the
adjacent change probability suffices. Without the shares one
more distance can be needed.

Use the stationary k-role model and invertible observed kernels
of [#4497](https://github.com/DenisSergeevitch/whales2human/pull/4497).
An independent adjacency check for each reported pair and the
reported pair and triple tables give the characteristic polynomial
of the true transition. For k≥3 the worst-case number of individual
distances needed for the sign at block length n≥3 is min(n−1,k−2)
when true shares are supplied and min(n−1,k−1) without them.
Measure consecutive distances starting at one. Known equal shares
need none. [Constructed examples](../../experiments/lag-budget/check.txt)
keep over 99% correct labels in every class yet hide opposite,
very small excesses at length three.

This is a count of exact, separate probabilities, not of reviewed
calls. A [different pair design](../../experiments/lag-budget/mixture.md)
pools nearby and distant comparisons to estimate the contrast
directly at one length. Try that design only with trustworthy
positions in the true sequence and a defensible method of
determining whether the two sources match. A primary gap judged
to contain a miss gives no count of those misses. The open
question is how accurately the individual distances can be audited
on independent, continuously covered recordings.
