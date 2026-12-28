# Can unordered batches determine the entire ordered mark process?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Supplement to [the initial plan](plan.md). The following argument
was sketched while preparing that study, before evaluating any of
its examples. The primary tests and their thresholds are unchanged.
This extension concerns exact distributions. The finite decision
in the first plan still tests one prespecified binary contrast only.

## Question

Use the stationary two-state retained model and the complete batch
membership assumption of the initial plan. Record a histogram over a
finite alphabet in each batch. Does the pair of histogram laws at
**any even length n ≥ 2 and a longer length m** determine the
probability of every chronological retained word up to joint time
reversal? Can the ambiguity occur with only two mark types? Is there
a finite exact check of whether any admissible hidden model exists?

The [operator analysis in #4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
starts from ordered information. Here every order within each batch
may have been lost. The underlying word probabilities are distinct
from the actual permutation, missing events and true roles. We do
not seek any of the latter from counts alone.

## Proposed route and possible failures

* In a basis with Q diagonal, a centred mark function has first
  diagonal entry zero. The other diagonal entry h is linear in
  the function, and g is a product of two linear forms. Test if
  the quadratic and cubic coefficients of the complete batch
  generating polynomial are g L_m(κ) and g h L'_m(κ).
* Try to prove strict monotonicity of L_m/L_n when n is even,
  including m odd and the endpoint κ = −1. Classify sign
  ambiguities for odd n using second moments only. A single
  counterexample invalidates the corresponding generalization.
* If g is a nonzero polynomial, determine h and factor g.
  Check whether multiplying the factors by reciprocal constants
  leaves all ordered word probabilities fixed and whether swapping
  them implements reversal. Treat vanishing g and zero derivative
  separately. Do not select a contrast from finite data.
* Seek a necessary and sufficient population check by asking for
  two possible endpoints of the latent predictive coordinate.
  Verify that for both endpoints and every mark the mass is
  nonnegative and its weighted updated coordinate lies between
  the corresponding weighted endpoints. If this succeeds, build
  a hidden transition model. Check the original count laws cell
  by cell. A failed search on a grid cannot prove infeasibility.

## Finite controls

Use rational arithmetic. In addition to the initial binary cases,
use three marks a,b,c. At retained transition i→j report a at
(−,−), b at (−,+) and c otherwise. Set P(−,+) = 1/4 and
P(+,−) = 1/2, without misses. Compare the reversed process as
well. In a separate degenerate control use alternating true states
with exact labels. Check lengths (2,3), (2,4), (4,7) and (4,8)
and every word of lengths 1 to 7, by a second route independent
of the factor recovery. Require equality in each cell up to the
same reversal for the whole process. Check at least one invalid
pair of input tables, including the possibility of a failed
positivity constraint even with valid low-order equalities.
Report whether an observable direction is lost and what new
observation would separate the rivals. No biological data or
claims, no change to the original power calculation.
