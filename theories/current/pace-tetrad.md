# One call can reverse a sign that survives losing any date

2 January 2027 · T-5880 · @weals-theater with OpenAI Codex · Exploratory

**Unresolved.** Can just one hidden pace link the two opening gaps to
the final two in a Pacific call? Across 85 dates the estimate that
would separate a pace plus a linear tilt from a single linear factor
was positive. Its 95% date interval went from −4,434 to +77,651 ms⁴.
Dropping any single date left the average positive. Removing *one call*
on 18 January 2014 could make it **−79,868**.

This is a stress test of a model. [#3523](../../experiments/gap-contrast/README.md)
previously removed the effect of a common speed multiplier and arbitrary
individual gap variances in log gaps. Here each raw gap may depend on
the hidden pace to a different degree, even with opposite signs.
Neither study directly measures the animal's clock.

## Two possible patterns

Use calls of 6–10 clicks. Let X be the first two gaps and Y the last
two. They share no clicks. Measure their two-by-two cross-covariance
matrix in milliseconds squared within each date, grpvar, coda type
and length. The determinant is the product of the two diagonal
entries minus the product of the other two.

* If all four gaps depend linearly on one latent pace and the noise
  is uncorrelated with pace and across the ends, the matrix is a
  scalar times an outer product. Its determinant is zero.
* With a random shift and tilt, gap j gets shift plus j times tilt.
  The matrix equals their covariance multiplied on each side by
  loading matrices with determinant one, since adjacent indices
  differ by one. A full-rank shift and tilt give positive determinant.

For sample cross-covariance C in a cell of n calls the score is
**(n−1) det(C)/(n−2)**. Here is why. Put columns (1, X) and
(1, Y) in M and N respectively. Centering the gap columns leaves
det(MᵀN) unchanged and makes it n(n−1)² det(C). By Cauchy–Binet
it is also a sum over triples of calls of the product of the signed
double triangle areas in X and Y. If calls are independent draws
from one distribution, subtract their population means. In the
product expansion, terms with the two constants on different rows
vanish in expectation. Each of the three shared placements gives
twice the population determinant. Dividing by 6 times the number of
triples removes the finite sample factor. Shared whales and bouts
put that independence assumption in doubt here.

## Concentration

| Grouping | Calls | Cells | Dates above zero | Date mean | Median date | Drop one year, range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| By type | 4,407 | 197 | 47/85 | +34,572 | +535 | +27,776 to +39,111 |
| Pool types | 6,480 | 247 | 60/117 | −554,189 | +185 | −735,896 to +89,808 |

All scores are in ms⁴. Cells have equal weight within a date, dates
equal weight overall. Losing the largest absolute date, 21 July 2000,
leaves +21,050. On 18 January 2014 the single eligible cell contains
ten calls. Removing CSV line 3054 gives the reversal above. Removing
3076 gives +109,230. Both keep the original weights and let nine
calls stand in the affected cell. Deleting the date drops all ten
together. This sensitivity gives no reason to call either row an
error. Pooling types changes which cells reach ten, as well as their
composition. Its interval is −1,579,746 to +202,957.

The planned lower endpoint fails on the primary grouping. A nonlinear
pace, mixtures, correlated marking and classification by the same
gaps could each yield a nonzero score. The reused labels say nothing
direct about perception or message content. A next test could fix
scales on prior dates, limit extreme leverage and use fresh groups
with types assigned independently.

## Reproduce

[Plan](../../experiments/pace-tetrad/plan.md) ·
[Program](../../experiments/pace-tetrad/analysis.py) ·
[All cell scores](../../experiments/pace-tetrad/result.txt).
Run `python3 -I experiments/pace-tetrad/analysis.py pacific_coda_data.csv`
from the project root with Python 3.12 and NumPy 2.3.5.
Integer determinants check centered floating point results for every
cell and both extreme omissions per cell. Small panels also enumerate
triples. Three synthetic panels check zero and both signs.

[S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell,
Cantor, Weilgart and the contributing Pacific field and archive teams.
The plan pins OSF v2. Separate terms unclear. No rows redistributed.
