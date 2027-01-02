# A bound for a recipient choice shared across time

[Results](results.md) · [Code and replay](README.md) · [Credits](sources.md)

## The prediction budget

Index all eligible wearer-minutes by $j$, including those without an alarm. Write $y_j$ for the binary outcome, $p_j$ for a frozen forecast and $b_j=(y_j-p_j)^2$. If changes outside a set $S$ are forbidden, then

$$
N\bigl(\mathrm{BS}(p)-\mathrm{BS}(q)\bigr)
=\sum_{j\in S} (b_j-(y_j-q_j)^2)\ \le\ \sum_{j\in S} b_j .
$$

Equality is attainable by an oracle setting $q_j=y_j$ there. If forecasts may only increase, remove the terms with $y_j=0$ from the right. This is a sample-specific bound. It says nothing about changing the base fit or learning from these observations to change other minutes.

A matched stretch $i$ offers two possible recipient targets. If a emitted the sound, use b's own next minute and history. If b emitted, use a's. The resulting maximum savings are $A_i$ and $B_i$, respectively. The orientation is important. The oracle is constrained to one choice per stretch. There are 44 eligible stretches on the 10 s rule and no target collisions. In general a repeated minute must be credited only once. [deadlines.py](deadlines.py) can allocate a repeated credit to either triggering stretch.

## When choices conflict

