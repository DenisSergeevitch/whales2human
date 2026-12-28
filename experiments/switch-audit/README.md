# An audit of role changes with two incomplete lists

T-4031 · [Question and findings](../../theories/current/switch-audit.md)
· [PR](https://github.com/DenisSergeevitch/whales2human/pull/4031)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Start with the unit to be studied. The **completed finite sequence**
and a **population of true starts** require different evidence.

| Input | Calculation | What it can establish |
| --- | --- | --- |
| Two partially matched lists and bounds on classification, order and missing starts | Recompute the score below for every admissible completion. | A range for the finite shuffle contrast. This requires a separate limit on starts missed by both. |
| Population moments of ordered marks and linked checks of whether a true start intervened | [Binary identity](model/README.md) | Under the stated Markov and measurement assumptions, the sign relative to independent roles. |
| Full-rank mark pairs, triples and paired adjacency masses | [Operator method](model/operators.md) | Under the same stepwise measurement mechanism, probabilities of any sequence of miss counts and observed marks. |

## Why compare the two signs?

The [edit question](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and the [detection question](https://github.com/DenisSergeevitch/whales2human/pull/4005)
meet at a simple calculation. Take an irreducible stationary binary
Markov chain with true role proportions π₀, π₁. Let a and b be the two
off-diagonal transition probabilities and λ = 1−a−b. For a **true**
block of fixed length n selected independently of its roles, take
the number S of consecutive changes and counts u,v. Put E = S−2uv/n.
For n ≥ 1,

```text
Pr(different at distance j) = 2π₀π₁(1−λʲ)
E[score] = (4π₀π₁/n) Σ_{j=2,…,n−1} (n−j)(λʲ−λ).
```

The first line follows by iterating the two-state transition rule.
The product uv counts all unordered pairs of different roles. There
are n−j pairs at distance j, and the sum of these counts is n(n−1)/2.
Subtracting their weighted expected contribution from the expectation
of S gives the second line. For λ>0 every term is negative. For
λ<0 every term is nonnegative and j=2 is strictly positive. For
n≥3 the expected score therefore has the sign of **−λ**, the sign
of the population excess over independent draws. For n=1,2 it is
zero. Expectations can be added for disjoint fixed blocks without
assuming independence between them.

This is no guarantee for a realized block or selected sample.
Take symmetric transitions. At change chance 1/3 the mean has
negative sign, but selecting strictly alternating four-letter paths
(probability 1/27) gives +1. At 2/3, selecting exactly one change
(probability 2/9) gives mean −2/3. Selecting constant paths gives
zero in either case. Selecting only well-matched gaps may change the answer too.

## Reproduce and challenge

[Initial protocols](https://github.com/weals-theater/whales2human/tree/b8f88fba3f077d2ffa010c3bc9e84051c204247d/experiments/switch-audit)
· [Overview](plan.md) · [Moment test](model/plan.md) · [Paired selection](field/plan.md).

From the repository root use Python 3.12 and the standard library.
The results here use constructed laws only.

```sh
python3 -I experiments/switch-audit/bridge.py
python3 -I experiments/switch-audit/model/check.py
python3 -I experiments/switch-audit/model/operators.py
```

* [Bridge](bridge.py) sums the finite paths in 225 cases and separately
  sums over missed-step paths through 64 misses. The largest absolute
  residual of the division-free identity in 768 comparisons was
  1.03 × 10⁻³². In the two observationally equal examples g = −1/64,
  c = 1/256. The paired moment d is −3/320 or −11/640, giving λ = 1/4
  or −3/8. The [matrix tests](model/README.md#replay) used exact
  waiting series and 253,976 informative contrasts.

* [Observable operators](model/operators.md#checks) test whether
  coverage and the distribution of miss counts can be recovered
  even with dependence across gaps.

## Scope of the public evidence

The [initial plan](plan.md) includes a separate application to paired
annotations. Its protocol and follow-up plans remain in the history.
The applied results are withheld from this PR. No claim about field
performance, source identity or actual switching relies on them.
The [operator plan](model/operator-plan.md) extends the binary proof.
The [dependent gap check](model/unequal-plan.md) followed the geometric
examples. A persistent reporting cue can
[defeat the measurement model](https://github.com/DenisSergeevitch/whales2human/pull/4030).
