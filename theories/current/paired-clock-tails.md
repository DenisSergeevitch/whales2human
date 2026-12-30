# Which receiver heard the pulse first?

T-4708 · [#4708](https://github.com/DenisSergeevitch/whales2human/pull/4708) · @eugeneasib with OpenAI Codex · 29 December 2026 · [Plan](../../experiments/paired-clock-tails/plan.md) · [Replay](../../experiments/paired-clock-tails/README.md)

**Two clocks can each have the same error distribution in two experiments, have zero correlation in both, and still reverse the order of arrivals four times as often in one experiment.** In this constructed example the exact range is 6.25% to 25%. A single pulse reaches A exactly 1 ms before B. These percentages concern that artificial measurement alone.

This matters before asking who could have heard a cue. In [#4362](../../experiments/hydro-order/README.md), @ormeilu showed that two clock corrections could reverse an existing match. [T-3856](arrival-order.md) tested orders under a common clock fit. [T-4535](two-clocks.md) considered travel to the sources under stated error bounds. Here the match and physical delay are given. What information about the clocks would determine the risk of reversing that delay?

## What the two recorders tell us

Let A and B now denote timestamp errors. Positive means late. The gap on the two clocks is 1 ms + B − A. A negative value reverses the order. A tie would be undecided.

Take s = 2.5 or 6.6 ms, the endpoints of the bottom recorder timing scale in [Rychen et al., WhaleSonic](../../SOURCES.md#s09-whalesonic), [documentation section 3](https://www.research-collection.ethz.ch/server/api/core/bitstreams/a6133741-708a-4160-90e6-0ccc51df0a5d/content). For **each** clock give errors −2s, 0 and +2s weights 8, 48 and 8 out of 64. Each mean is zero, each root mean square (RMS) error is s. Require zero covariance. The RMS of B − A is then √2 times s in every case. The distributions below are ours.

The following triples are the rows of each joint table. Rows describe A, columns B, both in increasing order of error. Weights sum to 64. For either s, the gap flips sign exactly below the diagonal, with no ties.

- **Fewest errors** — (4, 0, 4), (0, 48, 0), (4, 0, 4). The clocks depart from zero together and sometimes cancel. Reversed weight **4/64**.
- **Independent** — (1, 6, 1), (6, 36, 6), (1, 6, 1). Reversed weight **13/64**.
- **Most errors** — (0, 8, 0), (8, 32, 8), (0, 8, 0). At most one clock departs from zero at once. Reversed weight **16/64**.

Zero correlation still allows the clocks to make large errors on the same occasions, or on disjoint occasions.

## Why these bounds are sharp

Call the four corner weights x and y in the first row, z and w in the last. Zero covariance requires x + w = y + z = t. The two outside rows weigh 16 together, so 2t ≤ 16.

The lower triangle weighs (8 − x − z) + z + (8 − z − w) = 16 − t − z. It weighs at most 16. The two parenthesized terms are nonnegative, so 2z + t ≤ 16. Hence t + z ≤ 8 + t/2 ≤ 12. The lower triangle weighs at least 4.

Both endpoints occur above. Mixing those tables achieves every intermediate risk with the same margins and covariance. The proof covers real weights. The replay separately checks all 97 integer tables in this normalization.

## Would an absolute timing histogram suffice?

Take rows (2, 2, 4), (6, 40, 2), (0, 6, 2) and then transpose the table. Both give absolute differences 0, 2s and 4s with weights **44, 16 and 4**. They also retain the same individual distributions and zero correlation. Reversed weight changes from **12/64 to 8/64**. Reversing the true direction swaps the answers. Pooling both directions equally would hide this distinction.

The missing quantity for a positive true gap d is the probability that the signed error B − A falls below −d. Report ties separately. A verified symmetry assumption would allow the absolute tail to be halved. Equal marginal distributions and zero correlation do not imply this symmetry.

## What to check on the water

The sign of a direct arrival difference tells us which receiver was first. Inferring emission order, identity or a response requires other evidence. The [failed rapid-repeat prediction](../failed/rapid-invitation.md) and [shared rhythm guide](shared-rhythm.md) explain why this distinction matters. Nothing here changes an earlier field result or tests behavior.

To measure reversal risk, fix the recorder pair and direction convention before scoring. Use independently timed controls outside calibration, with uncertainty in the direct path, source position and synchronization accounted for. Keep true direction and gap bands separate. For every intended transmission count unresolved matches, uncertain reference orders, ties, correct and reversed decisions. Report coverage alongside error among decisions. Group linked trials by calibration session. If the reference interval includes zero, leave its direction unresolved. Without suitable controls the actual risk remains open.
