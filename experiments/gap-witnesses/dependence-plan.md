# Which independence assumption carries the identification?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Supplement to the [first plan](plan.md) for T-4094. The following
constructions and rough sign checks were developed algebraically after
the first plan. No numerical program or parameter search has yet been
run here. These are exploratory extensions, leaving the original tests
intact.

## Two heterogeneous channels

A channel blind on some transitions could make failure unsurprising.
Try to defeat identification with **both channels independent given
each missed transition, no false finds, and every sensitivity strictly
between zero and one on every transition**. Test equality of all marked
word and gap-bit laws by equality of the four operators between marks,
with opposite signs relative to independent roles. Require even the
true role proportions to agree. No unknown change of basis is needed
if the following transformation works.

Use symmetric matrices specified by their diagonal and off-diagonal
entries. Set Q=(1/4,3/4), F=(2/5,1/10) and the two conditional finding
probabilities on a missed step to (4/5,1/10) and (3/4,1/8). Split the
retained transition (I−F)Q by the final role, with an independent 1/10
label error. Let E_A, E_B and C be the two marginal and intersection
matrices of found misses, including the underlying transitions.
Seek T with equal diagonal entries and equal positive off-diagonals.
Try F' = I−T(I−F), D'_x = T D_x and E'_A, E'_B, C' by the same left
multiplication. Solve the two equations C'_ij F'_ij = E'_Aij E'_Bij.
Keep only strictly positive valid solutions. If unsuccessful report
this and label any changed parameters as post hoc.

## A false find

On the original diagonal family t in {1/3,2/3}, let A independently
report a spurious find in an entire gap with chance 1−1/q. Set
q=1/2+1/(1+t), a=1−1/(2q), b=1/(6t). Are the paired laws identical
even to a clean model? Also test whether observing the false probability
on empty gaps repairs inversion when this false process is independent
of gap length and the true reports. This mechanism is specific. A
false-find rate per second calls for another model.

## Sensitivity to shared misses

For constant marginal and overlap probabilities on missed steps,
bound the ratio of the joint success probability to the product of the
marginals by [1/2,2]. Derive a sign check across that whole interval
and account for the elementary constraints on joint probabilities.
Use the diagonal family with a=b=1/(6t) and joint chance 1/(18t),
then the planned balanced ±1/10 models. If the check abstains,
distinguish a demonstrated collision from a conservative failure to
exclude one. State which data can refute the assumptions and which
cannot. No significance tests or biological thresholds.
