# Post-score extension · Can we hedge against either loss pattern?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

The two original stress tests have opposite winners. On the 2,667
edges, at p=1/4 the event and gap variances are 22,878,126,989,898
and 594 under loss of changes, versus 3,750 and 41,982 under loss
of repeats. These masks structurally favor opposite designs. A
single long gap dominates the first variance. The extension is
optimization on those same two scenarios, not a fresh test or
a statement about realistic human effort.

Keep marginal p=1/4. In each A gap independently choose to look
with probability p/t. Conditional on looking, inspect missed
events independently with probability t. Estimate the change from
A by t/p times the corrected change inside a selected gap at t.
A gap not selected contributes zero change. t=p and t=1 give the
two existing designs. All interior decisions and boundaries remain
as in the first plan. No new data, same S19A aggregate benchmark.

For each mask divide the variance by the better of the two endpoint
variances on that mask. Minimize the worse of these two ratios.
Before evaluating the hybrid we expect a value below nine (under
three times the appropriate endpoint SD) at an interior setting.
A greater value or an endpoint optimum defeats the prediction.
Bracket the optimum using the variance polynomial or verify an
exhaustive grid optimum at 0.001 spacing if the continuous case
cannot be settled. Check with a second implementation. Evaluate
the pooled choice without reselecting t on each one-date omission,
retaining all positive or negative changes. Report a simple nearby
rational setting and whether it passes. No claim of optimality
outside the given family and these two masks.
