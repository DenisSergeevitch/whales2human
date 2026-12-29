# Which assumption matters for the upper tail?

**Post hoc check after the [tail results](tails.txt).** Keep the simultaneous pace measure and draw shifts independently across dates. The probability of reaching the recorded score was 0.0746–0.0750% with the same sign in both directions. Reversing signs before enforcing the triangle gives 1.749–1.753%. With the triangle enforced and the fourth edge independent it is 1.52–1.73%. Reversing the relative shifts accounts for the crossing of 0.5% in this sequence of comparisons. Merely separating the dates does not.

**Even allowing arbitrary dependence within 19 March leaves a lower bound of 1.409%** if the seven single pairs use reciprocal shifts and dates remain independent. No result here justifies treating dates as independent biological observations. These are properties of artificial clock comparisons.

## Why the wider bound holds

Work in sums of date scores. Let T denote the observed sum, Y the 19 March score and X the sum from the seven other dates. Put G = 4,096. Round each of those seven scores **up** in units of 1/G and let U denote the sum of ticks. An integer histogram gives the counts of U over all 216⁷ combinations. For z = floor(Gy),

    P(X + y ≥ T) ≥ P(U ≥ ceil(GT) + 7 − z) = L(z).

Indeed X ≥ (U−7)/G and y ≥ z/G. Cover all z between the floors of G times the averages of the four edge minima and maxima. Choose the illustrative slope 0.01 after seeing the first results. As y < (z+1)/G, a lower bound for every y is

    y/100 + min_z [L(z) − (z+1)/(100G)].

Average this line using the mean of Y, fixed by the uniform marginal shifts. The comparison does not need closure, independent edges within March, or any LP. Likewise the full standard deviation is at least √7/8 to numerical precision because the seven single-pair dates each have variance one.

## Independent numerical check of the narrower limits

[robust.py](robust.py) starts from [independent.py](independent.py). It rounds the seven scores and the independent leaf up, reversing the rounding in [tails.py](tails.py). The LP proposes one price per shift on each triangle edge. For the lower bound, their sum on every closing triple must be at most its lower tail count divided by the independent mass. For the upper bound use the negative upper count and negate the conclusion. Taking expectations then replaces each price by its uniform mean.

We rounded prices down to multiples of 2⁻⁴⁰ and checked all 27,936 inequalities on each side by integer multiplication. No repair was needed. This certifies the outer bounds conditional on the independently reconstructed binary64 scores. It does not certify original measurements or the exact optimality of numerical inner witnesses.

```sh
OPENBLAS_NUM_THREADS=1 python3 -I experiments/clock-couplings/robust.py "$D/clall.txt"
```

[Output](robust.txt). The lockstep column counts shifts meeting the score when all dates share one grid index. It excludes the observed score and applies no rank correction.
