# Follow-up on a full observed-law collision

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Dated extension to [common-plan.md](common-plan.md). The common-clock
formula and the earlier counterexamples are known. One construction
matched the entire reported law but changed the law of true intervals.
Another matched the marginal iid true interval law but verified equality
only of mixed first moments. I derived the following stronger symbolic
candidate after those calculations and have not yet scored it.

Let U be symmetric stochastic with diagonal 3/5. Let A have both rows
summing to zero, off-diagonal 1/4 and diagonal −1/4. Let J be diagonal
with entries 1/2 and 1/3. Write h(z) for the generating function of a
geometric waiting time on positive integers with probability 1/2.
Use independent detection conditional on each transition in both models.

* First system. True kernel P = U+A. Detected transitions D = U J,
  all others missed. Independent true durations with generating
  function h.
* Second system. True time-weighted kernel
  V(z) = h(z) (I−h(z)A)⁻¹ U. This is a joint law of next role and
  true duration given the current role if every coefficient is
  nonnegative and V(1) stochastic. Detect with J on arrival. Conditional
  durations come from V(z) divided entrywise by V(1).

Test exact positivity for every positive duration, equality of
the **entire** observed role and timestamp law, equality of
the true iid sequence law h and of registration fraction ρ. Check
whether the second eigenvalues are of opposite signs, while c2,c3,t
are nonzero. Use the algebraic factorization

    I−h(A+U(I−J)) = (I−hA)(I−V(I−J)).

For entrywise positivity try the two eigenvectors (1,1),(1,−1).
The first eigenvalue of V(z) should be h and the second
h/5 divided by 1+h/2. For reported gap products and timestamp noise
use the earlier checks and true duration means computed by
differentiation. Verify at least the first ten integer-time
coefficients of the observed renewal kernel recursively. Equal
observed laws require a stationary registered index in both systems.
Keep the previous checks even if this proposed construction fails.
