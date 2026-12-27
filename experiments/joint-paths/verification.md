## Verification

Use Python 3.12 with assertions enabled. D contains S19A. From this
directory run the first command to check the saved certificates.
It uses the standard library only. The other commands optionally
test and regenerate the search with NumPy and SciPy 1.17.0.

```bash
python3 -IB joint.py "$D" | diff -u joint.txt -
python3 -B test_joint.py
OPENBLAS_NUM_THREADS=1 python3 -B find_joint.py "$D" rebuilt.json
python3 -IB joint.py "$D" rebuilt.json
```

The checker takes the four single-path optima from #3345. It rebuilds
the marks from S19A, checking the digest. In joint.json, each list under
two or three is a path of zero-based pairs in the sorted time lists.
Check every pair of cells within each path and every endpoint for
reuse. The search for lower bounds used the highest adjacent-chain
score in each row and column. For three paths it also tried all pairs
of endpoints unused by the two-path witness. This search deliberately
restricts the lower-bound candidates. The upper calculation starts
afresh from the complete Cartesian product.

Let L be a verified pair count for two paths. In any better solution
each path has at least L+1−M₁ pairs. Sort within each path as in #3345.
For each cell compute the longest increasing sequence of pairs ending
there, requiring only adjacent compatibility. For each previous row
the eligible columns form a sliding interval. Take a maximum of
previous scores on that interval using a deque. Add the analogous
suffix score and subtract one. Discard a cell only when this upper
bound falls below L+1−M₁.

On the remaining cells let x be the selection indicators. Enforce
at most one use per row and column. Write h_c for the maximum number
of selected cells in a conflict chain strictly below c. Both h_c+x_c ≤ 2
and h_c+x_c ≤ h_d for every cover c < d are necessary. The checker
obtains the covers by intersecting strict lower orthants in the two
coordinates, then peeling maximal predecessors. Use 0 ≤ x ≤ 1 and
0 ≤ h ≤ 2. For the second complete list split on two fractional cell
indicators and check all four binary assignments. Every integer
matching is covered by one branch.

For these inequalities Az ≤ b, variables 0 ≤ z ≤ u and objective
c·z = sum of the x variables, any nonnegative integer weights w give
the following upper bound after rounding down to an integer.

$$
\left\lfloor\frac{w^T b + \sum_j u_j \max(0, 10^6 c_j - (w^T A)_j)}
{10^6}\right\rfloor
$$

The numerator follows by adding the weighted inequalities and bounding
each residual coefficient separately. The sparse weights in bounds
are base64 of zlib-compressed little-endian unsigned 32-bit pairs
(row index, weight). The checker sums them exactly. Rebuilding with a
different numerical solver can change the witnesses and weights.
No numerical optimality status is used as evidence. On 150 tiny inputs
we also enumerated subsets, permutations and colors, compared both
restricted and complete searches and checked every prefix score.
