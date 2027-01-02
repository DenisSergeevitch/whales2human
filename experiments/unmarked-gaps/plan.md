# Can timestamps alone reveal two opposite switching regimes?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## What the analyst would have

Only the reported start times of calls within each window. No assigned
caller labels, additional detectors, matched references or counts
of missing starts. The question is whether **both** excess switching
and excess repetition occur across regimes. Each comparison is to
independent draws at the true stationary role shares of that regime.
The scientific rival is a single sign with heterogeneous rates and
registration, including changes in cadence between windows.

This extends the known two-state covariance identity, not a claim to
have discovered geometric autocorrelation. [#4092](https://github.com/DenisSergeevitch/whales2human/pull/4092)
uses mark histograms in complete batches and [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
uses informative source marks. [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
and [#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
address observation depending on both roles. Here missing starts
themselves may make time informative. [#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
warns that a hidden clock can also mimic switching. A signal in the
timestamps cannot name a source, show hearing or establish a response.

The lag-ratio idea, a signed moment matrix and the symmetric toy
regimes were derived in outline before this plan. No numerical examples
have been evaluated for this test. This is a mathematical study with
synthetic falsification checks. No recordings, biological thresholds,
train/test split or population prevalence claim.

## Model

Each independent draw selects a regime with a fixed but unknown mixing
law. Inside a window start at an unselected stationary retained index.
Require complete windows of consecutive retained starts, irrespective
of their clock duration. True roles follow an irreducible stationary
two-state Markov chain P with second eigenvalue λ. Given the role path,
retain each start independently with fixed probability r_j in (0,1]
according to the new role. Keep chronological order, no extras or
duplicates. Conditional on the path take independent positive durations
between true starts, independent of registration. For the primary claim
their laws on i→j and j→i agree. They may depend on the pair and regime.

Use the gap Y_i in observed time units and score X_i = 2^(−Y_i).
Allow iid additive errors of recorded start times within a regime,
independent of the roles and gaps, bounded so order is preserved and
all observed gaps are positive. Allow arbitrary constant origin and
positive clock scale per regime. Compare also the plain elapsed gap
as a score if second moments exist. Gaps that share a timestamp share
measurement error. A change of error law or regime inside a window is
outside the design.

## Predictions and tests

Set Z_i = X_i − X_{i+1}. Use equal window weights, one product per
offset and the same number of starts for all offsets. Define

    m_j = −E[Z_0 Z_{j+2}],   j = 1,2,3,4.
    H = [[m_1,m_2],[m_2,m_3]].

Nine retained starts are sufficient for all four moments. Predict
that m_j are powers of the retained second eigenvalues κ averaged with
a common nonnegative weight, and κ has the same sign as true λ.
Prove the assertion or give an admissible counterexample. Establish
when the weight is zero. Test the specific prediction of positive
weight under iid true durations, λ nonzero and unequal detection.
Include constant retention, zero λ, strict alternation and equal
roles as controls. Derive a single-regime sign and ratio test and a
test for whether **both signs must occur** even if every reported m_j
is positive. Separate an impossibility result from a one-sided screen.

In the special case of two informative nonzero distinct regimes, test
whether four moments identify both κ values and their weighted masses.
Attempt to match the first three moments with distinct pairs of
opposite-sign regimes. If a collision requires more than two regimes
or unequal unknown observation noise, describe it. Do not equate
moment weights with regime probabilities.

### Frozen numerical examples

Use balanced true chains with λ = −1/2 or +1/2, retention (1/2,1),
all true gaps three units, and independent timestamp shifts of −1 or
+1 with equal probability. Take the positive regime with probability
3/4. Use rational arithmetic. Include both λ=0 and λ=−1 at that
retention and repeat the two interior chains with equal retention
(1/2,1/2). Evaluate the bounded and plain scores, with and without
jitter. Check whether a raw adjacent-gap covariance or its lag ratio
would reverse a correct decision. Check both recovered roots and the
determinant of H. Independently sum over numbers of missed starts with
a tail bound, or use distinct first-step and renewal calculations
on all examples.

### Falsification

1. Permit time direction in the interval law. Use λ=1/2, full coverage
   and gaps 3 on a repeat, 1 or 5 on changes in opposite directions.
   Omit jitter. Check whether a single regime can reverse the lag
   sign, and whether a combination of same-sign regimes can falsely
   suggest both signs. Distinguish the sign of a raw moment from a
   ratio. Test whether a reversibility check alone can validate the
   premise.
2. Allow detection to depend on the previous role too. Seek two
   mechanisms producing identical **complete time laws** with opposite
   signs. Begin with the equal retained chain in the loss example of
   #4092 and examine start times explicitly. If restricted duration
   laws fail, allow duration to depend jointly on retention and role,
   clearly identifying which assumption changed.
3. Examine a single source with latent fast and slow activity or
   shared timing errors. Exhibit an exact rival if possible. No
   conclusion about the number or identity of callers.

### Finite observation cost

Each independent repetition is a window of nine starts. For the
bounded score try the two fixed witnesses (1,−5/2) and (1,7/2) through
their quadratic forms with H. Verify their orientation in the toy
mixture and control the probability of falsely asserting both signs
at 0.05 by a fixed-sample bound using |Z_i| ≤ 1 and independent windows.
Compute sufficient costs for 80% detection in the numerical mixture
or report no such guarantee. This is an illustration, not an optimal
bound. Do not count overlapping windows as independent observations.
A model or empirical inequality failure must be retained. No p-values
will be calculated for whale behavior.
