# Independent check using one sum of two word probabilities

28 December 2026 · @weals-theater with OpenAI Codex

[Check design](plan.md) · [Forward laws](corners.py) ·
[Reconstruction](resultants.py) · [Expected output](check.txt) ·
[Reducing the third pair to a single number](one-cell.md)

Run in this directory with Python 3.12, standard library only.

```sh
python -IB corners.py
python -IB resultants.py
```

For @weals-theater's [#4496](https://github.com/DenisSergeevitch/whales2human/pull/4496)
we used the same planned generator and prior examples from
[#4474](https://github.com/DenisSergeevitch/whales2human/pull/4474).
The second implementation forms the starting mark from true stationary
flux and eliminates the two continuation unknowns directly. All
realized models are interior in their primary outcomes and sensitivities.
The two runs without alarms and one new example also test zero alarm
probabilities, which are allowed at the boundary. No field inputs.

## What actually fixes the sign

Write G for the adjacent label law and J for the label law at distance
two. Given stationarity, J is determined by the primary label frequency
and z = Pr(000) + Pr(010). This is a sum over the middle label in a
three-*mark* word, unrelated to asking three searches at once.

We recover the diagonal and off-diagonal directions from the seven
joint no-find matrices, including G. Use the notation of the main
argument. For the row and column directions use (t,1) and (u,1)
instead of normalizing their first entries. Positivity and nonsingularity
permit this normalization at both physical positions.

Each of the five conditions is quadratic or lower in u, with
polynomial coefficients in t. Two such polynomials with coefficients
(a,b,c) and (d,e,f) in descending order must satisfy

$$
(af-cd)^2-(ae-bd)(bf-ce)=0
$$

at a common root. The ten pairwise resultants supply a second
elimination test. If their polynomial gcd has degree two,
the two distinct true row directions exhaust its roots. At each root
require a degree-one gcd in u. These tests are sufficient given
compatibility. The code treats rational examples only.

Let W be the inverse of V, obtained by scaling the crossed column
directions to sum to the vector of ones. For each diagonal, let m be
its normalized entries and write $c_{ij} = m_i m_j - m_{ij}$. We solve
all linear equations

$$
c_{ij}(m_k-b_k)=c_{ik}(m_j-b_j)
$$

on both diagonals by elimination. Require full column rank.
Then $f = (m_1-b_1)(m_2-b_2)/c_{12}$ recovers each diagonal miss.
Rescale the recovered rows to form T = (I−F)V, so TW = I−F.
From the lag-two sum alone the total retained mass and determinant are

$$
D=D_0+D_1=T G^{-1} J W,\qquad
\det Q=(z-\Pr(0)^2)/\det G .
$$

The true transition matrix is F+D. For a compatibility witness let
$H(x)$ be the three-mark table with middle label 0, upper-left entry x,
row sums from column 0 of G and column sums from row 0 of G. Intersect
the strict entrywise inequalities

$$
0 < T G^{-1} H(x) W < D .
$$

The midpoint of this open interval gives one $D_0$. Use $D-D_0$ for $D_1$.
Then regenerate **every supplied table** and z, also checking positivity
and stochasticity. The split need not be the generating split.

All 54 rational cases pass. They include all six channel orders on
two previous examples with and without alarms, three boundary-family
points and two extra mechanisms. The three determinants and total
retained, miss and search parameters match the generator up to hidden
names. Two controls stop at a singular G and at unresolved row axes.
The latter failure alone proves no ambiguity.

## Why the missing pair separates this entire perturbation

Start at a valid model, add δ to $b_A$ and write $f_i = F_{ii}$,
$c_i = b_A a_{ii,A}$ and $L_i = 1+δ/c_i$. Use the interval on which all
perturbed rates are admissible. The primary miss diagonal becomes
$f'_i = 1-L_i(1-f_i)$. On that diagonal set

$$
a'_{i,A}=L_i b_A a_{i,A}/(b_A+δ),\qquad
a'_{i,k}=L_i f_i a_{i,k}/f'_i\quad(k=B,C).
$$

Off diagonal leave $b_k(1-a_{ij,k})$ fixed. This is the same family
written as direct row scaling. In particular I−P' = L(I−P), where
L denotes the diagonal matrix. Thus the determinant slope in the
specified boundary example is exactly −81/28. Each primary and
permitted quiet transition operator is unchanged in the code.

Even **total** BC silence is strictly increasing along this family.
Write $K = L^{-1}(I-F'_{BC})$ with $F'_{BC}$ the miss matrix after
requiring both B and C to miss that event. The off-diagonal entries
are constant. Suppressing i on the right,

$$
K_{ii}=1-f+f(a_B+a_C)-(L_i/f'_i) f^2 a_B a_C,\qquad
K'_{ii}=-f^2a_B a_C/(c_i(f'_i)^2)<0 .
$$

The derivative of its positive inverse is $-K^{-1}K'K^{-1}$, strictly
positive entrywise. The BC silence table is this inverse multiplied
on the left by the common positive initial mark flux and on the right
by the original positive two-column mark totals, with constant factor
$(1-p_B)(1-p_C)$. Hence every cell increases. This separates the whole
row-scaling family. Other mechanisms with different axes would require
a further argument.
