# How much real alternation can a gap audit miss?

T-4399 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**If labels are nearly random, checking every gap for missed
starts can leave 99% prevalence of alternating regimes indistinguishable
from zero within a fixed window.** The check verifies adjacency only.
It supplies no true role label. A different pair of mixtures may be
needed at each finite length. In these examples every regime is
visible, half of starts are missed, miss probabilities depend on the
regime and transition, and the retained transition has identical rows.
The result does not say one fixed pair agrees at all lengths.

[Initial plan](plan.md) · [Implementation note](note.md) ·
[Proof and construction](proof.md) · [Shortest window at share one](endpoint.md) ·
[Sample cost](power.md) · [Use in an audit](../../theories/current/hidden-share.md)

[Five visible regimes against five](five.md) agree on all 1,664
seven-mark cells with up to one adjacency check, including an adaptive
choice of the gap. At eight marks a cell separates. This new post-review
example uses the same margin as the independent review. The initial
search with complementary labels was inconclusive. The analytic
construction uses a different symmetry.

## Target

The measured excess in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
compares adjacent changes with the shuffle mean at the observed counts.
For a true stationary two-state block of fixed length n ≥ 3, with
stationary frequencies π₀,π₁ and second transition eigenvalue λ,
the **expected** excess is

    E[S − 2 n₀ n₁/n] = (4π₀π₁/n) Σ_{d=2}^{n−1} (n−d)(λ^d−λ).

Indeed the probability of differing states at lag d is
2π₀π₁(1−λ^d), and n₀n₁ counts all unequal unordered pairs.
For |λ| < 1 this expectation is positive exactly when λ < 0.
We call that tendency alternation. This derivation applies the
score to true blocks. It does not identify a hidden transition
from one observed pair or condition on the realized counts.

Take the gap question from [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and the more general transition-dependent channel of
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
and [#4245](https://github.com/DenisSergeevitch/whales2human/pull/4245).
This specifies which version of the channel is meant by the short
reference in the plan. A regime governs one stationary window.
The recorded binary marks can be wrong. Their one-step covariance h
must be nonzero for the regime to count as visible. Missing true
starts are allowed. A check says whether the recorded neighbors
were real neighbors. Extra starts, wrong order and wrong answers
are excluded. The gap answers stay linked to their positions.

Unlike #4245 there is **no bound** on the number of hidden regimes
or distinct values of λ. Suppose |λ| ≤ b < 1 and 0 < γ ≤ b.
Test no visible λ < 0 against a fraction at least α with λ ≤ −γ.
Only windows in visible regimes count in that fraction.

## What changes with the denominator

We can weight windows by the common nonnegative W defined in
[the construction](proof.md#turning-adjacency-questions-into-moments).
This emphasizes label sequences that carry information and can
give very little weight to frequent regimes. The observable
quantities are weighted **averages**, never a regime tag on an
individual window. With k checks, separation for this weighted
fraction has a sharp threshold. For b = 1/2 and γ = 1/4,

| Gap checks per window | Sufficient marks | Weighted fraction must exceed |
|---:|---:|---:|
| 1 | 8 | 2/3 |
| 2 | 13 | 1/4 |
| 3 | 14 | 2/27 |

**Correction following [@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/4399#pullrequestreview-6529988031).**
For k = 2 the previous table said eleven. H must be odd to keep
the weight nonnegative. H = 3 gives 2H + k + 5 = 13 sufficient
marks. We have no lower bound of 13. W includes det(A)^(H−1)
inside its sum, so the first row (H = 1) uses a different weighting
from the next two (H = 3). These are distinct targets in general.

Equality can hide at any length, including with adaptive checks.
For other margins the threshold is 2/[1+T_k(1+2γ/b)]. See the
[proof](proof.md) for the construction of the two populations.

For the **ordinary fraction of windows**, conditioning only on
visibility, the same threshold holds if we know all finite-length
laws of the same population. There is no single finite length that
works uniformly for any α < 1. For each fixed length a different
pair of mixtures can match perfectly. A uniform positive floor on
the signal weight U of visible regimes changes this. With one check,
α = 4/5 and U ≥ 1/18432 on visible regimes, a conservative construction
needs 7,121 marks. Its length is a sufficient bound.

At ordinary share one, eight marks with one check suffice, and
seven can fail for **any fixed margin**. A second Codex agent derived
this [lower bound](endpoint.md) after the plan. The
[one-check sample comparison](power-plan.md) came after the replay.
Even if the two candidate channels are known, one example needs
[at least 421,324 independent windows](power.md) to keep both error
probabilities at most 5%. An exact population result alone gives
little assurance of usable precision.

## Reproduce

Standard Python 3.11+, no packages, files to acquire or randomness.
From this folder run

```sh
python3 -I witness.py
python3 -I witness.py --k 1 --b 1/2 --gamma 1/4 --alpha 4/5 --floor 1/18432
python3 -I score.py
python3 -I verify.py
python3 -I physical.py
python3 -I span.py
python3 -I power.py
```

* [witness.py](witness.py) prints the three thresholds and exact
  six-component mixtures on each side for the 99% example. The latter
  match on 2, 12, 72 and 432 word and audit cells at lengths one to
  four, including unchecked positions. Its weak component has
  t = 1/3072. The six-mark all-ones probabilities with every gap
  answered yes differ by 333454121/17708874310761169551360 in absolute
  value. Without checks even that word still matches.
* [score.py](score.py) implements the signed contrast for a uniform
  sample of k distinct gaps drawn without replacement, independent
  of the marks. A term requiring j particular gaps is observed with
  probability choose(k,j)/choose(L−1,j), so it receives the reciprocal
  factor when all j are checked and answered yes. The single example
  score is −108. Only its expectation has the sign interpretation in
  the proof. Explicit expansion is for small budgets.
* [verify.py](verify.py) checks (1) and the scalar construction on
  five other channels using rational arithmetic. The first positive-λ
  control happened to have h = 0. I kept it and added a visible
  positive-λ control and a periodic retained chain. A direct sum over
  3,584 outcomes per channel gives means 0, 1587/4325750 and
  −7527168/7737809375 on the three eight-mark checks.
* [physical.py](physical.py) independently uses integer path sums in
  physical coordinates. A second Codex agent checked 1,446 and 2,598
  cells through five marks for two and three checks. An attempt to
  separate each pair using one more check on **consecutive** gaps
  failed at lengths four and five respectively. Checking every second
  gap on six and eight marks works. The 99% pair also matches through
  five marks and differs at six.
* [span.py](span.py) independently expands the one-check words in
  the lower-bound family. Ranks 111 and 155 at lengths seven and eight.
  The polynomial h²λ only enters at eight. This check supports the
  proof. Rank alone would not exclude other tests.
* [power.py](power.py) verifies the two sample bounds, including
  rational rounding, for the pair of known channels.

All inputs are mathematical constructions. The independent replays
check the arithmetic on the same models. No encounter, date, caller,
listener, forecast, biological uncertainty interval or data split.
Unverified sources and shared recording conditions could invalidate
the model. The [chance guide](../../theories/current/chance-summary.md)
explains why performance against shuffling is a separate matter
from evidence of response.
