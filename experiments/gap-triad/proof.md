# Why knowing which searches found something can identify the sign

T-4444 · [Plan](plan.md) · [Scope](README.md) · [Exact check](check.py)

## What changes are being counted?

Use a stationary, positive two-state chain, with row transition matrix $P$
and stationary masses $\pi_0,\pi_1$. Put $\lambda=\det P$. Conditional
on the unordered counts of a length $n$ block, the reference is a
uniform permutation, with mean number of changes $2n_0n_1/n$.
At separation $d$ the two roles differ with probability
$2\pi_0\pi_1(1-\lambda^d)$ by the two-state recursion. There are $n-d$
unordered pairs at that distance and $n_0n_1$ different-role pairs in
total. Hence mean actual changes minus mean reference equals

$$
 \frac{4\pi_0\pi_1}{n}\sum_{d=2}^{n-1}(n-d)(\lambda^d-\lambda).
$$

For every $n\ge3$ its sign is $-\mathrm{sign}(\lambda)$, including
zero. This is the stationary fixed-length target in
[#4405](https://github.com/DenisSergeevitch/whales2human/pull/4405)
after [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
A length chosen by outcomes or stopping can give a different target.

## Observable products

For each transition let the probabilities jointly with the destination
role be $F$ for a miss and $D_x$ for a retained mark $x=0,1$. They
are strictly positive and sum to $P$. The marking is independent over
transitions given the role path. A transition may be both hard to
detect and prone to the wrong mark. There are no inserted starts,
stopping, time-order mistakes or extra information from times. Each
additional channel $k$ detects a miss on transition $ij$ with unknown
probability $a^k_{ij}$ strictly between zero and one. Conditional on
the actual transitions and primary marks or misses, assume independence
across channels **and** steps, with no false finds. The channels may
find different misses in the same gap. The *gap answers* need not be
independent, even given both recorded endpoint marks.

Let $R=I-F$, $M_x=R^{-1}D_x$ and $Q=M_0+M_1$. The inverse sums the
possible strings of misses since the row sums of $F$ are less than one.
Write $w$ for the stationary row of $Q$, let $U$ have rows $wM_x$ and
$V$ columns $M_y\mathbf1$. Sample at stationarity of retained reports,
without conditioning the endpoints of a finite run. Then the joint
tables of adjacent marks and marks two retained steps apart are

$$
 G=UV,\qquad J=U Q V.
$$

For any nonempty collection $S$ of channels let $N_S$ be the joint
probabilities of adjacent marks **and** no find by any channel in $S$.
Their sum is the probability of silence in $S$. Use the same
population denominator for each table. Write

$$
 E_{S,ij}=F_{ij}\left[1-\prod_{k\in S}(1-a^k_{ij})\right].
$$

The allowed missed step between the two reports has matrix $F-E_S$,
so $N_S=U(R+E_S)^{-1} R V$. For nonsingular $G$ both $U$ and $V$ are
invertible, and so is each $N_S$. We can form

$$
 L_S=N_S^{-1}G-I=V^{-1}R^{-1}E_S V,\quad
 X_A=\sum_{\emptyset\ne S\subseteq A}(-1)^{|S|+1}L_S
     = V^{-1}R^{-1}F_A V
$$

for every nonempty $A$, where $(F_A)_{ij}=F_{ij}\prod_{k\in A}a^k_{ij}$.
The second identity follows by inclusion and exclusion applied
**after inversion**. Directly intersecting positive gap answers
would also count channels detecting separate events. The desired
missing matrix is $W=V^{-1}R^{-1}F V$, the same expression for the
empty product.

## Completion by nine linear coefficients

Take three channels. Write $y_A(r,s)=r^T X_A s$ with independent
two-component variables $r,s$. Omit braces and commas in subscripts.
Form the coefficient rows of the following five polynomials, each
homogeneous of degree two in each variable pair.

$$
 y_1 y_{23}-y_2 y_{13},\quad y_1 y_{23}-y_3 y_{12},
 \quad y_i y_{123}-y_{ij}y_{ik}\quad
 (\{i,j,k\}=\{1,2,3\},\ j<k).
$$

There are nine coefficients per row. **Require rank five**. The four
unknown coordinate pairs

$$
 r_i^T=e_i^T R V,\qquad s_j=V^{-1}e_j
$$

have a useful property. Evaluation gives $y_A(r_i,s_j)=(F_A)_{ij}$.
Every displayed difference therefore vanishes on the four pairs. These
are independent linear conditions on the nine coefficients. Indeed
the two rows form a basis, as do the two columns, and squared products
of their dual linear functions give the four indicator values. The
five rows consequently span *every* polynomial of this bidegree
vanishing on the pairs.

Solve the nine coefficient equations

$$
 y_1 y_2=(r^T W s)y_{12}+\sum_{a=1}^5 b_a\, f_a(r,s),
$$

where the $f_a$ are the five displayed differences. There are four
unknown entries of $W$ and five scalar coefficients $b_a$. The true
$W$ solves them since the residual vanishes at all four pairs. For
uniqueness, subtract any two solutions and evaluate at each pair.
There $y_{12}>0$ by strict positivity. Thus the difference of the
bilinear forms is zero on a product of two bases and its matrix is
zero. Row independence gives uniqueness of the other coefficients.
No recovery of the bases is required.

Finally $I+W=V^{-1}R^{-1}V$ and $I-P=R(I-Q)$, whence

$$
 P_* = I-(I+W)^{-1}(I-G^{-1}J)=V^{-1}P V.
$$

Take its determinant. Even a competing admissible model with unusual
parameters must obey this same solution if its observable tables
agree. The test is conditional on model membership. Rank five alone
cannot certify that a data source obeys the model.

**Generic here means algebraic.** Inverses and the stationary
two-state law give rational functions in free transition, marking and
search probabilities. All required denominators, the determinant of
$G$ and at least one five-row minor are nonzero at the single exact
point in the [plan](plan.md). The [calculation](check.py) uses rational
row reduction on the measured tables. Clearing denominators proves
failure is confined to a proper polynomial zero set. No prevalence or
numerical stability follows. With three searches each of constant
sensitivity one half, all five rows vanish. The test abstains.
Other rules may still work in special models such as
[#4094](https://github.com/DenisSergeevitch/whales2human/pull/4094).

## Two channels can agree forever with opposite true signs

Here are two interior models. Use

$$
 P=\frac1{1000}\begin{pmatrix}497&503\\500&500\end{pmatrix},
 \quad F=\frac1{40}\begin{pmatrix}4&8\\8&5\end{pmatrix},
 \quad D_0=(P-F)\circ\frac1{10}\begin{pmatrix}8&2\\7&3\end{pmatrix},
 \quad D_1=P-F-D_0,
$$

where $\circ$ is entrywise multiplication. Use sensitivities

$$
 a=\frac1{10}\begin{pmatrix}4&2\\4&8\end{pmatrix},\qquad
 b=\frac1{10}\begin{pmatrix}7&2\\3&8\end{pmatrix}.
$$

For $B=\begin{pmatrix}1&1/80\\0&1\end{pmatrix}$ set $R'=BR$,
$F'=I-R'$, $D'_x=B D_x$, $P'=F'+D'_0+D'_1$.
Define $a',b'$ by $F'\circ a'=B(F\circ a)$ and similarly for $b$.
They have row-order entries $(2/5,12/55,2/5,4/5)$ and
$(283/410,12/55,3/10,4/5)$. Direct multiplication gives
$F'\circ a'\circ b'=B(F\circ a\circ b)$. This last equality is essential
to preserve conditional independence. All entries remain interior
and the transition row sums stay one. These inputs were constructed
after the plan using its row mixing idea. They show failure of
**uniform** identification with two channels. They say nothing about
the frequency of ambiguity or about generic identification with two.

For every subset $S$ this gives $E'_S=B E_S$. Both $M_x$ and
$(R+E_S)^{-1}R$ are unchanged, as is $w$. The probability of any
retained word with a specified silent subset per gap is the product
starting with $wM_x$, inserting $(R+E_S)^{-1}R M_y$ for each next mark
and ending with $\mathbf1$. This proves equality at every length.
Inclusion and exclusion within each gap converts these conditions to
any exact pattern of yes and no answers. Yet $\det P=-3/1000$ and
$\det P'=13/4000$. The expected change excess reverses for every
fixed length at least three. Neither the order of the retained marks
nor these two searches, even on infinitely many gaps, resolve that
example.

## Does the ambiguity need a coincidence?

This extension was derived after seeing the pair and is exploratory.
The ambiguity persists on an open set of physical parameters. To see
this, perturb the first model freely, including the two equal entries
of $a$. Keep the second row of $B$ unchanged. For column $j$ put

$$
 \delta_j=F_{1j}F_{2j}(a_{1j}-a_{2j})(b_{1j}-b_{2j}),\qquad
 h_{ij}=F_{ij}a_{ij}b_{ij}.
$$

Use first row $(u,ut)$ with

$$
 t=(\delta_2-h_{12})/h_{22},\qquad
 u=\frac{h_{11}+t h_{21}}{h_{11}+t h_{21}-t\delta_1}.
$$

These reduce to $t=1/80,u=1$ at the example. For each column let
$A=F_{1j}+tF_{2j}$, $H=h_{1j}+t h_{2j}$ and let $A_a,A_b$ be the
corresponding sums weighted by the two sensitivities. Then
$AH-A_a A_b=t\delta_j$. Compared to $uA$ the new missed entry has
an extra $1-u$ in column one and $-ut$ in column two. Thus
$F'_{1j}uH-u^2A_aA_b$ vanishes by the formula for $u$ in the first
column and the formula for $t$ in the second. This proves the
intersection identity after perturbation. Denominators stay nonzero,
the probabilities remain interior, the tables remain invertible and
the signs stay opposite by continuity. In particular, failures with
two channels cannot be removed by excluding only a proper algebraic
exceptional set of generating parameters while testing against all
admissible rivals.
