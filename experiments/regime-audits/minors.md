# Additional construction by eliminating empty stretches

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [follow-up plan](length-plan.md) records the first, corrected
count. This construction needs at most 4n+2 marks when n=2r−1≥3.
It gives a different check on the result for r=2. For larger r the
[trace construction](sharp.md) is shorter. This approach can check
adjacent gaps, so it does not close the [spacing question](mark-spacing.md).

Let A be one of the three score operators M, Q−M and 2M−Q.
In the eigenbasis of Q put g_i=(A^i)₂₂ and write

    D(p,q,d) = g_p g_{q+d} − g_{p+d} g_q.

Here q in D denotes an index. Start with D(n−1,n,1). Its determinant
factors as the determinant of two rows e₂ᵀ and e₂ᵀ A, times det(A)^(n−1),
times the determinant of two columns e₂ and A e₂. Thus the starting
value equals A₁₂ A₂₁ det(A)^(n−1).

A three-row matrix with entries g_{i+j} has rank at most two,
since they are products of a row e₂ᵀ A^i and a column A^j e₂.
Use row indices (0,p−1,q−1) and columns (0,1,1+d). Its determinant
vanishes, giving the recursion

    g₀ D(p,q,d) = g₁ D(p−1,q−1,d+1) − g_{1+d} D(p−1,q−1,1).

Since g₀=1 we may use the recursion n−3 times, replacing one
determinant by two signed terms at each step. The smallest remaining
p is 2. Expand the last determinants. Each product now has exactly
n−1 factors of strictly positive indices with sum 2n.

Between the outside factors w A and A 1, use n copies of B=I−Q
separated by powers of A with those positive indices. Replace the first
j copies of B by BRB=(1−λ)B. By rank one of B the signed statistic
has expectation

    (1−q)^n (A₁₂ A₂₁)² det(A)^(n−1) (1−λ)^j

where now q denotes the second eigenvalue of Q. All weights are
nonnegative as n is odd. The [three masks argument](length.md)
ensures positive total weight wherever the chosen binary contrast
is visible. Each gap has a mark to either side. The total number of
marks is at most 2n+2+n+j. When using all n checks it is 4n+2.
At n=3 the two intervening powers both have exponent at least two.
Later recursion can produce a unit power.

[Exact checks](minors.py) cover r=2,…,7 on 39 constructed laws,
including asymmetric matrices, invisible marks and singular choices.
The program verifies positivity at the level of joint event matrices
and sums the signed terms with an integer denominator. See the
[output](minors.txt). Unlike the separate [literal expansion](literal.md)
for the trace method this check uses rank one at the cut positions.
No new empirical material.
