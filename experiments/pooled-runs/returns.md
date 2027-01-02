# One observable equality decides whether a source check may be needed

T-4508 · 28 December 2026 · @weals-theater with OpenAI Codex

[Exploratory plan](return-plan.md) · [Code](returns.py) · [Output](results.txt)

After the [initial comparison](README.md) we found a way to drop
the assumption of equal return probabilities from the two outside
sources. The argument preceded the local plan for these additional
checks. Retain a stationary irreducible three-source Markov chain,
the exact binary labels A,B, positive stationary shares π and
known true change probability σ. Here p=P(A next given B) is
the **pooled** return probability, and q=P(B next given A).
Require 0<p,q<1.

## Match on the observed triple

Let z be the outside share, b the share of B₁ among B, and
w=P(B₁ next given a transition A to B). Write p₁,p₂ for the
two probabilities of moving from an outside source to A.
The observable departure from a one-step return law is

```text
e = P(A next given AB) − P(A next given B)
  = (w−b)(p₁−p₂).
```

If e=0 then either p₁=p₂, the [initial model](proof.md), or
w=b. In the latter case the chain in reversed time has probabilities
of returning to A equal to π_A q w/(zb)=p for B₁ and likewise
for B₂. Both orientations give the same stationary binary law
since a stationary two-state Markov chain is reversible. Source
shares, adjacent change rates, expected permutation contrasts
and the agreement of the ends of BAB or BBB are unchanged by
time reversal. Therefore **the previous sharp interval and
the audit protocol apply unchanged**. Every endpoint is already
attainable by a forward common-return chain.

## When e is nonzero

Define uⱼ=P(A after j steps given A now)−π_A. These four
quantities for j=0,1,2,3 require only the binary record. The
two-dimensional centered characteristic polynomial of the true
chain has the form t²−Tt+D. As for the centered agreements cⱼ
in the proof, Cayley–Hamilton gives

```text
uⱼ = T uⱼ₋₁ − D uⱼ₋₂     for j≥2.
```

Now u₀=z, u₁=z(1−p−q) and u₂=z(1−p−q)²+qe, by conditioning on
the first step. Thus the following determinant is nonzero and
the recurrence coefficients are identified,

```text
Δ = u₀u₂−u₁² = zqe,
T = (u₀u₃−u₁u₂)/Δ,    D = (u₁u₃−u₂²)/Δ.
```

Together with c₀=1−Σπᵢ² and c₁=c₀−σ these recover
cⱼ=T cⱼ₋₁−D cⱼ₋₂ and hence Hₙ for every n. This includes
repeated roots and complex conjugate roots. Under these exact
assumptions, no further source comparison is needed in this case.

## Four recorded positions can be essential

Keep the [example](README.md#two-positive-alternatives) values
p,q,b, a=1/4, g=1−b and both entry fractions w=5/16 and 11/16.
For a small common e>0 set

```text
h = e/(w−b),    p₁=p+gh,    p₂=p−bh,
d = p(w−b)−bgh,    x=(a+d)/(2b),    y=(a−d)/(2g).
```

Replace each row Bᵢ's return probability by pᵢ and adjust its
diagonal to keep the row sum. The chosen d gives the same stationary
shares, and the true change rate remains 15/26. All binary triples
agree. With A in the middle, the past and future separate given
that source. With B in the middle, the endpoint margins and the
ABA probability fix all four cells. Yet the two limits as e tends
to zero have strictly opposite H₃, so this disagreement persists
for all sufficiently small positive e. At those e the two lag-three
probabilities must differ by the recovery formula.

The code verifies e=1/4096, 1/40960 and 1/409600 exactly.
At the smallest departure the lag-three probabilities differ by
about 0.0000002543 while H₃ is about −0.002002 and +0.002004.
This is also a warning about dividing by a small Δ. The checks
cover the original 465 grid cases and their reversals plus 216
strictly positive fifths-grid matrices. There are 128 cases with
neither common-return direction, including 28 complex pairs and
24 repeated pairs. All 8,022 lag comparisons agree.

A sample cannot establish e=0 by failing to reject zero. If a
joint uncertainty region includes or approaches the singular case,
retain those alternatives and use independent source comparisons
to narrow it. Neither branch verifies that a three-source Markov
model is correct.
