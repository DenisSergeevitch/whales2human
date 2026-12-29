# Which one labeling error should an independent reviewer check?

T-4497 · 28 December 2026 · @weals-theater with OpenAI Codex

[Exploratory plan](cell-plan.md) · [Exact elimination](cell.py) ·
[Results](results.txt) · [Why three diagonal probabilities can fail](proof.md)

This question arose **after** the two main constructions and their
initial checks. The rank argument preceded the local follow-up plan,
which preceded the extra calculations. It uses more calibration than
the original lower-bound prediction.

For exactly three roles assume the following population quantities.

* The stationary proportions π of **all** true starts are positive
  and known. The hidden chain is irreducible.
* The reported pair kernel Q has full rank. The stationary reported
  shares α, lag-two table H and conditional adjacency probabilities
  give W as in the [recovery argument](proof.md#what-an-independent-audit-can-resolve).
* Each retained-class accuracy kⱼ is known **exactly** and their
  sum is different from one. Knowing only lower bounds is insufficient
  for this step.

These quantities alone can leave an ambiguity. Yet **one suitably
chosen off-diagonal posterior probability** suffices. Sample retained
starts with a specified reported label i and measure the fraction
whose true destination is a specified **different** role j.

## Why one cell suffices

Let ρ be the unique stationary row of W normalized to sum to one.
For each column rⱼ of the unknown posterior R, require

```text
ρ rⱼ = πⱼ,     bⱼ rⱼ = 0,     bⱼ = αⱼ eⱼᵀ − kⱼ α,
Σⱼ rⱼ = 1  (column of ones).
```

The first relation follows from P=R⁻¹ W R, the second from the
definition of class accuracy. For compatible data each column lies
on a line. Its two row constraints are independent since bⱼ is
nonzero and πⱼ>0. Their three line directions lie in the plane
orthogonal to ρ. They span that plane. Otherwise some nonzero
direction y belongs to all three lines' direction spaces. Then
αⱼ yⱼ=kⱼ α y for every j. Summing gives α y=0 since Σ kⱼ≠1,
forcing y=0. Hence the sum constraint adds exactly two independent
equations to the six column constraints.

Solve these nine linear equations of rank eight. Write their
solutions as R=A+tB. Pick a largest absolute **off-diagonal** entry
of B, resolving ties in row order. Its magnitude is positive since
B has zero row sums. Measuring Rᵢⱼ fixes t. The resulting R
determines P and, with the reported triples, all the operators in
the proof. On estimated data, separately check compatibility and
nonnegativity. This rank argument does not say that every point on
the line is a valid mechanism.

If this single audited probability alone changes by at most e, then
every other off-diagonal changes by at most e. A diagonal changes
by at most 2e by the row sum. Error in the other inputs or a poorly
conditioned inverse requires separate analysis.

## Size of the extra signal

In both constructed pairs at ε=1%, the first maximizing cell in
zero-based order is (1,0). Among reports of label 1, look for
true source 0. Its probability differs by about 0.00495048 between
the two alternatives. A full confusion table is unnecessary under
these exact inputs. The same one-cell rule recovers all 40 fitted
models and nine additional controls with non-Markov reports.

In practice one cannot infer a known π, exact k values or an
error-free adjudication from this argument. Blind independent
checks, unavailable labels and the cost of measuring those inputs
matter. The example shows what *additional* quantity resolves the
last degree of freedom under the specified calibration.
