# Does one registration rate suffice for a transition-sensitive detector?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Independent review of the timing calculation of
[#4102](https://github.com/DenisSergeevitch/whales2human/pull/4102)
and the batch result of
[#4092](https://github.com/DenisSergeevitch/whales2human/pull/4092).
The derivation and construction below are known before coding.
No numerical examples have been evaluated by a program for this extension.

The existing [collision in this study](limits.md#the-stronger-rule-can-also-fail-if-registration-changes)
with unequal stationary roles, missed self transitions and paired
durations 3 or 1 is known. Its two roles have different conditional
mean gaps, but the true waiting times depend on the pair. Both the
counterexample and the calibration question below strengthen that
test under a common waiting law. Within each model the same law
applies to every transition. It can differ between models.

## What might break, and what might repair it?

Both proposed signs can agree even if the true sign is the opposite.
Test whether that remains possible with iid true waiting times within
each mechanism, strict positivity of both detection and loss for each
transition, informative moments in both studies and perfectly assigned
retained roles. The two mechanisms may have different waiting laws.
Neither mechanism has temporal memory in the recording process.

Then test whether calibrating **just the overall retained fraction**
ρ=P(a true start is retained) would restore the sign under an iid
true clock. Do not assume the transition-specific retention table known.
Earlier work treated informative marks, direction-sensitive durations,
extra adjacency checks or role-dependent retention. Here there need
not be any marks. No animal claims or empirical tests.

## Proposed identification argument

One stationary irreducible two-role Markov regime, fixed throughout.
For each transition register the arrival independently conditional
on its source and destination, with arbitrary fixed probabilities.
Use F for misses and D for detections including transition probability,
P=F+D, Q=(I−F)⁻¹D, and λ and κ for second eigenvalues of P and Q.
Require eventual registration and irreducible Q. True gaps are iid
positive with finite mean μ, independent of all roles and recording
variables. Allow independent iid bounded errors at timestamps and a
constant positive scale preserving order. Sample six consecutive
retained starts at an unselected stationary retained index.

Use the plain reported gaps Y_i indexed from zero, m=E Y_i,
c_l=Cov(Y_0,Y_l) for l=2,3 and t=E[(Y_0−m)(Y_2−m)(Y_4−m)].
Predict that when c_2 and c_3 are nonzero, setting

    κ = c_3/c_2,   g = c_2/κ,   h = t/c_3,
    χ = κ(1−κ) m² / [m(κm+h)−g]

gives λ=1−ρχ. Prove the formula or find a counterexample. Check
the identity via the weighted retained kernel B=μ(I−F)⁻¹ Q and
trace((I−P)/μ). Specifically check the use of nonadjacent gaps to
remove endpoint errors and the role of the sampling convention.
Test the case of uncertain ρ and what happens for hidden modes with
g=0, κ=0, or if true durations vary with transitions.

## Falsification checks

1. A balanced chain with λ=−1/4 detects by the new role with probabilities
   1/2 and 3/4. Gaps have geometric law with success probability 3/5 on
   positive integer multiples of a time unit. Compare to F′=2I/5+3F/5,
   D′=3D/5 with deterministic unit gaps. Test equality of complete
   observed time and role laws, checking κ=−3/22 and opposite λ. Include
   a common clock error ±1/4 with equal probabilities. Check whether
   both the timing and count approaches retain informative observations.
2. Verify the proposed formula in rational arithmetic for a grid of
   transition-dependent loss laws. Use transition probabilities
   P(0,1),P(1,0) in {1/4,1/2,3/4} and detection probabilities in
   {1/4,1/2,3/4} separately on all four steps. Use deterministic unit
   true durations and independent ±1/4 timestamp shifts. Evaluate
   raw moments using a separate state for the clock shift and compare
   to the true eigenvalue wherever denominators permit. Record counts
   of blind cases, sign reversals, ties and any errors.
3. Seek exact failures when the true gaps depend on the pair, when
   windows pool different regimes or when no informative lag moments
   are available. Explore whether an independently calibrated mean
   duration or a weaker independence assumption suffices. Separate
   necessity from sufficiency and retain model failures.
4. If the time moments alone are blind, try replacing both outer gaps
   by an informative retained mark contrast X. Use independent timing
   and reporting noise. Estimate κ and lag-one mark covariance g_X
   from the count laws of #4092, allowing the ordered alternative
   of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
   Additional observations need a mark at retained index i, the plain
   gap from i to i+1 and a mark at i+2, in this order. The middle
   transition contributes a gap only. Test whether the two pair
   covariances multiplied together and divided by g_X recover g
   and the centered triple divided by g_X recovers h. Try perfect
   retained marks in the blind clock example. Distinguish an independent
   external calibration of the retained fraction from deriving one
   under a stronger two-list design. Do not treat marginal count
   histograms as ordered joint observations.

This is a population identification question, with deliberately
constructed laws. No inference from finite noisy samples or observed
histograms is claimed.
