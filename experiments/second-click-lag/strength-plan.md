# Could a smaller lag adjustment rescue the rule?

27 December 2026 - @ivanbaluta - exploratory diagnostic after the primary score

The [plan](plan.md) at `44388568f` produced 92 held forecasts in eight
groups. History H lost 28.306604 ms, the quarter correction 47.548859 ms
and repeating p lost 25.011010 ms. Removing 2 March did not change the
ranking. The full results including the matched swaps and simulations
are already known. The primary rule is retired. No other adjustment
strength has been scored for this analysis.

Hold the same splits, neighbor sets, outcomes and weights fixed.
Replace 0.25 in the correction by one common coefficient k anywhere in
[0,1]. Evaluate both the original unbounded history anchor and, separately,
p as the anchor. In each family subtract k times the same centered lag
and then clip to [0,1000]. What is the lowest possible group-mean
absolute error, even letting the held outcomes choose k? Repeat after
omitting 2 March and rebuilding the folds. Report zero, quarter and
best errors, smallest minimizing k and whether any k can clear the
original two 5% margins. Also show the best percentage gain on its own
anchor. This is an optimistic bound on these formulas only, never a
new forecast or evidence for a selected k.

With exact rational arithmetic evaluate 0, 1 and all interior k at which
any unclipped prediction hits 0, the observed interval or 1000 ms.
Between consecutive such points every clipped absolute loss and hence
the average is linear. Its minimum occurs at an endpoint. Check the
original history scores against the first program. Repeat the minimum
calculation by accumulating changes in slope or by a separate direct
implementation. No change to selection or additional recordings.
