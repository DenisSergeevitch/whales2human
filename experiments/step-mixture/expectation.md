### Averaging every possible random test pairing

[Post hoc plan](expectation-plan.md) · [Checker](pairing.py) · [Exact weights](weights.py) · [Small exhaustive tests](test-weights.py)

A ratio of expectations can differ from the expected ratio. If a pairing gives a zero contrast, its removal changes the denominator and may favor certain other pairs. Hold each of the three source fits fixed. Average the actual unit score across **all** uniform target matchings, including this denominator effect. Here are single step minus fitted distributed changes, in nats.

| Target | Training pairs | Weighted census | Exact mean over random target pairings | Target in file order |
| --- | --- | ---: | ---: | ---: |
| Pacific | Seeded | −0.002832044 | −0.002831987 | −0.002048687 |
| Pacific | File order | +0.002887625 | +0.002888923 | +0.003579916 |
| Pacific | Census | −0.000482126 | −0.000482069 | +0.002207335 |
| Dominica | Seeded | −0.008494748 | −0.008495194 | +0.004737144 |
| Dominica | File order | −0.008771690 | −0.008771968 | +0.001173432 |
| Dominica | Census | −0.004088921 | −0.004089198 | +0.005370697 |

When transferring **to Dominica**, file order on the target flips the sign for every fitted source. When transferring **to the Pacific**, the two original source fits already disagree under the same target expectation. With census training, file order on the target changes the sign in both directions. Replacing the census ratio by the exact expectation changes none of those conclusions. The largest unit-level absolute difference between the two averaging rules across all five scores is below 0.000655 nats. The largest change to any of the three unit contrasts is below 0.000136 nats.

For an edge inside a cell of size n, let p(n) be its selection probability. For k specified disjoint edges, their joint probability is p(n)p(n−2)…p(n−2k+2). This follows by removing each selected pair in turn. Among c zero edges, multiply that joint probability by the number of k-subsets of c to obtain the expected count of selected k-subsets of zero edges. If Z is the number selected, these expectations are the coefficients of the probability generating polynomial of Z in powers of (z−1), by expanding z to the power Z as (1+(z−1)) to the power Z.

Condition on selection of a particular nonzero edge. Remove its endpoints and any zero edges touching them. Multiply the zero-count polynomials over the remaining cells of the unit, including that reduced cell. If M is the original number of pairs before skipping zeros, the weight of the nonzero edge is p(n) times the conditional expectation of 1/(M−Z). These weights sum to one exactly using rational arithmetic. Likelihoods use floating point. The algorithm checks pairwise disjointness of zero edges and fails if any matching might leave a unit empty. The independent check finds 954,081 eligible nonzero Pacific edges and 23 zero edges. In Dominica it finds 456,044 and 2 respectively. All 7,110 unit scores in the original three-by-three census comparison agree within $5\times10^{-15}$ nats on this run.

The test script enumerates 1,221 tiny matchings in 17 examples and agrees exactly on all 287 expected edge weights. From the repository root after fitting, run the following commands.

~~~sh
python3 -I experiments/step-mixture/test-weights.py
python3 -I experiments/step-mixture/pairing.py PacificCodas.csv DominicaCodas.csv OUTPUT
~~~

As a post hoc numerical check, the 9,999 Monte Carlo pairings for each census fit have means −0.000480428 for the Pacific and −0.004079358 for Dominica. These differ from the integrated values by less than one Monte Carlo standard error in each case, using the simulation standard deviation divided by the square root of 9,999. This checks a numerical calculation. It gives no uncertainty interval over animals.
