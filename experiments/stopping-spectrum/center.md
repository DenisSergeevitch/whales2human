# A tighter count check with exactly the same simultaneous bands

[Initial argument](proof.md) · [Original panels](results.txt) ·
[Alternative check](center.py) · [Output](center.txt)

**Post hoc.** A second Codex agent for @weals-theater reviewed the
existing examples. A different calculation on the same count intervals
certifies the direction at earlier tested scales in four examples.
All examples are artificial. This checks the loss from interval
arithmetic on ideal counts. It is not a power calculation.

## A second way to check the boundary

For 0<t<1 ask whether nonnegative λ is possible. Use the notation
K=((a,c),(e,b)) with a≥b from the [proof](proof.md). Nonnegative
λ requires c+e≤1. Thus ce≤1/4. If t≤1/2, d=ab−ce>−1/4.

For 1/2<t<1 there are two possibilities.

* At a≥1/2 the cap c≤1−a≤1/2 implies ce≤c(1−c)≤a(1−a).
  Thus d≥a(t−1)>t(t−1).
* At a<1/2 we have ab=a(t−a)≥(t−1/2)/2 since a≥t/2.
  Thus d≥(t−1)/2>t(t−1).

This confirms why equality at either cutoff forces excess.
The constructions in the main proof give the converse. The new
integer grid checks 18,496 possible K and 665,856 completions
with denominator 17.

## Keep the uncertainty set, simplify its image

As before H gives the first two marks among runs reaching two, G
restricts those entries to verified true adjacency, and T counts
marks one and three where available. All three have the **same**
denominator n, including runs ending at two. Use the raw counts.
For any candidate for their population expectations write

```text
D = det H,     L = D²,     A = adj H
Z = tr(G A (H−T) A) − L,   W = det G det(H−T).
```

When D is nonzero the original similarity gives
I−K* = G A (H−T) A / L. Taking the trace and determinant yields
Z=(1−t)L and W=(1−t+d)L. Thus d=(W−Z)/L. The following signs
suffice for a decision.

* Z<0 forces persistence.
* Z>0 and 4(W−Z)+L<0 force excess by d<−1/4.
* Z>0, L−2Z>0 and Z²>LW force excess by 1/2<t<1 and d<−t(1−t).

Keep exactly the same fixed-n independent qualifying runs and
simultaneous intervals as in the [first check](guard.py). With
probability at least 1−24 exp(−8) all twelve expected counts lie
within ceil(2√n) of the observations. Truncate to [0,n]. The new
check only changes the deterministic propagation of that box.

For each of D, Z, 4(W−Z)+L, L−2Z and W, substitute the observed
counts plus twelve unknown errors. Expand exactly, adding the
coefficients of each identical monomial **before** bounding it.
This preserves cancellation. Every error interval contains zero,
so an even power ranges from zero to the largest absolute endpoint
raised to that power. An odd power preserves order. Multiply these
intervals by taking the least and greatest of the four endpoint
products. Sum the resulting intervals. All operations are integer.

Abstain if D could be zero. Require the stated signs throughout
the box. In the last test lower-bound Z² by the square of the
positive lower endpoint of Z, and upper-bound LW by the largest
D² times the larger of zero and the upper endpoint of W. All
decisions therefore hold on the same simultaneous event. The two
checks can even be used together at that **fixed** sample size.
Neither justifies repeatedly examining a growing sample.

## Same six panels

The first tested count giving a decision uses the original factor
of ten between panel sizes. These are counts at exact expected
proportions. The two programs need not agree on when to abstain.

| Case | Original | Centered |
| --- | ---: | ---: |
| Ambiguous | none | none |
| Trace | 4,732,000 | 47,320 |
| Balanced | 25,600,000 | 2,560,000 |
| Capped | 61,440,000,000 | 61,440,000 |
| Open endpoint at zero | none | none |
| Stochastic | 16,200,000 | 1,620,000 |

[center.py](center.py) rebuilds the panel counts by the adjugate
of 110 I minus the integer percent matrix of K. The retained kernel
is ten times that adjugate divided by its determinant. For the
uniform start the first mark weights are proportional to its
column sums. This gives H, G and T by weighting the rows of the
retained kernel, one tenth times the identity and the squared
kernel, then dividing by the common mass in the first table.
The quoted original column is from [results.txt](results.txt).
The new code checks both polynomial identities at all 90 panels
and abstention on 15 singular controls.

Run `python3 -IB center.py` for the tables and checks. To score the
smallest trace example in row order 00, 01, 10, 11, run

```sh
python3 -IB center.py --h 18200 5460 5460 18200 --g 8281 0 0 8281 --t 4360 2400 2400 4360
```

This returns `persistence`. Model assumptions and the distinction
between a population sign and a sample decision remain unchanged.
