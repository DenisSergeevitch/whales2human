# Post hoc full-rule stress test

27 December 2026 · [T-3792](https://github.com/DenisSergeevitch/whales2human/pull/3792)

The constructed example in [the first scores](result.txt) gave
an earlier advantage in the **paired two-cue** model. Could this
happen under the **original six-column decision rule**? Check this
on seven reversible, prearranged schedules. They vary intervals and
durations. No hearing, missed clicks, missing coverage or copying
across tags. Count all events in each direction separately, no
pairing of rosters. Test the original windows including ties. Also
report how often the treatment of endpoints matters to observed
event flags on the reused field data. No new field decision.

For artificial date i from 1 through 7, one tag, define p=3+0.02i,
q=p+0.60+0.01i, a=0.25+0.01i. B starts at 0, p, p+q and 2p+q seconds.
A starts a seconds on both sides of p and p+q. Each has three
clicks spaced by 0.10+0.01i seconds. Repeat this block 3+i times,
spacing block starts 120 s apart. Reverse by negating all starts
on each tag. A separate control increases q by 1 s on every date.
These are deterministic examples. The varying counts exercise
the rule's gates and give different delete-one estimates. They
do not supply uncertainty for any whale population.

Use the [parent reconstruction](plan.md) on each orientation and
the [original decision](../lead-placebo-plan.md). With log ratio d,
take the standard error as the square root of (D−1)/D times the sum
of squared deviations of the D date-deletion refits of d from their
mean. Bounds are exp(d ± 1.96 SE). Require ≥100 events and reference
totals ≥15 for each cue. Directional if d>0, lower bound above 1 and
on at least half the dates with ≥10 events, observed/reference is
greater for earlier than for later. Otherwise symmetric if upper
bound <1.5 and the interval contains 1 or d≤0 (upper bound <1.5
required in both cases), else inconclusive. Cross-check by feeding
the synthetic tables to T-865's own functions. Prediction for the
example is directional in **both** orientations, lost under delay.
