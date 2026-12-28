# Can an apparent cycle among three roles survive unequal detection?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

## What the question means

Three local source roles are fixed before analysis. Compare direct
ordered transitions 1→2, 2→3, 3→1 with the reverse directions. An
apparent cycle can arise when a fourth source is inaudible, certain
pairs are easier to retain, or a common signal drives different
responses. We ask about the direction of a pair statistic. We cannot
infer communication, hearing, identity or a recipient response.

[#1852](https://github.com/DenisSergeevitch/whales2human/pull/1852)
and [#1805](https://github.com/DenisSergeevitch/whales2human/pull/1805)
consider time direction in call classes. [#3807](https://github.com/DenisSergeevitch/whales2human/pull/3807)
conditions on adjacent counts. [#3753](https://github.com/DenisSergeevitch/whales2human/pull/3753)
shows sensitivity to sender assignment. [#4051](https://github.com/DenisSergeevitch/whales2human/pull/4051)
uses a role check in a full-rank ordered model. [#4092](https://github.com/DenisSergeevitch/whales2human/pull/4092)
shows what order loss can conceal. Here order must be reliable.

The [cycle criterion](https://arxiv.org/abs/1007.4282),
[quasisymmetry of tables](https://arxiv.org/abs/1403.0547) and
[conditional tests of paired comparisons](https://www.keisu.t.u-tokyo.ac.jp/data/2002/METR02-08.pdf)
are established ideas. No priority claim. All inputs below are
synthetic. The candidate bounds, examples, rank argument and
conditional test were sketched algebraically in advance. No
numerical evaluations or parameter searches have been run.
No recordings, forecasts, reference dates, train/test split or
independent biological replicates.

## Observation and primary prediction

Use a stationary sequence of true starts. Let q_ij be the probability
that one true start has role i and the **very next true start** has
role j. Take the positive 3×3 visible block of this table. It need
not sum to one. Define R(q) as q12 q23 q31 divided by q21 q32 q13.
For three exhaustive roles relate R to pair currents and distinguish
a pair test from full time reversibility.

Consider the ordered pairs between consecutive visible starts, keeping
repeats. A selected pair can be direct or contain an intervening
excursion through a single unseen fourth role. Let H be the normalized
joint table of true endpoint roles among selected pairs, B the
subtable with an excursion on the **same denominator**. Assume

    H−B = c (q_ij s_ij) entrywise,      c > 0,
    0 < s_ij ≤ 1,     1/Γ ≤ R(s) ≤ Γ,     sum B ≤ ε.

The s are direct-pair acceptance probabilities. They can differ
by direction. No separate symmetry assumption for selecting excursions.
ε is the fraction among selected pairs, not the true fraction of
hidden starts. Positive direct cells, correct links, chronological
order and a fixed population are required. No extra starts.
Check separately the stronger assumption of identical acceptance
for direct and indirect pairs with the same endpoints.

With m the smallest of H12,H23,H31, predict that a positive
direction R(q)>1 is guaranteed exactly when

    (1−ε/m) R(H) > Γ.

Prove or disprove sharpness in this observation model. Exchange
orientations for the reverse claim. Seek complete achievable ranges,
including ties, with an explicit stationary Markov construction using
at most one hidden role. Distinguish knowing selected pair probabilities
from knowing a full linked chronology. Test observability separately
for a fully reversible latent process.

Use H with rows (4,4,2), (2,4,4), (4,2,4) divided by 30.
Fix Γ = 2 and test ε = 0, 1/10 and 7/60. Try putting the full hidden
mass only on 1→2. Start the direct visibility factors at one except
a multiplier 2 on 1→2, permitting row rescaling to reproduce H.
Independently recompute the stationary law, seen return transitions,
direct table and selected H for each construction. For Γ = 8 check
whether a fully reversible process needs any hidden role. For Γ = 2
also try four independent equally likely roles with different
acceptance of direct and indirect pairs at the candidate threshold.
A single counterexample inside the asserted region defeats the bound.

## Does a common rhythm suffice?

For an arbitrary reversible stationary shared process, compare
memoryless conditionally independent role emissions with a response
using a lag. For independent fair binary inputs Z_t map consecutive
inputs 00 to role 1, 01 to 2, and 10 or 11 to 3. At each step
independently emit the assigned role with probability 4/5 and either
other role with probability 1/10. Compare all pair probabilities
with a Markov chain formed by row normalization. Check all triples
for a difference and explain what that can exclude. Also examine
the trace after hiding one role under full reversibility. A rejection
of one reversible null does not rule out common forcing in general.

## If the endpoint roles are noisy

Observe a three-valued label at each endpoint with one unknown row
stochastic confusion matrix C having diagonal entries above 1/2.
At each endpoint an additional binary answer has unknown role-specific
positive response probability r_i, distinct across roles. All four
outputs are independent conditional on the endpoints and selection.
Check whether the joint table H can be found from

    G = Cᵀ H C,       U = Cᵀ D H C,       V = Cᵀ H D C,
    W = Cᵀ D H D C,    D = diag(r).

Use the same probability denominator in all four matrices. Try to
recover Cᵀ D C^(−ᵀ) by mapping [G,Gᵀ,V,Uᵀ] to [U,Vᵀ,W,Wᵀ].
Treat ranks one, two and three separately, including what happens
to the cycle target if H itself remains unknown. Compare the
unaugmented rank with the augmented one. Use the main H and
rows (1,2,3), (1,1,2), (2,3,5) divided by 20, C with diagonal
4/5 and other entries 1/10, and r = (1/5,1/2,4/5).

Seek a failure without the extra bit. Start with rows (4,1,1),
(2,8,2), (3,3,12) normalized by their total. Take S equal to the
identity except first row (1−t,t,0) at t = ±1/20. Compare Sᵀ H S
and S⁻¹ C, checking all entries, orientation, and equality of G.
No finite claim from plugging reconstructed probabilities into a test.

## Finite decision on independently checked pairs

For independent identically sampled selected pairs, use verified roles
or a certified upper bound e on arbitrary wrong pairs. Suppose at most
k pairs are indirect. State exactly when this count guarantee holds
and account separately for its possible failure. Overlapping pairs
within one sequence do not supply independent trials.

For direct pairs write X for counts in the three forward cells and
Y for the corresponding reverse counts. Keep repeats separately.
Condition on X+Y, the repeat count, X₁−X₃ and X₂−X₃.
Derive a one-dimensional exact upper tail with odds Γ at the null
boundary. For the other direction exchange X and Y. Maximize the
tail separately over all possible corrections of up to e pairs
among the six cells and repeats, followed by up to k deletions.
Reject at 1/40 per direction and otherwise abstain. Require a
unique direction. Check both tails at Γ = 2 for X,Y equal to
(12,11,10),(3,4,5) and (9,8,9),(5,4,5), with no repeats, at
(e,k) = (0,0), (0,2), (1,2). For the first clean conditional
sample space compute power at selected direct odds 8, comparing
the clean rule to its conditional null size. Use exact arithmetic
and a second route through the finite counts. Keep all abstentions.
