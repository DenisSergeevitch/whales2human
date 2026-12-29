# Joint projection bounds

28 December 2026 · T-4410 · Performed by: @weals-theater with OpenAI Codex

The fixed (date,type) quotas allow substantially sharper bounds.
Treat each type separately. Names that never share a date, directly
or through other names, can be handled in separate components. The
largest component has eight names in S01 and four in S19A. A name
absent after omitting a date can be skipped.

For integer projected values $z$ let $S_i$ be the sum assigned to
name $i$ and $n_i>0$ its fixed count. Within-cell scatter is

$$V=\sum z^2-B,\qquad B=\sum_i S_i^2/n_i.$$

For a set $A$ of names let $n(A)$ be its total count. Define $L(A)$
as the sum, over dates, of the lowest $k_d(A)$ observations that day,
where $k_d(A)$ is the total quota of $A$ that day. Both $L$ and
$n$ are additive over dates, so omitting a date just subtracts its
contribution before the following calculations.

## Exact minimum of V

At a maximum of $B$, order the names by their combined means over
all dates. If $i$ comes before $j$ but receives a strictly larger
value on their common date, swapping those two values improves $B$
by

$$2\delta(S_j/n_j-S_i/n_i)+\delta^2(1/n_i+1/n_j)>0,$$

where $\delta>0$ is their difference. This contradicts maximality.
Thus one common order suffices. Allocate each date's sorted values in
successive blocks of the required sizes. For any prefix $A$ ending
in $i$, the sum assigned to $i$ is $L(A)-L(A\setminus\{i\})$.
Starting with $f(\varnothing)=0$, use

$$f(A)=\max_{i\in A}\{f(A\setminus\{i\})+
 [L(A)-L(A\setminus\{i\})]^2/n_i\}.$$

This is exact: some maximizing order is represented and every tested
order is feasible. Subtract the final value from $\sum z^2$.

## Upper bound for V

Choose blocks of names in decreasing order of attainable lower means.
With earlier names $P$ already assigned, select a nonempty subset $A$
of those left maximizing

$$\lambda_A=[L(P\cup A)-L(P)]/n(A).$$

Append $A$ to $P$ and repeat. These means are nonincreasing because
the earlier choice could have included the next block and achieved
the weighted mean of the two. Give each name $i$ in $A$ the same
coefficient $\lambda_i=\lambda_A$.

By completing a square,

$$B\ge 2\sum_i\lambda_i S_i-\sum_i n_i\lambda_i^2.$$

To minimize the linear term on each date, give the smallest values
to names with largest coefficient first. This order attains all
prefix totals at the chosen block boundaries, so its linear sum is
$\sum_A\lambda_A[L(P\cup A)-L(P)]=\sum_i n_i\lambda_i^2$.
Thus every assignment satisfies $B\ge\sum_A n(A)\lambda_A^2$.
This bounds the maximum of $V$ from above. Equality is not required.
All comparisons in these calculations are exact.

The method computes a minimum for each direction separately. Their
assignments need not coincide. The final slope bounds are enclosures,
not claims that either endpoint is attainable.
