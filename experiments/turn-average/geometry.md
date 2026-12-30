# Two vectors averaged over the same turns

The [question](plan.md) comes from an example in
[T-3557](../../theories/failed/clicks-without-direction.md).
An average of two unit vectors can look like a shortened vector.
The second channel adds a constraint if it samples the **same**
orientations with the **same** weights.

Let F have two fixed columns in three dimensions. In the ideal
sensor model they are gravity and a magnetic field, without linear
acceleration. Let X be the reported pair. We ask whether

    X = average of R F

for proper rotations R. Any probability distribution is allowed.
Write G=FᵀF and H=XᵀX, where G is positive definite for now.
The angular radius of a realization is the largest angle from a
chosen center rotation to a contributing rotation, using essential
supremum for a distribution. We minimize over centers and realizations.
The angle between two rotations is the rotation angle taking one
to the other.

## One observation

**Feasibility is exactly H ≤ G**, with matrix order meaning a
positive-semidefinite difference. For each coefficient vector u,
||Xu|| ≤ average ||RFu|| = ||Fu||. This gives necessity.

For sufficiency let B be invertible with BᵀGB=I. Then E=FB has
orthonormal columns and Y=XB has singular values 1≥s≥c≥0.
They do not depend on the choice of B, since all such choices
differ by a right orthogonal factor. The least possible angular
radius is

    arccos c.

To see the lower bound, take a unit right singular vector v for c.
If all rotations are within an angle α≤90° of Q, the projection
of each REv on the unit vector QEv is at least cos α. Their mean
therefore has length at least cos α. A larger α already meets
the bound.

For attainment, write a and b for the two orthonormal source
directions E times the right singular vectors in decreasing
singular-value order. Choose a unit axis n perpendicular to b
such that

    (nᵀa)² = (s²−c²)/(1−c²).

This lies in [0,1] and we may use the remaining component along
a×b. If c=1 take any axis. Average the two rotations by ±arccos c
about n. Their axes stay fixed and the perpendicular sine terms
cancel, giving the linear map

    K = c I + (1−c) n nᵀ.

The vectors Ka and Kb are orthogonal with lengths s and c.
A final proper rotation Q aligns them with the corresponding
target vectors. For nonzero lengths, complete the two ordered
unit directions by their cross product on each side. At zero
length, complete the surviving direction arbitrarily. If both
vanish no alignment is needed. The two rotations followed by Q
now average to Y on E and hence to X on F. Their distances from
Q are both arccos c. The construction also covers repeated
singular values, a right angle and a single rotation used twice.

If all averaged attitudes come from a path with angular speed
at most Ω over an interval of duration Δ, its midpoint in time
is a center with radius at most ΩΔ/2. Therefore ΩΔ ≥ 2 arccos c.
For an unconstrained isolated interval an endpoint average on a
constant-speed turn attains equality. This allows endpoint point
masses. It does not assert attainability by a specified filter or
by a continuous trajectory joining several such intervals.

## Two observations and unknown fields

Suppose X and Y have full column rank. Fix α≤90° and write
t=cos²α. Each observation can have its own center and mixture.
For H=XᵀX and J=YᵀY, both admit radius at most α with **one** G
exactly when

    t G ≤ H ≤ G,   t G ≤ J ≤ G.

It follows that t J ≤ H and t H ≤ J. These two inequalities
also suffice. Change the coordinates of the two columns by a
common invertible matrix taking H to I and J to a diagonal
matrix of its generalized eigenvalues λ₁≤λ₂ relative to H.
Take G diagonal there with entries max(1,λ_j) and undo the
coordinate change. Any such G is realized as FᵀF by embedding
a two-dimensional square root in three dimensions. The previous
construction works independently at both times.

Thus the smallest maximum radius is arccos q, where

    q² = min(λ₁, 1/λ₂).

Equivalently, q is the smallest of ||Xu||/||Yu|| and its
reciprocal over nonzero linear combinations u. The same formula
shows why the joint radius cannot fall below either single-vector
radius. Equal Gram matrices give zero even when the orientations
differ. This is a within-average spread, with no penalty on the
change of centers between samples.

The [implementation](turn_geometry.py) uses the smaller root
in either direction of det(H−tJ)=0, solving the quadratic without
subtracting nearly equal terms. [A second calculation](verify.py)
whitens each pair by Cholesky and computes both eigenvalues.

## Singular inputs and outputs

- With independent hidden fields, a rank-deficient observation
  requires at least 90°, including two coincident nonzero columns
  or either column zero. For unknown G, take G=I+H+J to attain
  this upper bound. Even two identical singular observations need
  the full 90° under this rank assumption.
- If the **hidden** pair has rank one, write F=p bᵀ for unit p.
  Then X must equal w bᵀ with ||w||≤1. This follows by testing
  directions orthogonal to b. It also suffices. Rotate p equally
  far in two opposite directions by arccos ||w|| and then align
  the mean with w. The projection proof again gives necessity.
  This includes zero, identical and antiparallel columns. For
  unknown rank-one fields all samples must have the same column
  relation. Normalize b to unit length and choose the common
  input magnitude as the largest observed ||w||. The least radius
  uses the smallest divided by largest observed magnitude. If all
  vanish, a nonzero rank-one input requires 90°.
- A rank-zero hidden pair yields only zero outputs and needs no turn.
  A single channel with two zero readings is assigned the
  uninformative floor zero in the data comparison. This avoids
  assuming a known nonzero magnitude from two zeros.

## Why simultaneous nonnegative averaging matters

Take F with columns e₁ and e₂. Read the first at identity and
the second after a quarter turn sending e₂ to e₁. Both reported
vectors equal e₁. Their sum has length 2, exceeding √2 for the
input sum. The two instantaneous readings cannot come from a
common mixture on this F. Different kernels, offsets or delays
can therefore mimic a violation. With signed weights 2 and −1,
identity and a half turn in the plane even expand both lengths
threefold. Unequal field gains over time, cross-axis distortion
or errors in one sensor's sign can also break the model.

An exception helps with the [known first-axis reversals](../../discoveries/compass-repair.md).
Flipping that axis on one sensor or instead on the other produces
pairs related by one common orthogonal reflection. All Gram
matrices agree, including after any integer shift of one sensor.
Leaving a lone axis error untreated does not share this guarantee.

The [tests](turn_proof.py) cover 66 singular-value pairs, singular
and asynchronous cases and 500 two-sample reconstructions. They
check proper rotations, centers, attained cosines, output matrices
and an independent calculation using the operator norms of XY⁺
and YX⁺. Here Y⁺ is the pseudoinverse. The first map takes Yu to
Xu and kills the normal to the range of Y. See [output](proof.txt).
