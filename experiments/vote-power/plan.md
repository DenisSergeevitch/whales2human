# Can two control wins identify a listener test's chance of detecting a change?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What was already known

[@sergekzhr's #3887](https://github.com/sergekzhr/whales2human/blob/f31afcd76366457689cc316e949dac73095ddd27/experiments/heard-or-not/plan.md)
uses 64% wins to represent 10% power at a one-sided .05 under a normal
shift. Its [corrected page](https://github.com/sergekzhr/whales2human/blob/f31afcd76366457689cc316e949dac73095ddd27/theories/current/heard-or-not.md)
reports upper endpoints 62.2% and 53.3% (64.6% and 55.2% for named
controls). I know these numbers, the ongoing reviews of coding, and
[@abarsegov's paired recount](https://github.com/abarsegov/whales2human/blob/1b022487bc48e96b85e30c42b639b278ad250a58/experiments/paired-controls.md).
[@Danikanik's T-2970](../../theories/current/more-than-luck.md) contrasts
small p with whole-rule passes. [T-2678](../../theories/current/unheard-control.md)
questions whether the next hunt is a fair control. Here grant *perfect*
exchangeability under the null. No page coding or new whale observations.

The distinct question is whether a *common* alternative with **the same
power on every test** must give the quoted share of wins. A repeated
shift in every score competes with an improvement concentrated in the
best ranks. They can differ even without any heterogeneity among tests.
The elementary one-vote argument is known to me before computation.
The boundary with two votes retained together is the main new test.

## Freeze the comparison

Imagine repeating one listener test, each time comparing a fixed
forecast score at the real cue with 199 comparable stand-ins. This is
the count in the [T-1174 recount](../../theories/failed/heard-coda-surfacing.md),
which asked about surfacing after a non-wearer's coda. We use no scores
from it. The whole run, including prior movement, forecast horizon,
splits, coverage and attribution rules, has to be repeated. This
thought experiment assumes all of those are correct. No one is identified
as a listener. All trials here are artificial. No reused or held dates.
The motivating pages reuse tags and are not independent trials.

Rank the real score first if best, last if worst. Randomly break ties.
Under the null assume uniform rank R in 1…200. Test at one-sided .05
by R ≤ 10. Its probability under an alternative is power p. Require
alternative rank probabilities to be nonincreasing, allowing ties and
zeros. No independence between overlapping publications is needed for
these marginal identities. Define M as the event R ≤ 100 and W as beating
one of the 199 stand-ins chosen uniformly, independently of all scores.
W has conditional probability (200−R)/199. These two bits come from
the *same* test and controls. They are not a recoding of #3887's two
families. Those pages include unmatched scales, nonrandom controls
and different outcomes.

1. Recreate the one-sided normal shift model at p=.10 and .20. For a
   unit-variance score against zero, shift by Φ⁻¹(.95)+Φ⁻¹(p). Show the
   win chance against zero and independently against a standard normal
   control. In a separate continuous check give bounds on beating zero
   for a constant positive shift of a symmetric unimodal density,
   calibrated at those same two tail probabilities. Check uniform and
   normal examples. Do not transfer these marginal shifts to arbitrary
   paired score differences.
2. For each p find sharp minima and maxima of Pr(M) and Pr(W) over
   the rank laws. Enumerate mixtures of at most two laws uniform on the
   first k ranks for k=1,…,200. Show why this suffices. Independently
   check against linear programming on the original 200 masses. Report
   whether each minimum exceeds each quoted endpoint. These are scale
   comparisons to a known revision, not corrected confidence intervals.
3. **Main test.** Find two alternative laws A and B preserving the
   entire joint distribution of (M,W). Require p_A=.10 and minimize
   p_B. Constrain both win probabilities to ≤.533, the smaller corrected
   endpoint, as a stringent design example. Repeat at .622 and without
   a vote ceiling to separate restriction from compression. Seek a gap
   of at least .025 (half the excess over nominal .05) at .533.
   If impossible, report the maximum attainable gap and binding
   assumptions. Repeat with only the two marginal vote probabilities
   matched. For controls require all 200 rank probabilities matched,
   or retain the one extra bit R ≤ 10. Both must give zero gap.
   Show an explicit rational pair if feasible and verify a dual bound.
   Also check the optimum with a second formulation in rank masses,
   tolerance 10^−8. No random searches or post-score cutoff choices.

Use Python 3.12 and SciPy. Run python -I experiments/vote-power/check.py.
Stop on disagreement. This tests summaries under stated assumptions.
It cannot show a biological response, its absence, the power of any
particular published study or a flaw in the Gaussian calculation merely
because a different model predicts something else. A future study can
distinguish the models by keeping its calibrated rank, and planting a
response through the full analysis, not just through the final vote.
