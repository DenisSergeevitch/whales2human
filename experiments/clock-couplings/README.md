# T-3895 · Reproduce the joint clock comparison

[Question and answer](../../theories/current/clock-couplings.md) · [First plan](plan.md) · [Later tail question](tail-plan.md)

Get clall.txt through Related Files in [Tiago A. Marques's supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) (2024). Credit the field and annotation teams, including DSWP. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) has no verified redistribution terms. Keep the file outside the checkout. Both replays verify the full source and [T-429 program](../next_click.py) digests in the plan. No manual labels or extra recordings. Tested with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.

Run from the repository root with D set to the external data directory.

```sh
X=experiments/clock-couplings
export OPENBLAS_NUM_THREADS=1
python3 -I "$X/examples.py"
python3 -I "$X/score.py" "$D/clall.txt"
python3 -I "$X/tails.py" "$D/clall.txt"
```

- [Examples](examples.py) checks two pairs, a triangle with exact moment limits 2/9 and 8/9 and an impossible grid. Running [tails.py](tails.py) without an argument checks the convolution against enumeration.
- [First output](output.txt). Expect 22 directions, 216 displacements and 27,936 closing triples. Under each measure, date rows show individual results and omission rows show pooled results. `true` averages directionally standardized values at zero displacement. `publishedRank` compares with one shared signed shift across all directions and dates. `sameSD` draws it independently per date. `reverseSD` also flips the reverse edge, leaving the triangle unclosed. `lowSD` and `highSD` close it, with an independent leaf. Ratios divide by `sameSD`. Expect 1.54077–1.57622 for level and 0.84224–0.87434 for pace change.
- [Post hoc output](tails.txt). The first pair of columns after the number of combinations brackets the minimum tail probability. The second pair brackets the maximum. Expect 0.015249–0.015278 and 0.017241–0.017272. These are outward-rounded limits. Last digits and solver residuals may depend on the numerical libraries.

## Reuse with another score

The reusable part is [coupling.py](coupling.py). Keep the two directional scores indexed on the **same** displacement grid. For `same, reverse = pair(x, y, shifts)`, the second output pairs x(s) with y(−s). Every score and shift must be present. The grid must have distinct values and be closed under negation. Use integer time ticks to avoid ambiguous equality.

For three pairs ordered ab, bc, ac take the reverse-paired arrays and call `Triangle(shifts).extrema(ab, bc, ac)`. For centered inputs its two costs bound the **variance of their sum**. Divide by nine for the variance of their mean. A different target can be optimized with `graph.solve(cost, sign)`, one value per row of `graph.triples`, sign +1 for a minimum or −1 for a maximum. Preserve the meaning of each edge and explicitly decide which other terms are independent before combining moments.

## Why the limits are attainable

Set one clock displacement to zero, then put the other two at x and x+y. A legal triple is (x, y, x+y) with every component on the grid. Every probability law on these triples with uniform edge marginals meets the displacement rule and conversely. The fourth tag adds one relative shift to c, with no further cycle. The main calculation draws it independently. Any allowed dependence between the three triangle edges is included, even if an extremizing law would be unusual scientifically.

The three edge means are zero under every feasible law. Their sum's variance is the expected squared sum, linear in the probabilities. The code solves both linear programs, checks the marginal constraints, nonnegativity, dual feasibility and the primal–dual gap. These are numerical limits. Frequencies need not be integer multiples of 1/216.

For the later question the triangle's cost is its probability of reaching the actual score after integrating over the independent edges. Integer histograms give lower and upper costs. We optimize each envelope outwards, also evaluating that solution against the opposite envelope to bracket each endpoint. The outer bound uses the dual objective adjusted for its largest constraint violation, since feasible mass is one. The inner witness is a numerical coupling subject to the [stated tolerances](plan.md). All results condition on the scores calculated in binary64.

## Independent reconstruction

```sh
python3 -IB "$X/independent.py" "$D/clall.txt"
python3 -IB "$X/robust.py" "$D/clall.txt"
```

[Independent scores](independent.txt) use a separate source reader,
sliding-window comparisons of four gaps, direct binning by gap end,
dot-product correlations and the dual linear programs. The first
line of each measure reports the numerator of the rank out of 217.
The other rows give equal-sign SD by date, both extrema with closure,
and their ratios to the first. The two implementations agree within
0.000001 on every SD and omission. The [further post hoc check](robust.md)
uses the second reconstruction with the opposite rounding convention
and checks the triangle price inequalities in integer arithmetic.
[Expected output](robust.txt).
