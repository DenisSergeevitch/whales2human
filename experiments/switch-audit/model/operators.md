# From one bit to a distribution of missing counts

[Binary question and notation](README.md) · [Operator plan](operator-plan.md) ·
[Additional plan](unequal-plan.md) · [Replay](operators.py)

How could a reviewer who answers only “did any start intervene?”
help identify how many intervened? Under the [model](README.md#what-to-calculate),
the same rule for missing one step repeats. We can recover that rule
in coordinates defined by the observable marks. The result concerns
**probabilities**. It cannot count the misses in a particular gap.

## The reconstruction

Allow K hidden roles. Use the stationary population of retained
marks. Require a known model order K and a matrix of consecutive
mark probabilities with rank K. Select K rows x and K columns y
giving a nonsingular submatrix G. From all gaps and representative
audits of the same population use

* G(x,y), the probability of x followed by y,
* H_m(x,y), the probability of x, then m, then y for every mark m,
* A(x,y), the probability of x followed by y with no missed start.

Use the original probability denominator for each table. In particular
do not normalize A to sum to one. Keep the two endpoint marginals
before selecting rows and columns.

With w the stationary row at retained starts, put the rows w M_x
into U and columns M_y 1 into V. Then

```text
G = U V         H_m = U M_m V         A = U (I−F) V.
```

Since G has rank K, both square factors are invertible. Thus

```text
B_m = G⁻¹ H_m = V⁻¹ M_m V            R = G⁻¹ A = V⁻¹ (I−F) V
F* = I−R = V⁻¹ F V                   D_m* = R B_m = V⁻¹ D_m V.
```

In particular the spectrum of P is known. Individual entries can be
negative in this coordinate system. For the end column e = V⁻¹ 1 use
G⁻¹ times the column of first-mark probabilities for x. The row r = w V
consists of second-mark probabilities for y. From just after a retained
start, sandwich any product of the starred matrices between r and e.
All changes of basis cancel. For example r (F*)² D_m* e is the chance
of two misses then mark m.

The mean number of true steps up to and including the next record
is L = r R⁻¹ e, by summing the probabilities of at least j misses
for j ≥ 0. The stationary true-step row in these coordinates is
r R⁻¹ / L. Indeed w (I−F)⁻¹ (P−I) = w (Q−I) = 0. The stationary
fraction recorded is 1/L. Starting a product with this normalized
row instead gives the true-step law with the miss symbol included.

Only I−F must be invertible for the waiting series. Since F is
substochastic, eventual detection from every role ensures convergence.
A singular F or Q is allowed. A rank below K prevents this particular
reconstruction. [Two invisible alternatives](README.md#two-ways-identification-fails)
show why replacing inverses by a numerical guess can lose even the sign.

This uses observable operators in the sense of
[Jaeger (2000)](https://doi.org/10.1162/089976600300015411).
The step specific to the audit is recovering I−F in **the same**
coordinates from A. The related issue of different hidden descriptions
sharing a law also occurs in continuous time
([Ramírez-Cobo, Lillo and Wiper, 2010](https://doi.org/10.1239/jap/1285335400)).
[Method credits](../../../SOURCES.md#s4031m-operator-methods)

## Why the fraction changing is different

Take the first binary example with λ = 1/4. Change every true step
matrix T, including F and each D_m, to S⁻¹ T S where S has rows
(1−t,t) and (0,1). For t = 1/100 or 1/2 all resulting entries are
nonnegative and the sum is stochastic. The stationary row becomes
π S and S 1 = 1. Thus every word on the true step clock has identical
probability, including the exact positions of all misses.

| t | True role change fraction | Lowest detector accuracy |
| ---: | ---: | ---: |
| 0 | 3/8 | 3/4 |
| 1/100 | 29997/80000 | 2113/2852 |
| 1/2 | 9/32 | 55/108 |

Accuracy is conditional on a report and the true transition, minimized
over detectors and transitions. Both detectors stay better than chance.
The role proportions change and so does the independent-draw baseline.
Even a full-rank recorded pair law plus known miss positions cannot
generally determine the absolute fraction. Independent knowledge of
the true role proportions would close this particular gap for two roles.

## Checks

[check.py](check.py) also compares all 729 true-step triples
including misses for each change of coordinates. [operators.py](operators.py)
reconstructs using only observed tables. Six original full-rank tests
matched the generator, including the two k = 0 mixed-target cases.
The other two cases had deficient rank. Eight single-label controls
abstained. A perpetual-miss process was rejected. The three-role
coverage values were 13/32 and 3/4, the latter with singular F.

All those fitted examples happened to have equal row sums in F.
This makes miss counts geometric. The [follow-up](unequal-plan.md)
instead recovered dependent gaps. Here A₁ and A₂ indicate zero misses
in successive gaps.

| Roles | Coverage | Pr(A₁) | Pr(A₁ and A₂) | Pr(A₁)² |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 11/24 | 45/88 | 93/352 | 2025/7744 |
| 3 | 1/2 | 791/1536 | 2201/8192 | 625681/2359296 |

Both differed from geometric waiting and independent adjacency.
To check the basis selection code after those tests, we also kept
all eight report symbols of the same binary input. Selecting two
independent rows and columns recovered the same miss-count probabilities
and all 729 true-step triples with these more detailed labels.

For every reconstructed law the code checks equality of the operators
in the stated basis, the starting rows, coverage, three-step words
and probabilities of 0, 1, 2, 3, 4 and at least 5 misses. All matched
exactly. These checks test the construction on exact probabilities.
An estimated G close to singular can give a very poor reconstruction.
