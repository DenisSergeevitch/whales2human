# Can three verified gaps distinguish a mixture that two cannot?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question before checking the derivation

Two sensor lists may miss a start together or record its role
incorrectly. Suppose the mechanism and the actual tendency to
alternate can both vary between windows. Can some windows have
excess alternation and others excess persistence even though **all**
observations with one or two perfect gap checks also fit a population
with excess persistence alone?

This is a proof audit on constructed laws. I derived a candidate
formula and designed the examples below before writing this plan.
No new numerical or enumeration check has been run. No recordings,
individual identifiers, acoustic classes, listeners or interventions.
A true role is a binary model state. There is no assumption identifying
an animal with either state. No translation or discovery milestone.

* [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
  studies the realized score s−2ab/n, for s adjacent changes and
  counts a,b of the two roles in a block of length n. Under an
  irreducible stationary binary chain on a fixed unselected true
  block of length at least three, its expectation has the sign of
  excess switching. Check the bridge in
  [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
  again on our examples by exact enumeration. This expectation
  is different from any claim about a specific repaired list.
* [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
  and #4031 recover signs under homogeneous recording models. In
  #4031 one needs both endpoint marks with one verified adjacency
  bit for arbitrary transition-dependent errors. [#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094)
  treats gap checks themselves as fallible with extra assumptions.
* [#4102](https://github.com/DenisSergeevitch/whales2human/pull/4102)
  detects mixtures from timing under retention depending on the
  arriving state. It motivates using differences and their products.
  The sign of the retained transition eigenvalue can now disagree
  with the true one. We use **no timing information**. A partial
  count of empty gaps, pooled over windows, need not work.

## Model

Sample one regime per window, with any mixing law. Conditional on it,
use stationary retained indexing, preserving the regime over the whole
window. No selection by time, call type, available detections or length
in seconds. The true chain has two states and transition matrix P,
irreducible. At every transition independently conditional on the path,
either all detectors miss, with joint transition matrix F, or one
finite mark x is recorded, with joint matrix D_x. Their sum is P.
One mark can encode both detector outputs, including absence from one.
No independence between devices or between error and role is assumed.
Combine and order detections correctly, with no extras. Assume eventual
detection from either state and unique stationary retained law.

Write R=I−F, M_x=R⁻¹D_x and Q=sum M_x. Let w be the stationary row
for Q, and q=tr(Q)−1. For a prespecified binary mark score X, write
M=sum X(x) M_x. At any checked gap learn if its retained endpoints
were adjacent among true starts. Keep both marks and the joint pattern
of checks **within the same window**. This answer is exact and may
not be inferred from silence on another instrument.

Target λ=tr(P)−1. Negative means more changes than independent draws
at the same stationary proportions, positive fewer. Allow q=0. The
contrast may vanish if a mark carries too little information. Abstain
on invisible components. Do not equate any recovered weight with a
time fraction or a biological prevalence.

## Proposed decisive test

Try to prove that for C=M Q−Q M, U=C² and
V=U−C(I−Q)R C, one has

    w U^(4−j) V^j 1 = k^4 λ^j,     j=0,1,2,3,
    k = −(1−q)² [ w M M 1 − (w M 1)² ].

Use the eigenbasis of Q and the fact that inserting R before a
recorded-mark operator imposes an exact adjacency check. Show that
these are statistics on at most 19 retained starts with at most
three verified gaps per contributing window. If the expansion needs
alternative audit positions, assign them randomly before observing
any results. No stopping based on marks. Derive a bounded statistic
and a conservative simultaneous uncertainty rule for independent
windows. Report if the numerical cost makes it impractical.

For pooled moments m_j, test for both signs by checking whether the
symmetric matrix with rows (m_1,m_2) and (m_2,m_3) is indefinite.
Predict sufficiency for any mixing distribution and necessity with at
most two distinct visible λ values and no invisible mass. Check if
including zero as a third value changes this. A nonnegative determinant
alone is inconclusive for unrestricted mixtures. Construct an explicit
failure there. Try to recover the two visible values via the moments
without claiming their prevalence. Test extension to finitely many
values by a higher-degree construction if supported.

## Counterexample and checks

Use Q with every entry 1/2, M for mark one with rows (2/5,1/4) and
(1/4,1/10), M_0=Q−M. For parameter λ let F have constant row sum
1/4, equal diagonal entries and second eigenvalue λ. Put D_x=R M_x.
Compare mixtures of λ in units of 1/32.

- A uses −1 and 2 with weights 1/3 and 2/3.
- B uses 1/2 and 5 with weights 8/9 and 1/9.

Check all matrices for admissibility. I predict identical marked laws
for every length with at most two checked gaps, including adaptive
audits based on the marks and earlier answers, yet opposite answers
to whether both signs occur. Prove the all-length statement and verify
every marked word and answer through length six. Test whether any
specific three-check event separates them and whether the proposed
matrix actually diagnoses the two mixtures. Use exact arithmetic.
No data-dependent selection of X. These examples use the listed mark
itself. Test the invisible case by a mark independent of the transition.

Independently verify all four identities by expanding signed window
events through the original transition and audit probabilities, without
using the predicted formula. Test asymmetric chains with off-diagonal
probabilities independently 1/4 or 3/4, miss probabilities by transition
00,01,10,11 of (1/4,1/2,1/2,1/4), (1/2,1/4,1/4,1/2) or all 1/2.
Conditional on registration set the one-mark probabilities to
(1/5,3/5,4/5,2/5), to (4/5,1/5,4/5,1/5) or all 1/2. Include
the counterexample family and compare with a second implementation.
Require exact agreement. Check the finite-block expectation by
enumerating all true paths of lengths 1 through 9 for the four mixture
components, including the zero cases for lengths one and two. A
failed equality, invalid law, non-observable contrast or counterexample
to either sign implication defeats the corresponding prediction.
Preserve any failed attempt.

Real errors depending on earlier history, spurious starts, incorrect
matching, selection of window boundaries and multiple regimes within
one window can all invalidate this identification. The next useful
measurement would be a calibrated way to verify several intervals
in the same unselected windows. Synthetic probability identities
do not establish such verification or any observed alternation.
