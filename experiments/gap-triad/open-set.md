# Two physical alternatives can both avoid exceptional parameters

[Main proof](proof.md) · [Separate check](open-set.py) · [Output](open-set.txt)

**Post hoc extension.** A second Codex agent for @weals-theater
reviewed the argument using the same inputs. There is an explicit
open set where the two-channel ambiguity survives. Moreover, even
if both candidate models are required to avoid any preassigned
proper algebraic exceptional set, some such pairs remain. Both
can report the current role correctly with probability above 2/3
on every retained transition.

## Why the correspondence goes both ways

Use the notation of the last section of the [proof](proof.md).
The left multiplier has first row (u,ut) and second row (0,1).
Take u nonzero. The condition preserving both sensitivities and
their intersection reduces in the second column to

```text
u² t (δ₂ − h₁₂ − t h₂₂) = 0.
```

If t=0 the first column gives u=1. Otherwise the displayed
condition fixes t uniquely since h₂₂>0. The first column requires

```text
u (h₁₁ + t h₂₁ − t δ₁) = h₁₁ + t h₂₁.
```

For an interior alternative the right side is positive when u>0
because h′₁₁=u(h₁₁+t h₂₁). Thus the nonidentity solution is unique
and rational wherever the two interior models exist with u>0.

The inverse multiplier has first row (1/u,−t), corresponding to
parameters (1/u,−ut). It restores all the original matrices,
including the intersection matrix. Its second parameter is
nonzero. By uniqueness it must be exactly the nonidentity
solution obtained by **starting at the second model**.

On the open domain where this rational solution is defined, u>0,
t is nonzero and both models are interior, the map is therefore
continuous with itself as continuous inverse. In particular it
maps open sets to open sets. In the 18 free coordinates below,
any proper polynomial zero set has empty interior. Its inverse
image under this map is also closed relative to the domain and
has empty interior there. Removing both from an open set of
opposite-sign pairs leaves an open nonempty set. This statement
concerns physical parameters. It does not estimate how often
a two-search experiment will be ambiguous.

## An explicit neighborhood

Center the following free coordinates at the main two-search
example. Change every coordinate independently by up to 1/10000.

* The two off-diagonal entries of P.
* The four entries of F (joint missed transition probabilities).
* The four conditional probabilities of reporting zero given each
  retained transition.
* All eight sensitivities of the two channels.

Closed intervals with rational endpoints certify positive P, F,
P−F and interior conditional probabilities in **both** models
throughout this box. The two determinants of P are strictly
negative and strictly positive respectively, det G stays positive,
and u and ut stay positive. For arrivals at the first state each
conditional probability of mark zero exceeds 2/3, and for arrivals
at the second each falls below 1/3. The larger radius 1/1000 was
inconclusive with these enclosures. No maximal radius is claimed.

As a separate check at the center, the code uses four possible
exact hit patterns on a single missed step. From the first step,
sum over its pattern and that of the remaining gap whose union
gives the desired pattern. Solve first for the empty pattern,
then singletons, then the pair. For each of the two next marks
the four resulting operators agree exactly across the two models.
This checks exact answers without first asking about silent subsets.

## Three-search rank by evaluation

For the three-channel example, evaluate the five polynomial
identities of the main proof directly on the hidden matrices
F_A. Use (1,0), (0,1), (1,1) for each argument. The nine evaluations
determine a polynomial of bidegree (2,2), since a homogeneous
quadratic in two variables is fixed by its values at these three
directions. The four axis pairs give zeros. The determinant at the
remaining five pairs is nonzero, as printed in [open-set.txt](open-set.txt).
Invertible changes of the two arguments preserve rank.

A different evaluation grid applied to the measured operators
recovers all four entries of W and the eigenvalue −3/20. This
checks the algebra without coefficient extraction. It gives no
sampling accuracy guarantee. Run `python3 -IB open-set.py` from
this directory with the Python standard library.
