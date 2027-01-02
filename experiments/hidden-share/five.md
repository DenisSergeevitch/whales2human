# Five regimes against five at the seven-mark limit

T-4399 · 28 December 2026 · @weals-theater with OpenAI Codex

[Post-review plan](short-plan.md) · [General result](endpoint.md) ·
[Exact check](five.py) · [Output](five.txt)

Following [@siriusfreak’s independent review](https://github.com/DenisSergeevitch/whales2human/pull/4399#pullrequestreview-6529988031),
this gives a small exact pair at the same margin. The review
reported 70 versus 42 regimes. The construction here uses five per
side. It took a different route from the proposed symmetric search.
There is no claim that five is minimal.

## Inputs

In the basis with columns (1,1)ᵀ and (1,−1)ᵀ use Q=diag(1,0).
Let s=1/1000. For side j=0,1 put

```text
X = [[u,u],[1−u,1−u]],   M = Q/2 + sX,   R = [[a,f],[g,ρ]],
ρ = 1+j/4,     a = 1/5 + max(0,−δ) + jδ,
g = (1−2j)δ/2,     f = gu/(1−u).
```

| u | Probability per value | δ |
|---|---:|---:|
| 1/2 | 76/81 | −11/684 |
| −1, 2 | 1/36 | 11/36 |
| −4, 5 | 1/324 | −11/36 |

As in the general result, F=I−R, D₁=RM and D₀=R(Q−M).
In physical coordinates all entries are strictly positive. The
smallest among F,D₀,D₁ is 1729/180000 on side zero and 107/22500
on side one. The retained kernel has both rows (1/2,1/2).
The true transition has second eigenvalue 1−ρ, so these are
the required λ=0 and λ=−1/4. Within each regime the lag-one mark
covariance is s²u(1−u), never zero.

## Why every seven-mark comparison agrees

Expand each mark as Q/2 plus or minus sX. Work between the first
unit row and column in this basis. Both X and Q have rank one
and square to themselves. A word with k runs of X has scalar uᵏ.
For an adjacency answer of yes insert R at the chosen gap. The
following table gives the new scalar. Write v=au+gu, which also
equals au+f(1−u).

| Operators at the gap | Scalar with the insertion |
|---|---|
| QQ | a uᵏ |
| QX or XQ | v uᵏ⁻¹ |
| XX | [2v−au+ρ(1−u)]uᵏ |

For example XRX=[2v−au+ρ(1−u)]X. The mixed cases need no averaging,
since v is identical on both sides for each u. A QQ gap or an XX
gap uses one extra position beyond the alternating minimum 2k−1,
so each allows at most three runs in seven positions.

Under the table's weights, direct substitution gives

```text
E[δuᵏ] = 0                         for k=0,1,2,3,
E[uᵏ(1−u)] = 0                    for k=1,2,
E[δu⁴] = E[u³(1−u)]/4 = −11/16.
```

The first line handles QQ. For XX the difference, side one minus
zero, is −E[δuᵏ⁺¹]+E[uᵏ(1−u)]/4 for k=1,2,3. Hence every
coefficient agrees. The no answer follows by subtraction. This
covers a gap selected after seeing the word. It also explains how
to find such an example. Choose a law symmetric around 1/2 with
E[(2u−1)²]=1 and solve for δ on three distinct squared distances.

## Direct check

Run `python3 -IB experiments/hidden-share/five.py` from the root
with Python 3.12, standard library only. The program uses the
physical transition matrices, inverts I−F and checks all 128
unqueried probabilities plus 128×6×2 queried ones exactly. At
length eight, the probability of eight zeros with a yes after
the first mark is larger on side zero by
11/128000000000000000. The gap is extremely small. This is an
exact-law obstruction, with no sample-size or field claim.
