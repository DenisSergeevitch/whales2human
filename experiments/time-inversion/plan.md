# Can average waiting times replace independent detection?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory mathematics.** This is a plan before searching for
numerical examples and checking the formulas independently. I have
derived a candidate matrix inversion and a way to try to build
indistinguishable waiting-time laws. I know the identification and
counterexamples of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and the time-only sign tests of
[#4102](https://github.com/DenisSergeevitch/whales2human/pull/4102).
I do not know the quantitative separations achievable by the new
construction. No recordings, external data or simulations.

## Which uncertainty matters?

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
compares changes with random order at fixed counts. In a stationary
two-role process, true change probability divided by that of independent
draws with the same shares is one minus the nontrivial eigenvalue.
The population question here is the **actual fraction of changes on
true steps**, not just the sign of that eigenvalue.

#4005 identifies the true fraction from a sequence of detection marks
under independence of the two observers within state. Without this
independence the same order law and pooled coverage can conceal
different rates. #4102 can find opposite signs in mixtures from clock
readings alone under its conditions. Here both clocks and marks are
available in one regime. Can the times replace both independence
and a third reviewer? How much does that answer depend on the
direction of the timing relation?

## Objects and measurements

* Index true starts by a stationary, irreducible two-state Markov chain
  with all four transition probabilities strictly positive and full
  rank. At each true start record a mark naming which observers logged
  it. A missed start is absent on both lists. Allow arbitrary dependence
  of the observers on that start. Require positive retention by state,
  distinct conditional distributions of the three nonempty marks, no
  false starts, exact linking and order. The marking rule depends only
  on the current state and is independent across starts given the chain.
* True durations are strictly positive with finite mean. Given the
  chain they are independent across steps and independent of the
  observations. Their law depends only on the two states bounding
  that step. The elapsed time across a recorded gap includes **all**
  underlying steps. No censoring. Take windows at stationary retained
  indices, without conditioning on their duration or composition.
* Observe the exact distribution of three consecutive nonempty marks
  and, for each ordered pair of consecutive marks, the mean recorded
  time multiplied by the probability of that pair. No state labels.
  Compare also knowing the true pooled retention fraction. Test
  extensions to a common clock scale and additive timestamp errors of
  conditional mean zero preserving order and eligibility.
* This is a measurement question. No time of forecast, listener,
  biological target, response horizon or population transfer to
  recordings. Misses depending on the preceding gap, false positives,
  multiple regimes and timing-dependent window selection are outside
  the test.

## Competing timing restrictions

1. The conditional mean duration depends only on the state at the
   **start** of a true step. Compare the analogous restriction at
   the **end**. Derive and check point recovery given the direction.
   Only means need satisfy the restriction. Use the triple-law argument
   from #4005 to recover the retained transition Q and the conditional
   nonempty mark distributions up to exchange of role names. Recover
   the retained time-weighted transition H by undoing the two emission
   matrices. Try Q⁻¹ H Q⁻¹ and compare its off-diagonals to Q⁻¹.
   Use diagonals to recover retention by role, then the original chain.
2. One of those restrictions holds but its direction is unknown.
   Predict at most two answers from the measurements alone, and test
   whether knowing pooled coverage forces one switching fraction. Seek
   equal **complete** retained laws with different switching fractions
   when coverage is unavailable. Try exponential waiting times. A
   numerical match at finitely many transform values does not suffice.
3. Allow the conditional mean to be the sum of an origin effect and a
   destination effect. Equivalently, the four means are positive and
   the sums along the two diagonals agree. Determine the feasible
   candidates, especially with known coverage. I expect at most two
   answers with coverage yet genuine ambiguity even if the complete
   joint law of all consecutive recorded times and marks is supplied.
   Try inverting a common affine matrix polynomial as a function of
   Laplace frequency. Verify that every candidate waiting-time
   transform is a probability law. Check rates, coverage and true
   switching as exact fractions. If that construction fails, give
   the weaker result the proof supports.

## Checks and reporting

Use exact arithmetic on constructed examples with distinct, interior
mark distributions and nonidentical retention probabilities. Check
the recovered rates from observed arrays, including an asymmetric
chain on each side of zero. Compare a separate direct sum over missed
runs with a certified remainder or a direct forward symbolic
calculation. For any indistinguishable pair check the full matrix
identity by polynomial coefficients or symbolic reasoning, all
positivity conditions, and invariance to exchanging state names.
A valid pair differing in switching probability refutes point
identification in its class. Also report whether a separation of
at least 0.05 is reached, keeping any smaller witness if not.
A search failure proves no impossibility. Explain which conclusions
require untestable assumptions and why finite noisy moments may be
insufficient. No estimate from existing whale data is planned.
