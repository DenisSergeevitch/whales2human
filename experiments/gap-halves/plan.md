# Did reversal change order or which intervals were used?

On the same 68 windows as [#4015](https://github.com/DenisSergeevitch/whales2human/pull/4015)
(March 19 and 31 and April 1, 2015), the known 36.684 mm actual
minus borrowed advantage for forward order fell to −0.754 mm without
the third March 19 score. But reversing four gaps changes both the
pair used in forecast 2729 and its order. If changing pairs explains
more of that drop than reversing within pairs, the endpoint feature
rather than within-pair ordering is the stronger source of fragility.

Before scoring the two intermediate arrangements, predict that
changing pairs explains more of the signed drop than changing order.
Require parent support and pair drop greater than order drop by
more than 1e-10 m. A tie or opposite ranking defeats the prediction.
The rival is a dependence on within-pair order, even at fixed position.

Starting from gaps abcd, swap adjacent members within each pair
(badc) or exchange the two halves (cdab). Both operations together
give dcba. For each arrangement define L as absolute net-rise error
with actual timing minus mean absolute error with the two borrowed
calls. Transform each current call, leaving history, prior motion,
training and donor matches unchanged. Use #4015's projected paths
and four seconds from one second after B's marked end floored to tenths.

Order = ((Lbadc − Labcd) + (Ldcba − Lcdab)) / 2.
Pair = ((Lcdab − Labcd) + (Ldcba − Lbadc)) / 2.
Average within dates and equally over dates. Drop = full minus
omitted, removing only the third March 19 score. Report both paths
through the square and each date for 2729. If the paths disagree
on the larger drop, qualify the attribution as path dependent.

Verify the sum recovers both #4015 leads. Run ten batches of 100
joint predictors by five horizons by four columns (order and pair,
full and omitted). The specific last-pair interpretation applies to
2729. Other features may use all gaps. Reconstruct independently.
These are retrospective model diagnostics. Stop after this test.
A response claim needs independent paired dives with continuous
synchronized audio and depth plus verified sources and arrivals.
