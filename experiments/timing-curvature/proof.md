# Why eight clicks, and what can still fool the comparison?

[Result and replay](README.md) · [Plan](plan.md) · [Exact checks](weights.py)

Write x for the m intervals of one call, i = 0,…,m−1 and qᵢ = i(i−1)/2.
In each cell the proposed model is

    xᵢ = μᵢ + a + b i + c qᵢ + uᵢ + eᵢ₊₁ − eᵢ .

The template μ is fixed. The random intercept and slope a,b are unrestricted,
including dependence on the other terms. The coefficients c, gap errors uᵢ
and mark errors eⱼ are pairwise uncorrelated with finite variances.
The target is Var(c), variation in a common second difference within a cell.
It is zero for a fixed curved template.

## Which contrasts work?

Take a symmetric matrix W with zero diagonal and score each unordered pair
once, `L(S) = Σᵢ<ⱼ Wᵢⱼ Sᵢⱼ = trace(W S)/2`, on the covariance of x.
These conditions are necessary for a linear score that vanishes under
**every** model above with c fixed.

* Each diagonal must vanish since an isolated uᵢ can vary alone.
* The first off-diagonal must vanish. Varying a single interior click
  moves its two neighbouring gaps oppositely, selecting just −Wᵢ,ᵢ₊₁.
* W must kill the constant and linear vectors. Add a random multiple
  of either vector to one random uᵢ, using the same random draw for both.
  Their pure scores vanish, so the cross term has to vanish for every i.

These conditions also suffice. Subtracting the cell mean removes μ.
The two vector equations cancel the line and all its cross terms.
Every local covariance lies on the three central diagonals. The surviving
score is Var(c) times Σᵢ<ⱼ Wᵢⱼ qᵢ qⱼ. The same algebra applies to sample
covariances in expectation for independent draws from that cell.
Indeed the local errors need only have a tridiagonal total covariance
and be uncorrelated with c.

**Sufficiency at seven gaps.** Take second differences on gaps 0,1,2
and m−3,m−2,m−1. Their covariance has unit response since q has second
difference one. Leaving a gap unused between the triples prevents sharing
a click. This gives a working score at every m ≥ 7.

**Necessity and dimension.** Make one column for each allowed pair
(i,j), j ≥ i+2, in lexicographic order. At position k use two rows in
order, W times ones and W times positions. In column (i,j) these rows
hold (1,j) for k = i, (1,i) for k = j and zeros elsewhere.

* At m = 6 the first ten rows form a square matrix of determinant −60.
  There is no nonzero solution. Any shorter solution would extend by zeros.
* At m = 7 the first 13 rows, omitting columns (2,6) and (4,6), have
  determinant 12. [Rational elimination](weights.py) checks both minors.
  One equation is redundant since W is symmetric.
* Each further position adds two independent rows, zero on all old
  columns and independent on the new pairs with 0 and 1. The redundancy
  remains. Hence rank 2m−1 and dimension (m−1)(m−2)/2 − (2m−1).

At seven gaps the dimension is two. Our initial idea of spanning it by
pairs of disjoint consecutive second differences misses a direction.
In general those products number (m−6)(m−5)/2. They are independent
because the second-difference map is onto, and different products of
its coordinates are independent polynomials.

## Using all the directions

Let v be the list of qᵢ qⱼ on allowed pairs. Subtract its projection on
the row space above to get r. The disjoint example proves r is nonzero.
The unique minimum-length weight vector with response one is r/(r·r)
by Cauchy–Schwarz. No data choose these coefficients.

Under independent Gaussian gap noise of common variance σ², and no click
error or variable bend, the **sampling variance** of L is
σ⁴ Σᵢ<ⱼ Wᵢⱼ²/(n−1). After removing the cell average one can rotate the
n independent Gaussian rows to n−1 independent residual coordinates
and discard the mean. In each coordinate the distinct gap products
are uncorrelated with variance σ⁴. An added arbitrary line drops out.
The following factors multiply σ⁴/(n−1).

| Clicks | Dimension | Disjoint products | End product | Minimum |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 2 | 1 | 36 | 3.489471 |
| 9 | 6 | 3 | 36 | 0.180223 |
| 10 | 11 | 6 | 36 | 0.011619 |

There is no general optimality under unequal variances. For instance,
in an eight-click call let just gaps 0 and 3 vary independently.
The end product is always zero, while the minimum-length score has a
nonzero weight on that pair.

## Identical observations with different bends

Here is a stronger obstruction than failure to find weights. Consider
six gaps. All unspecified variances are zero. Number clicks from **one**.

| Model | Independent gap variances | Independent click variances | Var(c) |
| --- | --- | --- | ---: |
| Straight | First and last each 60 | Clicks 3 and 5 each 4 | 0 |
| Bent | None | Clicks 2 and 6 each 10, click 4 has 3 | 3 |

Use centred Gaussian terms. In each model subtract the line through
the first two gap values by choosing a,b. Write R for this operation.
The resulting covariance matrices of **all six gaps** agree entry by
entry, as [check_alias](weights.py) verifies by integer arithmetic.
These Gaussian laws therefore coincide. A prefix gives the same
obstruction for shorter calls. One can add the same deterministic
template and independent random line to either model.

**Physical support.** Gaussian tails allow negative gaps. For positive
gaps and the stated uncorrelated model, take the two six-by-four
loading matrices A,B after R, with columns scaled by the four nonzero
standard deviations in each model. Equal row Gram matrices imply A = BO
for an orthogonal O (extend the isometry between the two row spans).
Use a vector z of four independent fair signs in the first model and
Oz in the second. Both inputs have identity covariance and bounded
support. The output vectors Az and BOz now agree draw for draw. Add a
common template large enough for strictly positive gaps. The rotated
coordinates need not be independent. With independent fair signs in
both models the covariances still coincide, but the full laws need not.

These witnesses use a line that can compensate for the mark errors.
A timing model making the fitted line independent of those errors, an
external bound on them, or separate recordings can change the question.
The boundary concerns a universally valid linear score and the lack of
universal identification. Individual shorter covariances can still rule
out particular models by inequalities.

## Sources of a false signal

* **Selection.** Let only the first and last of seven gaps vary by independent
  fair ±1 ms. The score is zero in expectation. Group rows according to
  whether the signs agree and the two population scores become +263/502
  and −263/502 ms². A type derived from the same gaps can induce dependence.
* **Overall scale.** Multiply the fixed pattern 200 + 10qᵢ ms by either
  0.9 or 1.1 with equal probability. The population score is +1 ms².
  One pattern played at two speeds suffices. A change of units to log
  intervals absorbs scaling, but additive timestamp errors on raw gaps
  no longer enter as additive log errors.
* **Missing a click.** In a nine-click cell take the equal 200 ms pattern
  with probability 1−p. With probability p take a ten-click sequence of
  the same pace with one interior mark missing. This adds 200 ms to a
  single gap J. If J is equally likely to be i or j, the population
  score is −10,000 p² Wᵢⱼ ms². The two added delays never co-occur.
  Uniform choice over all eight positions instead gives zero since W
  kills constants. [All 28 pairs](omission.py) allow either sign across
  choices. This is an example of conditioning on recorded length, with
  both patterns assumed to remain in one type.
