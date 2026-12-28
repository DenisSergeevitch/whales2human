# T-4031 · Check a gap and keep both marks

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[Question](../../../theories/current/switch-audit.md) · [Plans and replay](#replay)

Two observers can miss the same start or give it conflicting roles.
Even **which role followed which** can change their joint error law.
Suppose an independent reviewer can establish whether a gap between
records contains any missed starts. Keep the answer linked to **both**
marks in the recorded pair. In this model that identifies whether true
roles change more often than independent draws with their true proportions.

Why keep the second mark? Here are two constructed chains. Both have
the same probability for every recorded string, half coverage and
independent geometric numbers of misses between records. For either
chain, after *each* possible first mark the chance of no miss is 1/2.

| True fraction changing | Independent draws | True λ | Audited moment d |
| ---: | ---: | ---: | ---: |
| 3/8 | 1/2 | 1/4 | −3/320 |
| 11/16 | 1/2 | −3/8 | −11/640 |

The equal first-mark audits above mean **unlinked aggregates** of a
single gap with its earlier mark. Ordered audit rows, or keys that
recover the next mark, can supply both endpoints. For example, with
the first available binary label L defined below, the probability of
L(t) = 1, A(t) = 1 and L(t+1) = 1 is 1/8 + d. It is 37/320 versus
69/640. The two examples differ on this linked event.

These are population quantities. No accuracy claim for a finite table
or conclusion about real callers. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
needed only the preceding mark under its stronger current-state
registration assumption. Unknown locations of missing observations
are also studied by [Perets, Kozdoba and Mannor (2023)](https://proceedings.mlr.press/v202/perets23a.html).
Our input includes a separate audit.

## What to calculate

At true coda starts take a stationary, irreducible binary Markov chain
with transition matrix P. Write a and b for its two off-diagonal entries.
Conditional on the chain, each step independently produces a joint miss
or one observed mark. Its distribution can depend on both states of
that step. A mark can specify which recorder detected the start and
what roles each detecting recorder assigned. No conditional independence,
accuracy floor or agreement between recorders is required. Combining
the lists must preserve true order with no extras, duplicates or wrong
links. Assume eventual detection and stationarity on the retained list.

Choose functions of individual marks. For each function subtract its
**own mean on the entire retained population** to obtain X and Y.
Use consecutive records indexed by t. Let A(t) equal one for zero
misses between records t and t+1. Audit representative gaps sampled
by index, with reliable independent coverage of both endpoints and
the interval. Estimate d over *all* audited gaps, including A = 0.
Recentring within A = 1 would change the target.

```text
g = E[X(t) Y(t+1)]                   c = E[X(t) Y(t+2)]
d = E[X(t) Y(t+1) A(t)]             λ = 1 + (c−g)d/g²       if g ≠ 0
```

Then λ = 1−a−b. With true stationary proportions π, the change
fraction is 2π₀π₁(1−λ), compared with 2π₀π₁ for independent roles.
Negative λ gives excess changes, λ = −1 gives strict alternation.
Even excess changes can come from two independent clocks.
The [finite block comparison](../README.md) conditions on realized counts.

## Why it works

Let F(i,j) be the probability of moving i→j **and** missing, given i.
Use D_m(i,j) for moving and recording mark m. Sum D_m to D. The next
record may follow any number of misses. With I the identity,

```text
P = F + D          M_m = (I−F)⁻¹ D_m = D_m + F D_m + F² D_m + …
Q = Σ M_m          P = I + (I−F)(Q−I).
```

Q is the transition of hidden roles at retained starts. Let wQ = w
be its stationary row, 1 the column of ones. For a centered function
X write M[X] = Σ X(m) M_m, and similarly for Y and D[Y]. Put
u = w M[X] and v = M[Y] 1. Then u1 = wv = 0, and

```text
g = u v            c = u Q v         d = w M[X] D[Y] 1 = u (I−F) v.
```

The gap bit replaces the second retained step by an immediate true
step. The space of columns centered under w is one dimensional and
preserved by Q. Thus Qv = k v with k = c/g. The space of zero-sum rows
is also one dimensional, so uP = λu. Multiply the identity for P on
the left by u and right by v to get λg = g + (k−1)d. This even covers
k = 0. It uses no inverse of Q or F.

**A way to reject the model.** Across all pairs of centered mark
indicators the g matrix must have rank at most one, since u and v
each vary along a fixed line. Both c and d matrices must be scalar
multiples of it. If every g is zero, all u or all v vanish. In that
case abstain. A contradiction at population precision rules out
these assumptions. Agreement cannot verify them or exclude extra
roles, longer memory, unrecognized echoes or misaligned starts.

## Two ways identification fails

**Discarding the second endpoint.** Let J have every entry 1/2,
K = I−J, k = −1/4 and z = 3/5 or 11/10. Put

```text
F = J/2 + (1−z)K      D = J/2 + kzK      Q = J + kK.
```

Each row of F sums to 1/2. On detection, give left only, right only
and both probabilities 1/4, 1/4 and 1/2. Each reports the current
role correctly with probability 3/4 independently. Thus D_m equals
D times a diagonal matrix of mark probabilities given the new role.
M_m equals Q times that same diagonal matrix, independent of z.
All recorded word probabilities agree. The true λ = 1−z(1−k) changes
sign. Use the first available label (left preferred) for both functions,
subtracting 1/2. This gives g = −1/64, c = 1/256 and the d values above.

**Uninformative marks.** Set k = 0 with the same reporting rule.
Every D_m has identical rows, and miss probability is constant.
Outputs at true steps, including misses, are iid with the same law
for both z. Even observing every missed position cannot identify
the sign, the transition probabilities or the change fraction.
True λ is 2/5 or −1/10. All g vanish. In a separate check, choosing
the previous role as the reporting target on one quarter of detections
and the current role otherwise gives g = 5/512 or 15/2816. Both have
c = 0 and d = 3/512. The formula recovers both λ values.

[What survives with more information](operators.md) shows why
the **fraction** changing can remain ambiguous even with full pair
rank and why the complete law of recorded marks with miss counts
can nevertheless be recovered.

## Error in the verification

At fixed g,c, a wrong bit on at most ε of gaps moves d by at most
ε max|XY|. Multiply this by |c−g|/g² for a bound on the λ error.
If the resulting interval touches zero, withhold the sign. In the
first table ε = .01 gives a bound of .20. Independent flips with
probability .01 give λ estimates .2525 and −.36. Flipping with this
probability only when both reported bits are one gives 401/1600 and
−297/800, within the smaller bound 3/64. For k = 0 and mixed targets,
the second example has a bound 176/375 under a one percent budget,
too large to certify its sign. These are perturbations of population
moments. Tiny g, sampling error, differential audit coverage or a
wrong observation model may make the method unusable in practice.

## Replay

[Binary plan](plan.md) · [Operator plan](operator-plan.md) ·
[Follow-up for dependent gaps](unequal-plan.md) ·
[Method credits](../../../SOURCES.md#s4031m-operator-methods)

Python 3.12, standard library. From the repository root run

```sh
python3 -I experiments/switch-audit/model/check.py
python3 -I experiments/switch-audit/model/operators.py
```

[check.py](check.py) uses [rational matrices](laws.py) on 3,969 models
and all 64 ordered pairs of mark indicators. It scores 253,976 pairs
including 8,896 with c = 0 and abstains on 40. All identified values
agree exactly. No matrix restriction failed. The signs of the true and
retained **hidden** eigenvalues are opposite in 328 models.

| True λ by retained k | k < 0 | k = 0 | k > 0 |
| --- | ---: | ---: | ---: |
| λ < 0 | 1,520 | 17 | 164 |
| λ = 0 | 231 | 105 | 231 |
| λ > 0 | 164 | 17 | 1,520 |

All 5,184 additional comparisons in 81 strictly alternating models
pass. Grid frequencies are properties of the chosen tests. They do
not estimate field prevalence. See the [independent check](../README.md)
and [operator replay](operators.md#checks) for separate comparisons.
