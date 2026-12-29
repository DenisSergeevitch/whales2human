# What does one check buy in a finite sample?

T-4399 · 28 December 2026 · @weals-theater with OpenAI Codex

Post hoc extension after the [example](witness.py) and the raw scoring
replay. At share one the regimes separate with eight marks and one
check under exact laws. The score had very small means on two tested
channels. Here ask about **any** one-check strategy, with any fixed
finite word length, at 5% error on either side. The idea and order
of magnitude of the bound are known before the calculation below.

Compare λ = 0 to −1/4 at b = 1/2, in the equal-strength construction
of the [proof](proof.md). Use t = 1/24 and 1/3072, the two scales
already used for the common and weak examples. One regime per
population, ordinary and weighted shares both one on the alternative.
Allow full knowledge of this pair. Give every strategy the entire
retained word before asking its question. Allow independent windows
with the question depending on all previous observations.

I expect a length-independent lower bound of order t⁻⁴ windows. Bound
the ratio of the two coordinates on either side of a gap by the small
fixed point of z ↦ 2t/(1−2tz). Conditional on a word the strategies then
see two nearby binary probabilities. Bound their relative entropy by
Taylor's theorem using the worst variance over the allowed interval.
Compare the total to the binary decision divergence at errors 1/20.
Check the bound using exact rational overestimates of the fixed point
by rounding upward to 12 decimal places. Lower bound log(19) by 2.944
and justify the rounding. Any failure of the ratio or information bound
retires the quantitative conclusion.

For an achievable comparison on the same pair use just two marks and
their one check. Try a signed score using the two marks and the centered
yes indicator. Use the midpoint of the two expected scores as threshold
and a bounded-variable tail inequality. Round log(20) up to 3. Report
the sufficient sample size and the necessary one separately. Two known
channels have a simpler decision than a general mixture. No field data,
tuning, stochastic simulation or empirical power claim.
