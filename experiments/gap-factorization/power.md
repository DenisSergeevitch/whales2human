# How sensitive is the eight-call statistic?

[Post hoc plan](precision.md) · [Exact calculation](precision.py) · [Checks](test-precision.py) · [Numbers](design.txt) · [Validation](validation.txt)

Keep the actual cell sizes and aggregation weights. Generate independent calls and cells. On a template of equal 100 ms intervals move only the third click, with either sign equally likely, **before** applying independent Gaussian deviations of SD 0.10 to the log gaps. Equivalently add opposite shifts ±atanh(d) to the two middle log gaps plus a fixed template correction, where d is the shift divided by 100 ms.

| Synthetic design | Mean difference | SD at Pacific sizes | SD at Dominica sizes |
|---|---:|---:|---:|
| No shift | 0 | 0.000353 | 0.000344 |
| ±2 ms | −0.0000172 | 0.000384 | 0.000375 |
| ±20 ms | −0.057208 | 0.003582 | 0.003471 |

Relative to the larger of the null and alternative SDs for each comparison, the small effect is 0.045 and 0.046 SD. The large one is 15.97 and 16.48 SD. Against the two specified large-shift alternatives, a halfway cutoff has false-positive probability at most 0.000152 in either design and a false-negative probability at most 0.01545. Against the small shifts all four upper bounds exceed 0.999. Such loose upper bounds are uninformative. They come from Cantelli's inequality with distance equal to half the population mean difference. The table is neither an error estimate nor a confidence interval for real clock shifts.

## Exact variance

Let A and B each be one list of eight frequency slots. A product score averages the complex product over ordered tuples of eight distinct rows. For the second moment consider two such tuples sampled independently on the **same** n calls. Each possible partial matching of k shared slots has probability

$$
\frac{(n-8)_{8-k}}{(n)_8}
$$

where the subscript denotes a falling factorial, zero if there are too few rows. Fix the first tuple. The matching specifies the shared indices of the second tuple. The other positions of the second tuple are an ordered choice from the n−8 unused rows. There are $\binom{8}{k}^2 k!$ such matchings and the probabilities sum to one.

Every unmatched slot contributes the characteristic function at its own frequency. Every matched pair contributes the same function at the **sum** of the frequencies. The product averages are real by complementary slots, so we may square without conjugating. Traverse the eight slots of A, keeping a mask of matched positions of B. At each step either leave the new slot unmatched or match it to one unused B slot. Multiply by unmatched B factors at the end. Group the sums by k and apply the weight above. Evaluate even-even, odd-odd and even-odd and combine with coefficients +1, +1 and −2. Subtract the square of the mean. Independent cell variances add with the square of their aggregation weights.

In the synthetic model the phase at two-dimensional frequency f has expectation exp(−0.005 ‖v‖²) cos(atanh(d)(v₂−v₃)), with v the four components of f times the second-difference matrix. A fixed translation can be set to zero. Both frequency lists sum to zero, so the complete products are translation-invariant.

For pure two-point shifts with no Gaussian noise, enumerating the binomial count of positive shifts at n=8,10,18 agreed to within 10⁻¹² for expectation and variance. In 10,000 synthetic ten-call cells per design, the means and mean squared deviations about the known expectations agreed with the formulas within two simulation standard errors.
