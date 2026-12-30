# Follow-up plan · Shortest retained window at the minimum check budget

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

After the first results of T-4245, the lower example used 4r−2
retained marks and the general scorer used 10r−1. Separate work
after publication has already given a candidate proof for r=2 with
14 marks. The computations for that case, including a seven-mark
counterexample, are already known. We now have **two candidate
derivations** for a shorter construction, one giving the candidate optimum. This plan records them before
the following new numerical checks. It is not a forecast made before
the original study or before finding the candidate proofs.

Same conditions as in the [original model](plan.md). Allow multiple
regimes at each of at most r visible levels of λ. Use a fixed
consecutive window, with access only to its retained marks and up to
n=2r−1 checks at its **internal** gaps. No external history or timing.
Vary assignments across independent windows, independently of the
regime. The question is identification from exact probabilities.
For integer r≥2 predict the minimum worst-case length is

    3n+5 = 6r+2.

* Generalize the r=2 construction with A equal to M, Q−M or 2M−Q.
  Write g_i for the second diagonal entry of A^i in the Q basis.
  Use g_0^(n−3) (g_{n−1}g_{n+1}−g_n²). Remove each g_0 via
  a vanishing three-row Hankel determinant. Target n−1 strictly
  positive mark lengths totaling 2n. With the outer A factors and
  n gaps of type B=I−Q or T=B R B, the expected weight should be
  (1−q)^n h_A² det(A)^(n−1) times (1−λ)^j, j checked gaps,
  h_A=A₁₂ A₂₁. Prove the recursion, check all terms and compare
  to the target with exact rational arithmetic for r=2,…,7 on
  asymmetric and symmetric laws including invisible marks and
  singular cases. An illegal query, wrong weight, negative weight,
  failure of visibility or length overrun defeats that construction.
  The initial count omitted one Q per additional T. Before scoring,
  we corrected the span to 4n+2 for this route, optimal only if n=3.
  For n>3 use the following second approach to seek the optimum.
* Independently test the construction based on the commutator
  C=AQ−QA and AC+CA=tr(A) C, inserting det(A) I between
  successive checks. Predict span 3n+5 and possibly a different positive weight.
  Establish observability including the positions of all checks.
* For the converse use separating polynomials on alternating
  parameter levels tending to zero. Test the argument against the
  need to allow arbitrarily many regimes at a common level, both
  signs of the covariance and exact stationarity. Attempt independent
  degree arguments by counting visits to the second coordinate.
  Withdraw the lower claim if the separation or degree argument
  fails. Finite tests cannot establish the existential lower bound.

Retain the original 19-mark adaptive implementation for two levels.
A shortest window need not be efficient in number of samples.
The results concern constructed laws only. No new empirical material.
