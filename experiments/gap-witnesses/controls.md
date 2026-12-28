# Additional controls for T-4094

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Model and proof](proof.md) · [Examples that defeat recovery](failures.md)
· [Plan after those results](controls-plan.md) · [Source credits](../../SOURCES.md#s4094m-gap-checks)

## A channel tied to one role

Suppose A sensitivity can depend on the arriving role but never on
the previous role. B may vary with the entire transition. Keep the
[conditional independence assumptions](proof.md#one-channel-with-constant-sensitivity-suffices).
Let D be diagonal with A sensitivities. In the observable basis

    L_A = H D*,      C = L_B D*,       H = L_A C⁻¹ L_B.

If A depends only on the previous role, put T = R⁻¹ D R instead.
Then L_A = T* H, C = T* L_B and H = L_B C⁻¹ L_A. Both rules here
require invertible C. Constant sensitivity can work even with
singular overlap by the scalar method.

Which end matters. In the asymmetrical example let the two A
sensitivities be 1/3 and 3/4. Both correct orders recover the exact
adjacency table and λ = −1/10. In the arriving-role case, using the
wrong order gives −313/2255. In the previous-role case it yields
**+429/12235**, an apparent excess of repeats. These are formal wrong
inversions. They do not prove existence of a second valid model. The
rank-one B example makes both product rules abstain.

## Several independent channels with unknown transition effects

Here each additional channel can depend on both roles. Assume mutual
independence conditional on each missed transition, and the original
sampling and cross-step conditions. Keep the full bit vector per gap.
No match of individual findings is needed. Use every nonempty subset S
of channels to compute its no-find table N_S and inverse difference L_S.

Use inclusion-exclusion on these **operators**, not on the raw bits, to
form intersections among finds on the same missed step

    C_S = Σ_{∅≠T⊆S} (−1)^(|T|+1) L_T
        = [R⁻¹ (F ⊙ Π_{i in S} p_i)]*.

Here p_i is a matrix of success probabilities, ⊙ and the product
inside are entrywise. Define C_empty = H. The linear map

    X ↦ V⁻¹ R⁻¹ X V

is invertible on K × K matrices. Thus the K² entries of C_S are the
same invertible linear transform of the K² entries of F times the
corresponding products of sensitivities, **for every subset**.
The transform is unknown but fixed.

Take channel 1 as reference, used only if its success probabilities
are strictly positive. Adding it to any subset without it acts on
vectorized C_S by one unknown invertible matrix W, conjugate to the
diagonal matrix of its K² rates. This includes adding it to the
empty subset. To solve for W choose K² linearly independent columns
vec(C_S) with S nonempty and excluding 1. Put these into B. In the
same order put vec(C_{S∪{1}}) in D. Require both invertible. Then

    W B = D,          vec(H) = B D⁻¹ vec(C_{1}).

Check the remaining columns against the same rule. Nonzero determinant
here is an observable sufficient design condition. For instance, a
structurally impossible transition gives a zero component in every
untransformed column, defeating this full-rank construction. It imposes
no lower bound on the channels needed under other designs. Solving this
linear system also avoids assigning physical identities to the hidden
coordinates.

In the two positive [heterogeneous rivals](failures.md#both-channels-can-be-independent-and-still-fail),
add channels C and D with the rates in the [plan](controls-plan.md).
In A, B, C, D bit order, masks 2, 4, 6, 8 give a basis in both models.
The new tables now distinguish the rivals. All 12 no-find tables that
use either new channel differ. Both reconstructed adjacency tables
match the truth and the two answers are −1/20 and 4261/262400.
Repeating B's rates in both new channels with independent draws
gives rank two in these examples. The procedure declines to decide.

## How accurate would the two-channel tables need to be?

This section returns to the constant-A design. The supplied
[interval calculation](interval.py) uses two marks and a simultaneous
absolute error ε on each of 20 cell probabilities. It propagates
closed rational intervals through two-by-two inversions. For every
nonzero denominator interval excluding zero, intersect C_ij/(L_B)_ij
with the possible A sensitivities. For a denominator interval
containing zero, check that it can be consistent with C_ij. Stop if
any required inverse may be singular, the constraints contradict
each other, or a or λ might be zero. The program can enclose λ even
when model validity has not been established externally.

Compute the determinant ratio for λ after multiplying both numerator
and denominator matrices by a, giving L_A + aQ* and L_A + aI.
A second enclosure left-multiplies both by N_A and simplifies the shared
part N_A L_A = G−N_A. Intersect both enclosures with [−1,1].
Each operation encloses all admissible population values, so a strict
sign applies uniformly on the input box under the assumed design.
There is no assertion that every point in that interval is attainable.

The table reports the first useful ε in 0.1, 0.01, …, 10⁻¹² **centred
on the exact probabilities**. Every exact fit was also checked at zero
width. Shifting each individual input by ±ε, 40 cases per decisive
row, still enclosed the original fit. Identical rows for the two
dependent rivals share the same observables.

| Generating case | True λ | Constant-A fit | ε | Sufficient iid triples for this width |
| --- | ---: | ---: | ---: | ---: |
| Asymmetric | −1/10 | −1/10 | 10⁻⁷ | 3.5 × 10¹⁴ |
| Rank-one B | −1/10 | −1/10 | 10⁻⁷ | 3.5 × 10¹⁴ |
| Balanced | −1/10 | −1/10 | 10⁻⁵ | 3.5 × 10¹⁰ |
| Balanced | 1/10 | 1/10 | 10⁻⁶ | 3.5 × 10¹² |
| Dependent, diagonal | −1/8 or 1/10 | 0 | none | — |
| Dependent, positive F | −2/13 or 1/16 | −1/29 | 10⁻⁵ | 3.5 × 10¹⁰ |

For this calculation one independent unit is a stationary triple
of retained marks with both checks on its first gap. Each entry is
the mean of binary indicators. The [Hoeffding bound](https://doi.org/10.1080/01621459.1963.10500830)
and a union bound give error at most 40 exp(−2Nε²), below 5% when
N ≥ 7/(2ε²). The 20 indicators within a triple need not be independent.
Overlapping triples from the same encounter cannot be treated as iid.

These large numbers pay for a conservative rectangular band. They
are neither required sample sizes nor power guarantees. Sampling error
moves the centre as well. The last row shows that even arbitrarily
accurate frequencies can certify the wrong sign under a misspecified
channel model. The structural controls are essential.
