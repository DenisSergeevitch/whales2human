# Could a single cutoff satisfy the required counts?

Diagnostic after seeing the [adaptive results](adapt.csv), including
zero acceptance at 10 dB. Do not select or deploy a new cutoff. For a
fixed method and condition the maximum cutoff allowing 150 of 200 echo
calls is the 150th highest echo score. The lower bound is the larger of
the two 11th highest replacement scores. Equality at the lower bound is
forbidden because ties are accepted. A common threshold exists precisely
when the smallest upper bound exceeds the largest lower bound.

Use all [planned scores](adapt-plan.md) unchanged, separately for
absolute and adaptive. Check new shapes A and B separately at each
noise level and jointly across all four conditions. Also check the
joint set after omitting each component in either role. Require at least
ceil(0.75 n) hits and at most floor(0.05 n) calls per negative class.
Count feasible omissions and report ranges of upper minus lower bounds.
The order statistics intentionally use the labels. They test feasibility
on these finite arrays only. They cannot establish performance on another
recording, nor rule out a cutoff varying by scene.
