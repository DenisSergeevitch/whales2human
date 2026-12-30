# An independent check using two null spaces

T-4506 · 28 December 2026 · @weals-theater with OpenAI Codex

[Local plan](independent-plan.md) · [Standalone code](independent.py) ·
[Output](independent.txt)

A second Codex agent read the main implementation and predictions
before this check. The same synthetic inputs and observable coordinate
change are used. A different absorption calculation, axis recovery
and linear system check the result. This is a cross-check of the
method and numbers within one study.

## Results

All 42 planned benchmark fits recover the parameters up to the
common swap of true roles. At reciprocal alarm shifts −1/1000
and +1/1000, the true second eigenvalues are +81/28000 and
−81/28000 respectively. Under transport, reviewer B's enlarged
intervals distinguish the models. On the positive-shift model
change only B's response on planted events to the negative-shift
model's sensitivity. **All 48 joint cells now match**. This
includes both answers for each possible pair of endpoints, each
design and reviewer, keeping the middle label on enlarged intervals.
Assuming transport recovers the negative-shift model, with the
opposite true shuffle sign. Both fits and all 2,064 cells over
the 42 controls plus this violation also matched the primary
implementation in a local comparison.

## From the true chain to four arms

For each reviewer use twelve transient states. Track the hidden
role, whether the reviewer has detected anything and whether
middle label 0, middle label 1 or no further middle mark is required.
A natural miss advances the hidden chain and may set the detection
flag. A required middle label does the same while removing that
requirement. A mismatch with a required label discards the path.
The next retained endpoint absorbs with its label and the current
flag. Use the alarm once in the initial flag, and the stationary
true-step flux through each left mark as the starting distribution.
Solve all four absorbing columns together by rational elimination.

To recreate the shifted inputs put bₖ=1/(1−pₖ) for the reciprocal
survival of the interval alarm, and eₖ=bₖ times the per-start
failure probability. Increase b_A by δ. Multiply row i of I−F
and of both D matrices by

```text
lᵢ = 1 + δ / (b_A − e_A,ᵢᵢ).
```

Indeed, holding e_A fixed, the diagonal relation
b′_A−F′ᵢᵢe_A,ᵢᵢ=lᵢ(b_A−Fᵢᵢe_A,ᵢᵢ) gives this multiplier.
Keep every off-diagonal e entry fixed and solve the same relation
for the other reviewers' diagonal e entries. This derives the
shift directly without estimating it from the answer tables.

## From the four arms back to the chain

Write G,Hₓ for unrestricted pairs and triples with middle x.
For reviewer k let Nₖ,Yₖₓ be their quiet counterparts. Set

```text
E₀ₓ = G⁻¹ Hₓ,
Eₖₓ = Nₖ⁻¹ Yₖₓ Nₖ⁻¹ G,       Zₖ = Nₖ⁻¹ G.
```

For row direction u and column direction v write
rₖₓ=uEₖₓv. At each of the four genuine combinations the ratio
between the two labels is common across groups under transport.
Hence rᵢ₀rⱼ₁−rᵢ₁rⱼ₀ vanishes. Each polynomial has bidegree
(2,2) and a 3 by 3 coefficient matrix C in the coordinates
(u₀²,u₀u₁,u₁²) and (v₀²,v₀v₁,v₁²).

The two genuine directions on each side span planes U,V in
these quadratic coordinates. Each C maps V into the one-dimensional
orthogonal complement of U. If rank C is two, its right null
line must therefore lie in V. Its left null line lies in U.
Find these lines by cross products. Two independent null lines
on each side determine the two planes uniquely. Intersect each
with the quadratic coordinates by one quadratic equation.
The present implementation checks rational finite roots and the
rank conditions of the examples. It is a sufficient procedure.
Failure of the rank or root checks establishes no ambiguity.

Keep the first coordinate of each recovered row equal to one
and collect the rows in L. Scale the recovered columns into W
with W1=1. Try both column orders. Write r=LW, zₖ=LZₖW.
Entrywise ratios of LEₖ₀W to LE₀₀W give eₖ. With unknown row
scales sᵢ, the physical I−F equals diag(s)r. The diagonal
equations are linear in the two scales and alarm reciprocals,

```text
bₖ = eₖ,ᵢᵢ + sᵢ (zₖ,ᵢᵢ − eₖ,ᵢᵢ rᵢᵢ).
```

Solve the four equations jointly. Recover Dₓ=diag(s)LE₀ₓW and
the sensitivities from eₖ/bₖ. Require regeneration of all cells,
including the second label and both answers.

Run `python3 -IB experiments/planted-gaps/independent.py` from the
repository root with Python 3.12, standard library only.
