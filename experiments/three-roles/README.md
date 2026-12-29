# Three roles can disagree about excess changes at over 99% label accuracy

T-4497 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Plan](plan.md) · [Proof](proof.md) · [One extra audit](cell.md) ·
[Outputs](results.txt) · [Open test](../../theories/current/three-roles.md)

**Even seeing every missed start and knowing the exact labeling
accuracy for each retained class can leave the sign unresolved.**
Two positive, time-reversible chains on three roles give the same
law for every recorded word, including all misses. Their stationary
true shares and all three retained-class accuracies also agree.
Yet one has more true changes than a permutation on average, the
other fewer, at **every fixed length of at least three true starts**.

The effect in this example is small and tends to zero as labeling
approaches perfection. This is a limit on identifying a sign. It
does not establish a large hidden effect in any recording.

## Model and comparison

Each true start has one of three roles. A transition can be missed
or receive exactly one mark, with probabilities depending on the
true pair. These outcomes are independent across steps given the
stationary Markov path. Require eventual reporting, no false starts
and no reordering. Each true role has its own corresponding mark.
Accuracy for role j is the probability of reporting j among
retained true destinations j, averaged over origins.

For each fixed n, count true changes and subtract the average
number after permuting that block's true roles at their actual
counts. Hₙ is the population expectation of that difference.
The probability of a change per true transition is a separate
quantity. The [binary result #4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
can identify the sign under full-rank Markov reporting, while
[#4495](https://github.com/DenisSergeevitch/whales2human/pull/4495)
addresses its possible switching rates. Here we change the number
of roles. [#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
and [#4441](https://github.com/DenisSergeevitch/whales2human/pull/4441)
instead consider several sources sharing one correct label.

## Two pairs

The [construction](construct.py) uses opposite rotations preserving
the stationary row (1/2,1/4,1/4). We replaced the rank-one candidate
in the plan with two reversible matrices whose squares are scalar on the centered
plane. The proof verifies positivity, rank, accuracy and equality
of every observed law. All entries of every mark matrix are
positive. Misses are either absent, independent with probability
1/4 per step, or, for A only, depend on the true pair.

At the planned error limit of 1% the worst actual retained-class
accuracy is 99.25696% in each row below. The hidden transition
determines the change rates and Hₙ, so these results apply with
any of the listed miss mechanisms for that pair.

| Family and rotation | Change probability per true step | H₃ | H₈ |
|---|---:|---:|---:|
| A, + | 0.624999219 | −0.0000001953 | −0.0000033691 |
| A, − | 0.625000781 | +0.0000008463 | +0.0000048339 |
| B, + | 0.608250417 | −0.0000552773 | −0.0619176061 |
| B, − | 0.608417083 | +0.0000558328 | −0.0610482595 |

* A disagrees for every n≥3. With transition-dependent misses,
  the condition number of the reported kernel Q stays below 20
  in maximum absolute row sum norm. The true kernels approach
  singularity, with determinant −ε²/128 at error limit ε.
* B disagrees only at n=3. Both give negative Hₙ for all n≥4.
  Without misses the reported kernel is fixed at condition number
  10, and both true determinants equal −2/75 for every ε.
  Even a well-conditioned full-rank example can have a vulnerable
  sign at a specific block length.

Both families work at any 0<ε≤10%. Accuracy by class is weaker
than accuracy at each particular true transition. The output
reports both. For instance in A with transition-dependent misses
at ε=1%, the latter minimum is about 98.71%.

## When is the sign protected?

* For any number of roles with one label per role and full-rank
  reported pairs, **equal true shares** protect the sign. With
  direct-adjacency probabilities by pair and the reported lag-two
  table one can recover all traces of powers of the true transition.
  This works even for reports that are not Markov.
* Knowing the complete single-report confusion table among retained
  destinations resolves the true transition under the same rank
  condition. With three roles, known true shares and exact class
  accuracies summing to a value other than one, [one chosen
  off-diagonal probability](cell.md) suffices. This last question
  followed the main results and has a [separate local plan](cell-plan.md).
* A [uniform margin](proof.md#a-uniform-margin-and-a-necessary-cost-for-all-lengths)
  gives a sufficient sign check from known true shares and
  accuracy floors. For positive three-role chains at fixed true
  shares and reported frequencies bounded below, disagreement at
  every length as accuracy tends to one requires the **true**
  determinant to tend to zero.

## Replay and limits

From the repository root with Python 3.12.14, standard library only.

```sh
python3 -IB experiments/three-roles/check.py
python3 -IB experiments/three-roles/recover.py
python3 -IB experiments/three-roles/cell.py
```

[Direct checks](check.py) cover 20 pairs at error limits of 10%,
1%, 0.1% and 0.01%. The program starts from the constructed
matrices, multiplies forward through every reported string of one
to four labels and zero, one or two misses per internal gap, and
checks 98,400 probabilities against a common representation. The
same 16 distinct true kernels are used across the miss mechanisms.
Enumerating all 157,248 weighted true paths at lengths 3 through 8
gives exact agreement with the lag formula before decimal display.
These are arithmetic cross-checks within one synthetic study.

[Recovery](recover.py) adds nine equal-share controls with
non-Markov reports and 320 margin comparisons. [Direct linear
elimination](cell.py) reproduces all 49 hidden chains from one
additional audited probability under the stated exact calibration.

This work connects the [shuffle comparison #3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
to [true switching #4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
It makes no estimate from field data. Errors dependent only on
the destination would narrow the model. Unknown shares, additional
callers, uncertain adjudication or a stopping rule would require
new analysis. The constructions identify neither a listener nor
a behavioral response. See [the chance guide](../../theories/current/chance-summary.md).
