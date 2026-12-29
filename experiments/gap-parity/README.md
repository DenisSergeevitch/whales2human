# A parity counter can recover the sign of hidden switching

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

[Interpretation](../../theories/current/gap-parity.md) · [First plan](plan.md) ·
[Two-copy score](compact.md) · [Hard pair](example.md) · [Window length](length.md) ·
[Combining checks](mixed.md) · [False starts](noise.md) ·
[Shortest windows](free.md) · [Seven schedules](schedules.md)

**One bit saying that an even number of starts was missed can
help even though zero looks exactly like two.** For at most two
visible switching levels, six such checks on windows of fourteen
retained marks suffice in the population. Five can fail even on
infinite streams. At six checks, thirteen marks can fail. Three
exact adjacency checks suffice if that different information is
available. The gap meanings cannot be interchanged.

**Even checking every gap still requires fourteen marks** in the
worst case at two levels if each window uses only one of those
question types. Allow both kinds at distinct gaps of the same
window and ten marks suffice. Nine can fail. The [exact bound](free.md)
allows arbitrary finite variation within levels and additional
invisible regimes.

This is a mathematical experiment. We have no such auxiliary
recording, no estimate of the number of hidden levels and no claim
of recovered turn-taking in whales. In particular, even seeing the
entire retained state path can give almost no statistical power
at the exact information threshold.

## The question from the count comparison

