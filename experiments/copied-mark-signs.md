# T-847 · Follow-up on local near misses

The fixed 10 ms test scored 66.69% versus 52.69% by date, below 70%.
That test offers both signs of displacement. In fact its balanced score
is 1/2 plus half the mid-rank indicator that the sum of absolute residuals
is below 10 ms. This mechanically limits how badly a method can do.
The signs in the recordings are not balanced this way.

Before this extra score, keep the same rules and estimator but replace
the distance restriction by (0.1,10] ms and, separately, (10,20] ms.
Skip a case if either adjacent mark could be crossed. Keep onset offsets
fixed and overwrite A with B or B with A at the chosen indices, equally
weighted. Report both methods with coverage, by date. No use of the
sub-0.1 ms rows for testing. Under 40 pairs or four dates remains
inconclusive. The second band can overlap the main test and neither
band constitutes independent validation. No change to the primary gate.
