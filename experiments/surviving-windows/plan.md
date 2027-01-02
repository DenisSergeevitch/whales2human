# Does selecting long enough recordings change the sign of alternation?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory mathematical plan. Before scoring I sketched a matrix
reconstruction and possible counterexamples. These are predictions
to check. No field recordings or contact with researchers.

## Target and rival explanation

In a true stationary two-state block with at least three starts,
the expected change excess in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
has sign opposite to λ, the second eigenvalue of the transition P.
The [gap question](https://github.com/DenisSergeevitch/whales2human/pull/4005)
can address missed starts even with imperfect labels. I read
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
and the [fixed-length analysis](https://github.com/DenisSergeevitch/whales2human/pull/4245).
The [prevalence project](https://github.com/DenisSergeevitch/whales2human/pull/4399)
also assumes stationary retention and no outcome-based selection.
Here ask a different question about **one common regime**. What if
the recording can end at each real step and the analyst keeps only
runs long enough for a given statistic? A difference in survival of
a recording could imitate a different switching tendency.

Each independent recording begins with the same arbitrary distribution
over the two hidden states. P is a positive stochastic matrix for the
next true state before possible termination. For each transition i,j
let s_ij in (0,1] be the chance of continuing observation through it.
If observation ends the next step is not recorded. Otherwise the step
is missed, marked 0 or marked 1. Their joint transition matrices
F,D0,D1 sum to K with K_ij = P_ij s_ij. Assume I−F invertible, a
time-homogeneous mechanism and no added marks or order errors.
Consider constant s, then unknown multiplicatively separable s_ij,
then unrestricted s. λ refers to the continuing underlying source.
Starting in stationarity is unnecessary for observing the experiment.

## Observations and tests

Include every run reaching two retained marks. H is the 2 by 2 table
of first and second marks. G gives the same cells jointly with the
truthful answer that the first two retained marks were truly adjacent.
T contains the first and third marks in runs reaching three. **Use
the number reaching two as denominator throughout**. No conditioning
on a later end when collecting H or G. Only one gap needs to be
checked per included run. No check by an observer who already knows
which hidden transition occurred. Abstain if H has rank below two.

1. Try to recover K up to similarity with H, G and T. Predict
   identification of sign under separable survival, and of λ itself
   under constant survival. Use trace, determinant and an expression
   without division for sign. Check nonstationary starts explicitly.
2. Remove the fraction reaching three. Try to match **all** mark
   and gap laws conditional on attaining each prescribed length, with
   opposite true signs. Use F = f I, f = 1/5, and retained transition
   Q = (I−F)⁻¹(D0+D1) equal to a times a symmetric stochastic matrix
   with eigenvalue −1/2, a = 1/4 or 3/4. Use truthful endpoint labels.
   Also try to remove the third mark entirely or replace linked gap
   answers by only their pooled rate, one change at a time. Require
   full rank and positive continuation in the counterexamples.
3. Drop separability. Try to construct the same K and complete
   experiment with opposite true signs. For a known bound C ≥ 1 on
   the survival cross-product ratio and its reciprocal, try for a
   sufficient sign test in terms of tr K and det K. Check tightness
   on symmetric K and limitations imposed by the requirement s ≤ 1.
4. Verify the reconstructions against direct paths in physical
   coordinates for rational examples. Enumerate retained words and
   all binary gap answers through five marks for the common conditional
   law. For the sign check use at least one channel of each sign and
   one neutral channel. Include a singular table and a nonseparable
   counterexample. Verify that K = P entrywise times s and all three
   outcome matrices are nonnegative. Provide standard-library replay
   and a reusable check for integer counts. Investigate uncertainty
   from the count denominator before proposing a field analysis.

A sign error on an allowed channel refutes the recovery claim. Any
observable difference defeats the corresponding counterexample.
Keep failures separate. No significance testing on recordings, trained
parameters, hypothesized individual recipient or forecast of behavior.
Unknown regimes, shared dates, time-varying registration, terminal
censoring of a mark in progress, clock errors and echoes may each
invalidate this model. Consult the [chance guide](../../theories/current/chance-summary.md)
before interpreting excess over a shuffle as evidence of response.
