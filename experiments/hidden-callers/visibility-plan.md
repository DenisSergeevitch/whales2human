# Which observation matrix distinguishes individual switching?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Supplement after the [signature check](signatures.md) and field
calculations. This records an algebraic extension and proposed
examples before numerical verification. No further field comparisons.

Consider a positive finite-state Markov chain of speakers. Each event
is recorded with positive probability depending on the current state.
Given recording, a joint report is drawn from the corresponding row of
a known probability matrix B. Draws depend only on present state and
are independent across events conditional on the state sequence.
No false marks or ordering errors. Observe consecutive detected reports
and a representative linked bit of actual adjacency, as in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).

* With true stationary frequencies known, test whether full row rank
  of B is necessary and sufficient for a universal sign guarantee on
  both scales in [the earlier plan](signatures-plan.md). Seek failure
  even for distinct rows of B and full gap counts if rank is deficient.
* Without known stationary frequencies but with full row rank of B,
  derive the unidentified directions in inverse capture probabilities.
  Check whether overall coverage remains fixed, whether nonsingular
  transitions are necessary, and whether a null direction may hide
  opposite individual signs even with every gap size reported.

We already have candidate matrix identities and examples for three and
four states. Check them with rational arithmetic, positive transitions,
stationarity, identical observations and both signs. A failed universal
implication or a mismatch in the constructed laws defeats the respective
claim. Include limitations and separate known B from inferred B.
