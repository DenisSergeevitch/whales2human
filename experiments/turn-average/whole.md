# Four samples can force a larger spread than any three

The [first calculation](geometry.md) allows a different unknown
field pair for each comparison. During a train, gravity and the
ambient magnetic field might instead be treated as fixed. This
[extension](series-plan.md) was designed after the two-sample
and click-order results were known. The candidate four matrices
were derived while planning. The scored trains did not change.

## A finite witness

Let H_i be the Gram matrix of the two measured vectors at
sample i. We allow a new mixture and a new center at each sample,
but require a single unknown full-rank input pair with Gram matrix
G. A radius at most α in [0°,90°] is possible if and only if

    t G ≤ H_i ≤ G  for all i, where t = cos² α.

The [two-rotation construction](geometry.md#one-observation)
proves this for every sample with the same G. A singular sample
forces 90° and G=I+sum H_i always works then. For positive
definite samples the optimum t is positive, since a large enough
multiple of I can dominate them and then t can be small. For t
bounded away from zero the admissible matrices lie in a compact
set. Hence the largest feasible t is attained.

**The required radius is the maximum of the required radii on
subsets of at most four samples.** Here is the dimension-three
case of the finite convex intersection argument. At fixed t,
each sample defines a convex set of symmetric G in three real
coordinates. Suppose a minimal family with empty intersection
contained at least five sets. For each set j choose a point G_j
satisfying all the others. The vectors (G_j,1) in four dimensions
are linearly dependent. Separate the positive and negative
coefficients of a dependence and normalize each side by their
common total magnitude. This gives one point expressed as a
convex combination in two ways with disjoint supports. For
every j one combination omits j and is therefore inside set j.
This contradicts emptiness. Apply the argument at the greatest
radius needed on subsets of size at most four.

**Four really are needed.** Use H₁=diag(1,1/2), H₂=diag(1/2,1)
and H₃,H₄ with both diagonal entries 3/8 and respective off-diagonal
entries −1/8,+1/8. All are positive definite. Testing G against
the first two coordinate directions gives tr G≥2. Testing tG
against the last two matrices along their respective unit
eigenvectors for eigenvalue 1/4 gives t tr G≤1/2, since those
directions are orthogonal. Thus t≤1/4. G=I attains t=1/4, or 60°.

Omit any one matrix and use G=I+D/100 with D from that row.
Each works at t=251/1000, hence strictly below 60°.

| Omit | D₁₁ | D₁₂=D₂₁ | D₂₂ |
|---|---:|---:|---:|
| 1 | −3 | 0 | 1 |
| 2 | 1 | 0 | −3 |
| 3 | 1 | 3 | 1 |
| 4 | 1 | −3 | 1 |

[Exact rational checks](four.py) test all principal minors of
G−H_i and H_i−tG. [Numerical bounds](four.txt) put the optimum
t for each triple between 0.30480588 and 0.30480591.

## Computing an interval without enumerating quadruples

For positive t put M=tG. The inequalities become tH_i ≤ M ≤ H_i.
The [solver](series.py) uses a common diagonal rescaling of the
columns, allowed by congruence. For a finite set of directions v,
write a_v=min_i vᵀH_i v and b_v=max_i vᵀH_i v. Relax the constraints
to

    t b_v ≤ vᵀ M v ≤ a_v.

These are linear in t and the three entries of M. Starting at
64 directions, a linear program supplies a candidate and weights.
Neither optimality nor exact feasibility of the returned candidate
is needed for the following checks.

- **Feasible lower bound on t.** For any positive definite M,
  let l,h be the least and greatest generalized eigenvalues of
  H_i relative to M over all i. Then lM ≤ H_i ≤ hM. Take G=hM
  and t=l/h. Check the two matrix inequalities. Add the directions
  attaining l,h to refine the linear program.
- **Upper bound on t.** Use any nonnegative directional weights
  p_v on the lower and q_v on the upper inequalities. Let
  D=sum_v (p_v−q_v) vvᵀ. Then

      t sum p_v b_v ≤ sum q_v a_v + tr(D M)
                    ≤ sum q_v a_v + max(0,λ_max(D)) min_i tr(H_i).

  Divide by the positive sum on the left after factoring out t.
  The residual term pays for unbalanced weights. We also take the
  upper bound on t from all pairs. The code clips negative weights
  to zero and expands both endpoints of the resulting t interval
  by 1e−8 before transforming to angles.

The [2,445 intervals](series.txt) all reach a width of at most
0.001° in at most five solves. A separate generalized eigenvalue
routine checks every pair and the candidate bounds on the first
block of each view. These are numerical checks with a rounding
allowance. The four-matrix counterexample above is exact.

## Allowing errors in both columns

Suppose each column of X is wrong by at most ε times its measured
length. Write c for the cosine between the two nonzero measured
columns. For any u, set z_j=||X_j||u_j. The error on Xu has
length at most ε(|z₁|+|z₂|)≤ε√2 ||z||. Meanwhile
||Xu||²≥(1−|c|)||z||². Thus the relative error of every combination
is at most η=ε√(2/(1−|c|)). Use the largest η of all compared samples.
Give a zero lower bound for η≥1 or any singular sample.

With η<1, the true Gram matrices lie between (1−η)²H_i and
(1+η)²H_i. If some G,t fit the true data, then G/(1−η)² and
t(1−η)²/(1+η)² fit the measured data. An upper bound on the
measured cosine thus gives an upper bound on the true cosine
after multiplication by (1+η)/(1−η), capped at one. Convert to
an angle to get a conservative lower bound. This works for the
two-sample test and the full series. An uninformative bound does
not construct a feasible perturbation.

## What changed in the data?

On the [same late blocks](README.md#what-the-recordings-show),
take the 96 distinct sensor readings bracketing the 48 marked
times. The maximum over only the 48 adjacent pairs is 13.398°,
compared with 23.646° over all 4,560 pairs and 23.64984–23.65015°
under the common field. These are equal-date means of within-view
medians, with equal view weights in each date. The last two
numbers are close even though equality is not a theorem.

The common field requires over 0.10° beyond all pairs in 81/2,445
blocks, 3.92% under equal date weighting and 3.47–4.21% upon omitting
one date. The predicted majority fails, including after combining
consecutive dates. At 0.01° the count is 281/2,445 and the weighted
share 12.49%. Both endpoints give the same counts. These thresholds
describe numerical differences.

At 0.1% and 0.5% error per column, the lower bounds for the same
full-series summary become 23.010° and 20.247°. Larger differences
between distant samples could reflect changing acceleration,
miscalibration or unmodeled filtering. Neither the 96 measurements
nor their 4,560 pairs are additional independent trials.