Follow [T-1573](../listener-choice/checks.md#why-one-click-matters) with the first paired listing in each stretch. Set $x_i$ to the time on a and $u_i$ to the time on b plus 4230 s. Define $d_i=u_i-x_i$. An unknown correction $e$ on b satisfies $|e(u)-e(v)|\le\rho |u-v|$ with $\rho=50/10^6$. We allow the true caller's own mark to be later by as much as $\tau=0.020$ s. No absolute timestamp bound is needed.

- a calling implies $e(u_i)\ge L_i=-d_i-\tau$.
- b calling implies $e(u_i)\le U_i=-d_i+\tau$.

More generally replace $-\tau$ by a signed floor $f_i$ in $L_i=f_i-d_i$ and $U_i=-f_i-d_i$. A depth check can use $f_i=(|z_{a,i}-z_{b,i}|-h)/c$. If

$$L_i > U_j+\rho|u_i-u_j|,$$

a on $i$ precludes b on $j$. Equality does not exclude a choice. The implication graph has an arc from $i$ to $j$. For this order screen the conditions suffice. Given any closed set of a choices, take the maximum of the cones $L_i-\rho|u-u_i|$ from that set. The result changes no faster than $\rho$, meets every required lower bound and, by the implications, every remaining upper bound. If the set is empty a low constant works. A reference interval can be added as a mandatory lower and upper bound at its own time. This is the lower bound obtained by taking a supremum of cones in T-1573. It supplies a clock in the **relaxed ordering model**. It does not supply a whale trajectory.

## From three disjoint conflicts to a packed certificate

Ignoring conflicts gives $G=\sum_i\max(A_i,B_i)$. For a choice other than the better one, the loss is $\Delta_i=|A_i-B_i|$. Put a source arc of capacity $\Delta_i$ on nodes preferring a, and a sink arc of that capacity on nodes preferring b. Give each implication capacity $1+\sum\Delta_i$ in integer units. Any finite affordable cut respects the implications, and its cost is exactly the loss for that choice. Minimizing it maximizes the available savings. This is the [maximum closure problem](https://doi.org/10.1287/mnsc.22.11.1268). No claim of priority for the graph construction is made.

[T-1573](../../theories/failed/listener-choice.md) showed that three disjoint conflicts suffice for its depth optimum. We reproduced that optimum by enumeration and by flow. On the new Brier table, maximum-weight bipartite matching finds 14 disjoint conflicts and an upper gain of 0.00495411. That already excludes 0.005. [transfer.py](transfer.py) verifies nonnegative integer vertex prices covering the edge weights with equal total. Sharing a node's loss budget across conflicts tightens the result to 0.004879705. Its purpose is a sharp bound and a compact witness.

Interpret [order-certificate.json](order-certificate.json) as follows.

- `scale` is one billion. Each `choices` row contains the larger rounded saving, the smaller one and an example bit (one selects the smaller). Pairs are numbered from zero after sorting on their two released ceiling values. No key to tag time is needed.
- Each `conflicts` row gives two zero-based indices, a charge and the floor of 1,000 times the critical rate in ppm. The last field must exceed 50,000. Both higher-paying choices cannot be selected. Charges touching one item never sum to more than its loss. A valid assignment must therefore forgo at least the sum of all charges.
- In integer units the sum of the individual maxima is 14,433,071,129. Subtracting 2,219,169,664 gives **12,213,901,465**. A feasible choice of equal cost proves tightness for the rounded table. Among 348 directed incompatibilities at 50 ppm, 25 suffice for this upper bound. The full solver also verifies the clock against all active constraints.
- [Order.lean](Order.lean) proves the accounting, absence of overcharging, upper bound, finite example and comparison with 1/200. It takes the conflicts as hypotheses. An improvement bounded in billionths by the selected entries has its integer ceiling bounded by their sum. [lean_data.py](lean_data.py) compares all finite records with the JSON. [public.py](public.py) reconstructs the latter from the original data. [oracle_check.py](oracle_check.py) uses a separate forecast fit and linear constraints. The kernel does not check the sensor data, numerical regressions or physical assumptions.

Both upward and downward rounded problems were solved. They differ by at most 44 billionths **before** division by 2,503. In the order-only experiment the graph changes only when the allowed rate reaches an edge threshold. With free offset and 20 ms slack, just below 73.300602 ppm the maximum rounds up to 0.00499148. At the crossing it exceeds 0.00505431. [Order results](expected/order.json). This threshold concerns the hypothetical oracle score, distinct from the stroke-count sensitivity below.

## Motion restrictions and why a range fit is insufficient

In the stronger test, use $X_i=1500e(u_i)$ and $R_i$ equal to the distance between the two asynchronous tag positions. With $s_i=+1$ for a calling and $-1$ for b, require

$$
R_i\ge |z_{a,i}-z_{b,i}|,\qquad
|R_i-s_i(1500d_i+X_i)|\le 30\ \mathrm{m}.
$$

Impose $|e(43200)|\le1$ s. From one observation to the next the coordinate changes are bounded by $1500\rho\Delta u$ and $v(\Delta x+(1+\rho)\Delta u)$ respectively. The second bound follows by moving both ends of the segment, each at most $v$ metres per second. We checked that the observations are ordered alike on both clocks. These are necessary scalar constraints.

For a fixed sign each observation is a region bounded in $X,R,X+R,X-R$. A rectangle of the two allowed increments expands this convex polygon exactly by adding the respective support widths. Then intersect with the appropriate band and reduce to tight axis projections by eliminating the other coordinate. This is a two-dimensional application of the [octagon representation](https://arxiv.org/abs/cs/0703084). Keep the **union** over choices, with extrema for each region. Replacing it by one convex hull can admit unsupported clocks. The implementation uses even integer input facets so that crossing diagonals keep their exact half-unit endpoints. Each component optimum can have a different witness. A comparison such as R−S is optimized jointly.

A lost stretch contributes neither charge nor a spatial constraint in the joint deletion model. The clock and range allowances continue to accumulate across the gap. The recurrence keeps the number lost, reached region and best accumulated score. [Explicit enumeration](expected/enumeration.json) checks all single and double omissions. For the prefix result we only allow an omission among **earlier** stretches. We determine the possible current sides before permitting deletion of that stretch as an anchor for later ones.

For an explicit track, fix one admissible clock and direction vector. The distance band at each point yields an interval of nonnegative horizontal separations. The maximum horizontal step for either tag is $\sqrt{(v\Delta t)^2-(\Delta z)^2}$ on its own corrected clock. Propagate intervals using the sum of those steps. On a single horizontal line a change in separation can be split between the tags within their two budgets. Round allowed intervals and movements inwards and recheck squared distances and both speeds with rational arithmetic. These tracks fit the **selected instants**. The test leaves intermediate samples, exposure logs and surface positions unchecked.

Two examples show why it matters. Omitting stretch 30 gives a minimum R−S of −10 on 43 cases under the scalar inequalities. At scores ≤−8 the horizontal movement is short by at least 0.237 m. An explicit track attains −6. Omitting 31 gives −8 on the scalar screen, but scores ≤−6 need at least 66.420 m more horizontal travel than allowed. The attainable minimum is −4. See the [post hoc derivation](geometry-plan.md) and [checked examples](expected/certificate.json). In the 50-start model, losing the positive R−S guarantee as the rate increases takes between 71.140050 and 71.140099 ppm. This is a sensitivity of the count comparison. It is not the oracle Brier threshold.

## Timing and independence

The rate-only ceiling discards the depth floor, positions, speed, the six non-scored stretches and the clock reference. A missed direct path exceeding the permitted order error, a third whale, wrong links or clock jumps can invalidate even this bound. The same physical encounter underlies all these calculations. Separate clock fits provide no independent biological replication.
