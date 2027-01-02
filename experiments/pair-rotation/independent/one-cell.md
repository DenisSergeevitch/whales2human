# When can the third pair report a single number?

[Post hoc question](axes-plan.md) · [Independent implementation](partial.py)
· [Counts](axes.txt) · [Common notation and family](check.md)

Suppose the joint quiet tables for AB and AC, including both
endpoint labels, are available along with the lag-two sum z.
For BC keep just the **unconditional frequency of two negatives**,
out of all assignments to BC, ignoring both endpoint labels. One
cell of the *joint* BC silence table with labels also works. The
following sufficient check assumes a compatible population law.
It does not certify the mechanism's assumptions.

## Are the off-diagonal directions unique?

For a prospective row r = (t,1) and column s = (u,1)ᵀ put
$z_S=r Z_S s$, where $Z_S=N_S^{-1}G$. On a physical off-diagonal
position $z_∅$ is nonzero and the following equations hold.

$$
z_∅ z_{AB}=z_A z_B,\qquad
z_∅ z_{AC}=z_A z_C,\qquad
z_B z_{AC}=z_C z_{AB}.
$$

Take the gcd of the three pairwise resultants in u. Check every
positive real row root. For two quadratic rows with coefficients
(a,b,c) and (d,e,f) in descending u order, if db−ae is nonzero,
the only possible u is (af−dc)/(db−ae). Discard u positive and any
candidate with $z_k/z_∅<0$. A physical u is negative because V is
positive and invertible. The retained column of $W=V^{-1}$ has
opposite signs. Row ratios must be positive since $T=(I-F)V$ has
positive entries.

Form $A=G^{-1}J$ from the lag-two table. Since $TAW=D_0+D_1$ and
$TW=I-F$, a physical **off-diagonal** direction must have
$(rAs)/(rs)<0$. Its numerator represents retained mass and the
denominator is proportional with the same scale to a negative miss
entry. For any two candidates the signs of their two values of
$z_∅$ must be opposite. Indeed, W's two second-row entries have
opposite signs, both rows T have positive scale and both matching
off-diagonal entries are negative. Exchange the columns to obtain
the diagonal positions. Both crossed ratios $(rAs)/(rs)$ must be
positive.

If these necessary tests leave one unordered pair of directions,
any compatible law uses those directions. In the examples we divide
out the two known rational generating roots as **certificates**
and check the remainder with a Sturm sequence. This avoids treating
numerically near roots as equal. The examples have nonzero elimination
denominators. A zero denominator or an unresolved sign needs another
test. We first explored the extra roots numerically. The reported
exclusions use exact rational intervals.

## Why one frequency can then suffice

Normalize W by its row sums, and use the two crossed diagonals,
each divided by its value for the empty subset. For each one let
$m_k$ be the normalized singleton and $c_{jk}=m_jm_k-m_{jk}$.
The known relation $c_{jk}=(m_j-b_j)(m_k-b_k)/f$ gives

$$
c_{AC}(m_B-b_B)=c_{AB}(m_C-b_C).
$$

If these two linear equations are independent, they fix $b_B,b_C$.
For a compatible model independence is equivalent to different
diagonal sensitivity ratios $a_{ii,B}/a_{ii,C}$, since
$(m_B-b_B)/(m_C-b_C)=b_B a_{ii,B}/(b_C a_{ii,C})$.
The code verifies this on the generating model after showing its
directions are the only possible ones.

Each diagonal miss must satisfy
$f=(m_A-b_A)(m_B-b_B)/c_{AB}$. Hence for any two feasible solutions
with $b'_A=b_A+δ$,

$$
 f'=f-δ(1-f)/(b_A a_{ii,A}),\qquad
 L_i=(1-f')/(1-f)=1+δ/(b_A a_{ii,A}).
$$

Thus T changes only by the positive row scales L and so does
$D=T A W$. The off-diagonal singleton ratios already fix every
$b_k(1-a_{ij,k})$ off the diagonal. The diagonal equations force
the updates in [the row-scaling calculation](check.md#why-the-missing-pair-separates-this-entire-perturbation).
The two models therefore have exactly that relation for the
quantities affecting total BC silence. There is no need to fix
the individual split of D across the reported labels.

If δ is positive, the diagonal entries of K there decrease strictly,
as $L_i/f'_i$ increases, with the other entries unchanged. Even if
the feasible parameter set is disconnected, at the two endpoints

$$
K_2^{-1}-K_1^{-1}=K_2^{-1}(K_1-K_2)K_1^{-1}
$$

is entrywise positive. The two inverses are positive by construction.
All entries of the BC silence table therefore increase, as does its
sum. Agreement on that sum forces δ = 0. This fixes F and D and
hence det P. A known hub alarm probability already fixes the same
parameter, under these uniqueness conditions.

## Scope

Run `python -IB partial.py`. The primary and three boundary-family
examples have four positive row roots each, and the extra fresh1
mechanism has six. Only one unordered axis pair survives on each.
Thus the reduced BC requirement is sufficient there. Nine pairs
survive the necessary screens in double and two in fresh2. These
counts do not establish distinct admissible solutions. A full BC
table supports the [separate reconstruction](check.md) in all cases.
