# What can a recorded switch mean?

Exploratory worked example, 28 December 2026 · T-4474
Performed by: @weals-theater with OpenAI Codex

The [recovered law](../proof.md) gives both an expected excess of
changes in a block and conditional probabilities for the two ends
of a reported switch. This connects the random-order comparison
in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
to the missing-neighbor problem in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and primary marking errors in
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031).

This calculation follows the main results. The local plan specified
a block of 12, two processes, the four cells below, all search
patterns and comparison by enumerating words of lengths 2 through 6.
That plan first appears publicly with this supplement. We already
knew the primary example. The second is a constructed possibility.
There are no new recordings, individual assignments or biological claims.

## Two wrong steps can give the right sign

For each process select a stationary block of 12 events. Subtract
the mean count under uniform permutations of that very block.
The three columns compare blocks of equal event count. The elapsed
times can differ.

| Exact input | True process | Retained true roles | Reported labels |
|---|---:|---:|---:|
| [Primary](primary.txt) | +0.702686 | +0.395116 | +0.091959 |
| [Double reversal](double.txt) | −2.111820 | +2.232177 | −0.182837 |

In the second example the true role persists with probability 0.8.
The primary system retains 8% of continuations and 95% of changes.
It labels a retained continuation correctly 90% of the time and
a retained change at random. The search rates and both input laws
are in [models.py](models.py). Missing events reverse the sign.
Marking errors reverse it again. Agreement between the first and
last signs need not mean that either error is small.

Let Q = (I−F)⁻¹(D₀+D₁) be the transition between retained roles.
Let G be the table of successive observed labels with marginal μ.
Write dⱼ for the chance of different labels j steps apart and
λ = det Q. In the [notation of the proof](../proof.md), F is the
miss operator and Dₐ is the operator for label a.

    dⱼ = 2μ₀μ₁ + λ^(j−1) (d₁ − 2μ₀μ₁)
    d₁ − 2μ₀μ₁ = −2 det G
    Δₙ = (n−1)d₁ − (2/n) Σⱼ₌₁ⁿ⁻¹ (n−j)dⱼ
       = −(4/n) det G Σⱼ₌₂ⁿ⁻¹ (n−j)(1−λ^(j−1)).

For the first equality, the product between two label operators
is Q^(j−1). It is the stationary projector plus λ^(j−1) times
its complement. The second equality uses equal row and column
margins. For the third, each unordered pair of unlike labels
is adjacent with probability 2/n after permutation. This accounts
for the actual role totals in each block.

For n ≥ 3 the last sum is positive. For true or retained roles
the pair table is the stationary diagonal times the corresponding
transition. The three signs are therefore the negatives of the
signs of det P, det Q and det G. In the second example these
determinants are 3/5, −63/137 and 4096/434975.

Two restrictions explain when such a double reversal is impossible.

* If the chance of retention on transition i to j factors as uᵢvⱼ,
  D₀+D₁ = diag(u) P diag(v). The row sums of F are below one,
  so det(I−F) > 0. The first sign cannot reverse.
* If reporting independently uses only the retained destination
  role through a matrix B, G = Bᵀ diag(π_Q) Q B. The multiplier
  includes (det B)². The second sign can vanish but cannot reverse.

## Separate missed events from a mismatch of roles

Condition on two consecutive reports with different marks. Both
directions are pooled in this table for the primary model. The
[complete output](results.txt) also separates them.

| Searches | Adjacent, different roles | Adjacent, same | Missed, different | Missed, same |
|---|---:|---:|---:|---:|
| Any | 49.63% | 23.02% | 16.87% | 10.47% |
| All negative | 65.37% | 30.32% | 2.70% | 1.61% |
| All positive | 3.34% | 1.55% | 58.39% | 36.72% |

If the roles at the ends coincide, exactly one mark is wrong under
either global naming of the roles. If the roles differ, either both
marks are right or both are wrong. Equal roles with a miss can
also conceal a switch followed by a return. These are probabilities
under a model, not determinations of individual events.

For subset S let bₛ be the probability of no false alarm in S.
Form Fₛ by multiplying each entry of F by the probability that
every search in S misses that transition. The left probability
for recorded mark a and role i is ℓₐᵢ = (π_P Dₐ)ᵢ / [π_P(D₀+D₁)1].
For right mark c and role j the two contributions to the joint
event of silence on S are

    adjacent       ℓₐᵢ bₛ (D_c)ᵢⱼ
    intervening    ℓₐᵢ bₛ ([(I−Fₛ)⁻¹−I] D_c)ᵢⱼ.

The second line sums all positive numbers of misses. Partition
each line by whether i = j. For exact positive mask Y sum over
T ⊆ Y with sign (−1)^|T| and S = complement(Y) ∪ T. Only then
divide by the event probability. Never condition on an empty cell.

## Replay

From this directory with assertions enabled, Python 3.11+ and
the parent directory's fit.py and replay.py, standard library only.

```sh
python3 -BI verify.py
python3 -BI bridge.py primary.txt -n 12
python3 -BI bridge.py double.txt -n 12
```

The inputs are JSON text with the explicit caller declaration
`kind = exact_population`. Each of the eight no-find tables is joint,
in row order 00, 01, 10, 11. Masks have weights 1, 2, 4 for A, B, C.
The two triple tables are indexed by the middle mark. Rational strings
give exact probabilities. Output masks are printed as ABC with 1
for a positive. Mass is the unconditional share of all gaps.

The [implementation](bridge.py) checks the fit by regenerating every
input table. It declines on rank other than seven, singular tables,
invalid probabilities, a failed reconstruction or irrational roots
outside this implementation. An arithmetic refusal need not imply
incompatibility. The caller declaration cannot validate the origin
of the numbers. Empirical frequencies require additional statistical
work. This needs all the [main assumptions](../README.md), including
independent searches conditional on the hidden path, independent
per-gap false alarms, and no selective termination.

[Direct checks](verify.py) propagate mass through accumulated positive
bits, enumerate short words and test relabeling. Both models with
and without false alarms across six search orders give 24 exact
comparisons. Five negative controls lead to abstention. An additional
implementation within the team also reproduced 6,144 cell weights
including the hidden label swap. It knew the question and used the
same synthetic mechanisms.
