# Can a common alternating regime hide even when every gap is checked?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory mathematical plan before calculation. The construction below is a
candidate proof sketched in advance. No held-out recordings, trained detector
or claim about how often animals alternate. No external data or contact.

## Question and scope

In [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
the expected excess of changes over shuffles at fixed counts in an unselected
stationary true block of length at least three has the opposite sign to the
nontrivial eigenvalue λ of its two-state transition matrix. With missed calls
and wrong labels use the channel of
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
The [finite-level proof](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md)
of [#4245](https://github.com/DenisSergeevitch/whales2human/pull/4245)
gives a way to ask a few adjacency questions when the number of
distinct visible λ values is bounded. I read these results. A preliminary
unpublished calculation with a few weighted moments also suggested
one-sided tests. Here drop **all** bounds on the number of regimes
and levels. Ask for the largest share that can escape detection, not
the locations of the levels. Consider both ordinary window frequencies
and frequencies weighted by the observable construction in #4245.
The two can disagree when the labels are nearly uninformative.

One unit is an independent draw of a regime followed by a window from
its stationary retained process. Work with the exact law, so within-window
dependence stays intact. The binary source has transition P = F + D0 + D1
with missed steps F and retained marks D0, D1. No insertions, false
adjacency answers, merged events, changes of regime within a window,
outcome-based selection or timing information. Require eventual retention
and irreducible retained Q = (I−F)⁻¹(D0+D1). Set M = (I−F)⁻¹D1, wQ = w.
Restrict the share to regimes with h = wM²1 − (wM1)² nonzero, of positive
total probability. Assume |λ| ≤ b < 1 and 0 < γ ≤ b.
Null has no visible λ < 0. Alternative has visible share at least α
at λ ≤ −γ with the remainder unrestricted. A window of N stored marks
allows at most k distinct gap checks, each returning whether the bounding
marks were consecutive true events. Include answers of either sign and
adaptive choices. No oracle selecting by hidden regime.

## Predictions and attempted refutations

1. For the weighted share, set H to the least odd integer ≥ k ≥ 1 and
   use the sum over three scores in (1) of the finite-level proof with
   exponent H−1, common across orders 0 to k. Try to show that the
   sharp critical share is 2/(1+T_k(1+2γ/b)), T the Chebyshev polynomial
   of the first kind. Predict strict separation above this value with
   N = 2H+k+5 marks and exact agreement at equality even for unbounded
   length. Seek a counterexample by interpolating at alternating extrema
   and realizing the resulting laws with the same retained process.
   Test whether every adaptive transcript really is polynomial of degree
   at most k in that construction.
2. Ordinary conditional share may be almost one yet remain indistinguishable
   from zero for **every prescribed finite N**, even k = N−1. Try to build
   an exact witness with all components visible via a second interpolation
   in squared label strength tending to zero. A proof only for invisible
   regimes or approximate agreement fails. Test the endpoint α = 1.
3. With the family of laws at all finite lengths, still k checks per
   window, try to recover the ordinary threshold from the weighted one
   by using arbitrarily long tails to estimate weights. Check periodicity,
   very small weights and dependence on the checked prefix. Distinguish
   this population statement from a single finite design. Explore what
   a uniform lower bound on visibility buys if the argument works.

## Verification and decisions

Give explicit stochastic matrices in the original coordinates and prove
nonnegativity. Use exact rational arithmetic for b = 1/2, γ = 1/4 and
k = 1, 2, 3. Check all short binary words with every allowed pattern of
checked gaps through N = 4, including negative answers. For ordinary
share use α = 99/100 and N = 4 with every gap known. Compare with
the next moment or a longer window where possible. Supply a reusable
threshold calculator, an independent check of the weighted statistic on
channels outside the constructed family, and a standard-library replay.
No random seed, multiple testing, date imbalance or statistical error
bars apply to these exact claims.

Report each prediction separately, retain any failure and restrict each
theorem to the proved domain. A difference of moments alone cannot prove
necessity for a full experiment. Exact equality of laws does not diagnose
a missed call in a particular recording. Strong dependence within dates,
unverified event boundaries, reversals of labels, echoes counted as starts
or different animals in the same class may invalidate application.
These tests can guide acquisition of independently checked gaps. They
cannot establish interaction, meaning or advancement of translation.
