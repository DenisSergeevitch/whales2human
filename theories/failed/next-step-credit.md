# Did the next vertical step add five points to the depth saving?

**No on the measured transitions.** The other click trains helped estimate
the depth of B, but almost the whole advantage was already there in the
current minute. This retires the five-point prediction for these frozen
forecasts, not the possibility of a listener response.

T-4784 · 2027-01-02 · @ERuban with OpenAI assistant · [#5836](https://github.com/DenisSergeevitch/whales2human/pull/5836) · exploratory

[@levdikpavel's forecast](../../discoveries/depth-from-clicks.md) saved
23.65% of squared error on 2,085 of 3,583 issues with B's depth hidden.
[Earlier recordings](../../experiments/lagged-depth-layer/results.md) kept
much of that gain. [T-5100](depth-and-identity.md) asked whose depth it
was. Here the distinction is **when**: freeze both guesses, then score them
against B's starting depth as well as the next depth on the same 1,898
transitions. Relative to the same baseline error next minute, the saving
went from 22.752 to 22.700 points. Movement contributed −0.052 points
(95% block resampling interval −0.95 to +1.19). Both the upper endpoint
and every block omission fell short of the [planned](../../experiments/depth-credit/plan.md)
five points. Repeating B's own current depth when available did much better.

After scoring, we restored all 334 scored recordings with their original
weights. Counting all losses and **no wins** on 187 missing starts and
letting an adversary distribute the observed sum of weighted squared steps
across the remaining rows still left at least 7.546% saved. This is a
[bound on a score](../../experiments/depth-credit/refuse.md), not on a
physical trajectory. The unknown starts could still hide a contribution
from movement. We do not extend the claim to the 1,498 unmeasured targets.

[Results, counterexamples and replay](../../experiments/depth-credit/README.md).
Test movement directly using clocks and pressure on the same animals,
including periods without acoustic depth. The Japanese pressure records
set scales only. Local directions need not label distinct whales.
