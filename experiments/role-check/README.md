# T-4051 · Checking the source at just one end of a gap

Performed by: @weals-theater with OpenAI Codex
· [Question and limits](../../theories/current/role-check.md)
· [Derivation](proof.md) · [Replay](#replay)

**With two roles, keep the mark attached to the checked role.**
The fraction of true starts in role 1 can differ from the fraction
among retained starts. In one example the correct weights are 7/3
and −1/3. Allowing one checked role in a hundred to be wrong gives
sharp limits of 32.085% and about 34.418% for the true switch rate.
These are constructed frequencies. No field labels or error rates
were measured.

[Initial plan before scoring](https://github.com/weals-theater/whales2human/blob/3dacedf6b8d9ea57c45b103dd919e101d84e8a56/experiments/role-check/plan.md)
· [Additional plan after the binary intervals and the three-role ambiguity](https://github.com/weals-theater/whales2human/blob/7a2386f17c9d19cac1e28b1ef43f3dd5b1e21ca8/experiments/role-check/error-plan.md)

## Inputs

Use the [planned model](plan.md#input-and-prediction) and a known
number K of hidden roles. With one recorded mark per retained start,
collect the following **probability** tables. The formulas use the
same stationary population throughout.

| Symbol | Measurement |
| --- | --- |
| G | Consecutive marks X and Y in the retained list |
| A | The same two marks **and** no missed start between them |
| H | Marks separated by exactly one retained mark |
| u, v | Original first and second mark probabilities, column and row |
| b | In the binary design, first mark and an extra check saying role 1 |
| T | In the other design, two marks, true adjacency and an extra yes about the earlier role |

Use all eligible gaps in the denominator of A and T. A random sample
of gaps can estimate A. For T one can multiply A cell by cell by the
conditional probability of yes among representative adjacent pairs.
For b sample random retained starts, including those followed by missed
starts. These designs require different sampling rules. One does
not need both b and T. Missing or selectively verified answers need
separate treatment, as described in the [field checklist](../../theories/current/role-check.md#before-a-field-audit).

Require pair rank K. Select the same nonsingular K by K block in
G, A, H and T, retaining the original marginals u and v for those
indices. [recover.py](recover.py) takes rational lists of lists
in `Tables(u, v, G, A, H)` order. `known` uses joint masses of true
roles and first marks. `binary_range` takes the observed role-1
column as a flat list. `flows` instead uses T. The known-label
functions return stationary proportions and transition probabilities.
When using noisy checks, the returned split candidates are not
automatically valid hidden laws. Test witnesses separately.

## Binary example

The main case has retained mark accuracy 5/8. The population tables
below can be entered directly. All marks are binary.

```text
u = vᵀ = (1,1)ᵀ / 2      b = (3,5)ᵀ / 16
G = [[113,111],[111,113]] / 448
A = [[171,173],[173,187]] / 1536
H = [[785,783],[783,785]] / 3136
```

Here f = v A⁻¹ / (v A⁻¹ u) = (7/3,−1/3). The weighted role fraction
is f b = 1/3. The second eigenvalue λ = 1/4 yields
2(1−λ)(1/3)(2/3) = 1/3 changes. Using only the unweighted fraction
1/2 leaves open another model with true role fraction 17/50 and
1,683/5,000 changes. Both have the same probabilities for every
word, including the misses. The two mechanisms differ in their
role checks linked to X.

Allow the reported b to differ from true role masses by errors on
at most ε of retained starts. [First plan](plan.md#what-if-the-checked-role-is-wrong)
uses two allowances for the **additional** check. The ordinary mark
accuracy p belongs to the generator only.

| p | f | ε | True role-1 limits | True change limits |
| --- | --- | ---: | --- | --- |
| 5/8 | 7/3, −1/3 | .010 | 31/100 to 107/300 | 6417/20000 to 20651/60000 |
| 5/8 | 7/3, −1/3 | .005 | 193/600 to 69/200 | 78551/240000 to 27117/80000 |
| 3/4 | 5/3, 1/3 | .010 | 19/60 to 7/20 | 779/2400 to 273/800 |
| 3/4 | 5/3, 1/3 | .005 | 13/40 to 41/120 | 1053/3200 to 3239/9600 |
| 9/16 | 11/3, −5/3 | .010 | 89/300 to 37/100 | 18779/60000 to 6993/20000 |
| 9/16 | 11/3, −5/3 | .005 | 63/200 to 211/600 | 25893/80000 to 82079/240000 |

All twelve extrema have witnesses with valid step probabilities.
They match the unanchored word law and attain the observed answers
by redistributing errors within each mark. The witnesses allow
transition-dependent recording, even though the original examples
use current-role recording. At p = 1/2 the pair table has rank one.
The method abstains.

A separate direct calculation reproduced all twelve endpoint rates.
For these generators the retained roles are balanced. Solving for
the mean weight within each true role gives f₀ = 1 + 1/[3(2p−1)],
f₁ = 2−f₀. Move t = ±ε of role mass within the first mark. In the
[change of basis](proof.md#one-additional-number-for-two-roles)
the second column of S becomes (2pt/(2p−1), 1−2(1−p)t/(2p−1)).
The other column completes the row sums. Direct substitution leaves
every step probability positive and gives π₁ = 1/3 + f₀t.

### More mark categories

In the [follow-up](error-plan.md#more-marks-than-roles), use the three
detector patterns of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
The first two categories give weights (8/3, 0, 0). Accounting for
the third gives (2, −2/3, 2), reducing the largest absolute weight
by 25%. A unit perturbation (3/4, 0, 1/4) in the column space of G
has dot product 2 with either row. This certifies optimality by the
[dual bound](proof.md#sharpness-and-additional-marks). At ε = .01
the extreme role fractions 47/150 and 53/150 and switch rates
4841/15000 and 5141/15000 have valid witnesses.

## Three roles

One binary response about the earlier role on truly adjacent gaps
can suffice **when attached to both marks**. Take c = (1/4,1/2,3/4)
as the probability of yes by role, conditionally constant across mark
pairs. The recovery uses the eigenvalues of T A⁻¹, never the supplied
values of c. All nine true transition flows were recovered exactly.

- With only X and a response sampled across retained starts, the same
  one-sided table allows 2/5 and 148119/370000 changes. The paired
  tables in the adjacency design distinguish those laws.
- If the first two roles have the same probability of yes, even
  the paired response table leaves 2/5 and 2451977/6126275 possible.
  The true and retained role proportions are both (10,14,13)/37 in
  each law. The flow between distinguishable groups sums to 52/185
  in both. Verification of full earlier roles linked to X would
  recover the full dynamics.
- [Context check](error-plan.md#when-the-expert-also-uses-the-neighbouring-marks).
  Restore distinct c but allow the expert to use both nearby marks.
  Even with exact c in each role on average, changing the first
  response probability by at most 53291/8690604 (about .00613)
  across contexts reproduces the earlier paired table exactly.
  The method returns .4 and the true fraction is about .40023946.
  This small difference refutes exact recovery under that weaker
  calibration. The [proof](proof.md#why-exact-marginal-calibration-can-fail)
  explains why no strictly positive tolerance guarantees exact equality.

## What about recording by current role only?

The [#4005 calculation for general K](proof.md#what-changes-under-current-role-recording)
recovers the true transition matrix up to relabeling using ordinary
triples and adjacency attached to just the earlier mark. The check
matched every informative current-role input. In the control without
gap or coverage information, changing retention from 1/2 to 3/4
lets exactly the same retained process, including every retained
role, arise from true switch fractions of 1/6 and 3/14.

## Replay

From the repository root, Python 3.12.14 standard library only.
No downloads or random draws.

```sh
python3 -I experiments/role-check/check.py
python3 -I experiments/role-check/error.py
```

[check.py](check.py) forms observations from forward probabilities.
[recover.py](recover.py) uses the displayed tables. For every change
of basis the forward code checks the full matrices and compares all
true-step words of lengths one through four, including misses. The
all-length claim follows from cancellation in the proof. [error.py](error.py)
checks the three-category optimum and the context counterexample.
[algebra.py](algebra.py) uses rational arithmetic. Its small polynomial
solver assumes rational eigenvalues, sufficient here. The underlying
population identities do not require rational probabilities.
No finite-sample confidence region or estimator accuracy is claimed.
