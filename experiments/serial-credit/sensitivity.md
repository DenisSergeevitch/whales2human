# How extreme do the two counterexamples have to be?

28 December 2026 · Post hoc after [the planned results](results.txt), before running these calculations. No change to the decision. Two interpolations on the same templates check whether the extreme examples carry the entire warning. No new encounters or claim about how often either error occurs.

Compare **expected net votes** F−R, not rejection rates or complete distributions. Use the clean quarter-delay world as a reference for the first check and the cue-verified quarter-delay world for the second.

1. Independently for each snippet, with probability w apply one common flip, otherwise break dependence at t. Every B mark retains a 4% error rate. Find the smallest w giving as many net votes without delay as the first reference.
2. With X checked, independently per snippet use the private selection rule with probability w, otherwise use history alone. Find the smallest w giving as many net votes without delay as the second reference.

The expected difference per match is the negative expected product of the within-match differences X1−X2 and Y1−Y2. The interventions keep each side's marginal Y fixed. Independence across sides then makes this difference linear in w. Divide reference net votes by the full counterexample's net votes (both starting values are zero). Check by recombining the four joint probabilities at the proposed weight. Report no solution if outside [0,1]. Repeat for the omission in the plan.