[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
compares the observed number of changes with permuting a fixed
pair of counts. [T-4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
asks how registration can change the interpretation.
[T-4245](https://github.com/DenisSergeevitch/whales2human/pull/4245)
gives an exact-adjacency result for a mixture. Here the available
information can be only parity. Later sections consider a choice
of checks and false records.

For a stationary irreducible binary chain with transition P,
second eigenvalue λ and stationary probabilities π₀,π₁, let
v=2π₀π₁. Two states separated by h steps differ with probability
v(1−λ^h), by the two-state recursion. On a fixed, unselected
true block of length L≥3 the permutation mean given counts a,b
is 2ab/L. The product ab counts unequal unordered pairs. Taking
expectations, the mean excess of changes over that benchmark is

    (2v/L) Σ_{h=2}^{L−1} (L−h) (λ^h−λ).

Its sign is opposite to λ, including strict positivity at λ=−1
by the h=2 term. At zero the expectation vanishes. This statement
concerns expected excess in a genuine block from a single regime.
It does not condition on the realized counts or on selection by
successful detection. We want to know whether **any visible
regime** has negative λ and whether any has positive λ.

## What must be observed

* One independent regime draw per window, held fixed inside it.
  The population questions use exact laws, starting in stationary
  retained time. Mixture weights and parameters are unknown. Use
  the same mixture for all designs. Many regimes may have the same
  λ. At most r≥2 distinct λ values have visible mass.
* In the primary model every genuine step either goes unrecorded
  or yields one ordered binary label. Write P=F+D₀+D₁ for the
  joint transition kernels of those outcomes, nonnegative matrices
  whose sum is stochastic. Thus misses and wrong labels may depend
  on **both** states. Assume eventual retention, and a unique
  stationary retained law. No additional dependence on earlier
  events after conditioning on the transition. No timestamps,
  fabricated events or disorder in this primary model.
* A visible regime has nonzero lag-one covariance between retained
  labels. Zero-covariance regimes do not enter the target. A
  neutral λ counts toward r if visible. A regime with zero
  prevalence does not count. Visibility is a condition on an
  individual regime, not the covariance after pooling.
* Interior gaps only. At a selected gap an independent record
  supplies the true parity of missed starts, **including zero as
  even**. The answers must be about the same underlying events.
  Alternating observed labels cannot generate the answers by
  assumption. A design may inspect the retained word first and
  ask questions adaptively. A budget limits the questions per
  window. Population recovery uses the laws of many different
  designs, without asking all their questions in a single window.

## Results and route to verification

Write n=2r−1. For example n=3 at r=2 or n=5 at r=3.

| Observation rule | Checks per window | Retained marks sufficient | r=2 |
| --- | --- | --- | --- |
| [True adjacency, earlier result](https://github.com/weals-theater/whales2human/blob/994e9e647f1cae613c6b1eaf9c7b3f31e1d76966/experiments/regime-audits/sharp.md) | n | 3n+5 | 3 checks, 14 marks |
| [Parity alone](compact.md) | 2n | 3n+5 | 6 checks, 14 marks |
| [Fixed maxima a adjacency and p parity](mixed.md) | 2a+p≥2n | 3n+5 | e.g. 2 and 2 |
| [Exchangeable budget](mixed.md) at prices 2 and 1 | ceil(4n/3) cost units | [Exact length at this budget](mixed-length.md) | 4 units, 11 marks |
| [Both question types, no price limit](free.md) | n suffice, one per gap | 4r+2 for even r, 4r+4 for odd r | 3 checks, 10 marks |
| [Insertions, joint parity and authenticity](noise.md) | 2n joint checks | 4n+5 | 6 checks, 17 marks |
| [Insertions, different gaps](separate.md) | 4n single checks | 8n+5 | 12 checks, 29 marks |

1. [The score](compact.md) evaluates each of n+1 positively
   reweighted moments of λ by signed sums of observable word
   probabilities. The same hidden regime must govern both pieces
   of a word. The weights can vary across regimes and are the
   same for all orders j. Summing three choices of mark function
   avoids a singular determinant. The length was improved after
   the plan.
2. Recover the support from moments m₀,…,mₙ. If m₀=0 the visible
   support is empty. Otherwise the r by r matrix (mᵢ₊ⱼ), indexed
   from zero, has rank d equal to the number of visible levels.
   It factors into a Vandermonde matrix, positive diagonal masses
   and the transpose. Its first d rows and columns form a positive
   definite block. Solve Σ_{l=0}^{d−1} c_l m_{i+l}=−m_{i+d} for
   i=0,…,d−1. The roots of x^d+Σ c_l x^l are exactly the levels,
   again by Vandermonde independence. This explains the need for
   moments through 2r−1. The score does not identify original
   prevalence, a mean excess, a speaker or a change point.
3. [An explicit pair](example.md) improves on the planned
   existence argument. Below 2n questions, at most two regimes per
   level suffice for indistinguishability. It also shows how an
   analysis mistaking even for adjacent can reverse the conclusion.
   The [separate length obstruction](length.md) uses arbitrary
   variation within levels. The length 3n+5 is sharp **at the
   minimum parity budget**. The [new argument](free.md) also
   addresses larger budgets when invisible regimes are allowed.
4. [Mixed plan](mixed-plan.md) after the pure derivation.
   The [menu theorem](mixed.md) gives a necessary and sufficient
   rule for arbitrary permitted combinations. Four units at r=2
   work only because we can ask four parities on one design and
   one adjacency plus two parities on another. No fixed pair of
   maxima costing four works. A [post hoc length proof](mixed-length.md)
   and [planned check](short-plan.md) sharpen the earlier
   [construction](mixed-check.md). At these minimum prices,
   eleven marks are necessary and sufficient for r=2. At r=3
   the corresponding figures are seven units and sixteen marks.
5. [Insertion plan](noise-plan.md) after the compact construction.
   A false record here does not advance the true state. The same
   effective kernels can give λ=1/10, 0 or −1/8. Even complete
   parity alone fails. Joint checks of parity and whether the
   right endpoint is genuine suffice under this model.
   [Splitting the two questions across different windows](separate.md)
   can fail for a mixture even when each type is fully covered.
   Only upper bounds are claimed for the two insertion designs.
6. [Power plan](power-plan.md) after seeing a single rare
   separating event. At r=2 in the fixed pair even an adaptive
   tester seeing the whole retained state path has total variation
   only 1/4147200000 with six checks. Both testing errors ≤5%
   require [more than 10¹⁷ independent windows](example.md).
   This is a stress case near neutrality. No field-scale power
   claim follows.
7. [Length follow-up](free-plan.md) and [same-window addendum](quota-plan.md).
   Allow up to J questions of the less frequent type in each
   window. Either type may dominate. With g=max(r,n−J) the
   [exact length](free.md) is n+2g+3 plus two marks when g is odd.
   At r=2 one [explicit ten-mark expression](schedules.md) needs
   seven fully checked schedules to cover its terms, or 69 under
   the two short offers used to construct it. The sample bound
   there is sufficient on a different synthetic example. These
   calculations give no guarantee of field-scale precision.

## Replay

From this directory with Python 3.12.14 and assertions enabled.
No library installs, network access, input records or random seeds
are needed. The last four programs import neighboring modules.

```sh
python -I -B independent.py
python -I -B compact.py
python -I -B power.py
python -I -B noise.py
python -I -B mixed-length.py
python -I -B free.py
python -B mixed-check.py
python -B fixed.py
python -B short.py
python -B schedules.py
```

Compare stdout with the corresponding files
[all lengths](independent.txt), [word identities](compact.txt),
[power](power.txt), [insertions](noise.txt), [short identities](mixed-length.txt),
[all-gap bound](free.txt), [mixed](mixed-check.txt),
[fixed quotas](fixed.txt), [interpolation](short.txt) and
[schedules](schedules.txt). Methods and checks are described in
the linked notes. Codex derived the identities and wrote the proof
and tests. Separate Codex agents implemented first returns with an
augmented parity state, exact word contractions, additional
counterexamples and independent checks of the bounds. All laws are
synthetic. The signs in the score and the large possible weights
make a plug-in finite-sample rank decision unsafe.

For related questions see [Barsotti et al. on randomly timed observations](https://arxiv.org/abs/1405.0384),
[Perets et al. on missing locations](https://proceedings.mlr.press/v202/perets23a.html)
and [Speekenbrink and Visser on state-dependent missingness](https://arxiv.org/abs/2109.02770).
The auxiliary counters and design comparison here are separate
mathematical assumptions. In particular no counter is inferred
from a detector's silence.
