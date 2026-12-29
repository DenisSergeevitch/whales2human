# T-165 · Which calls were lost before scoring?

This is a retrospective sensitivity check for [Stage B](companion-intake-plan.md), not a change to the frozen plan. We knew the [synthetic example](https://github.com/DenisSergeevitch/whales2human/pull/165#issuecomment-8147261927) and the calculations below before writing this note. We use no recordings and do not reopen Stage A.

For the same caller and two possible listeners P and Q, the plan asks whether each starts within two seconds of the latest plausible direct arrival of the distinguishing click at either listener. Keep the four joint outcomes in order: neither, P only, Q only, both. On each of four identical test dates the retained counts are (2, 3, 1, 4) for P-like calls and (2, 1, 3, 4) for Q-like calls. Hold measured history, coda type and click count fixed.

Can equal numbers of exclusions produce these rows from identical counts? Separately, can they erase a gain in predicting each form’s corresponding listener? The rival to a recipient effect is selection: an unmeasured position could affect readiness and, together with form, whether the path can be resolved.

Restore zero, one or two whole calls per form per date in every possible allocation to the four cells. Do not relabel retained cases. For the first question, look for a common restored row. For the second, compare mean squared probability errors for forecasts fixed on separate training dates: 0.60 versus 0.70 for P on P-like calls and Q on Q-like calls. Give dates equal weight. Look for an allocation where both gains turn negative before a common row is possible. If none exists, the proposed distinction fails in this example.

Only consider hypothetical losses with a defined exposure, form, observation window and outcome. This is not a request to score ambiguous calls. It does not test the full permutation procedure or distinguish equal underlying probabilities from chance differences in observed counts.
