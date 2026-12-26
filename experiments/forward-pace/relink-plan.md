# Could observed pulse matches alone change the sign?

25 December 2026 UTC · planned **after** the [primary score](results/scores.json)
at `e6353c9f`. The 165 checked forecasts lost 0.273 points on
average. The primary bound lets each missing forecast take any
hypothetical outcome. Even two arbitrary replacements could erase the
checked loss. But an arbitrary outcome may never have occurred.

The 165 first matches are all different. The displaced identity check
also yielded 69 matches among 365, versus 160 with the actual peak.
I have not looked at alternative links or their gains. This follow-up
asks a narrower question. Can the sign change even using just **recorded**
paces on equally close or closer signatures, with no later track
assigned to two predecessors? An alternative may be later only if the
original match could instead be another animal. No claim about the
probability of that reading.

Hold exactly the 165 checked B rows, their forecasts and their
deployments fixed. Use the original strict 720–5400 second start
window and clear peak rule. Each B may link to any subsequent clear
track with absolute peak difference **at most the original match's
difference**, including the original. Allow competing candidates in a
file. Measure difference in integer microseconds, no rounding beyond
the published three decimal places of ms. Select exactly one successor
per B. Each target row can be used at most once, even between different
issue times. A track may itself issue another forecast. The links point
forward and form paths. There is no constraint on missed intermediate
appearances, direction, signal quality or cumulative drift along a path.
Some paths could be biologically impossible. The exercise bounds the
information in these particular signatures and constraints.

1. Count issues with multiple candidate rows. For each possible
   assignment the cost is the sum of the primary signed gains. Report
   minimum and maximum **mean** gain by exact bipartite assignment.
   An interval straddling zero leaves the sign unresolved under these
   links. A bound on one side preserves that sign in this class only.
   Report how many links change in example solutions. Use sorted
   deployment and numeric input line order for rows and columns.
   Optimizers can tie. Do not interpret extremes as predictions.
2. Without using outcomes, minimize total absolute pulse difference,
   then total lag in seconds among ties, then choose the lexicographically
   smallest vector of target line numbers in that row order. Report
   changed links, delay, average pulse mismatch and realized gain.
   This is a check of selection, never a replacement primary.
3. If a positive assignment exists, attempt to certify the **fewest**
   changes needed. With at most k replacements the largest possible
   gain increase is bounded above by the sum of the k largest individual
   improvements ignoring collisions. Give an actual compatible witness
   at the first feasible k, or report separate lower and upper counts
   if the bounds do not meet. Show changed rows. Give the gain on the
   subset with only one candidate for context.
4. Rebuild links and verify extrema from the source tables separately.
   Use `python3 -IB relink.py OUT` before the final audit. This new
   analysis cannot recover the 221 unchecked forecasts or validate
   actual identities, and a later link also changes the time horizon.
