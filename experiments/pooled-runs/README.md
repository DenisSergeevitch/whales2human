# Equal true change counts in expectation, opposite shuffle signs

T-4508 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[First plan](plan.md) · [Proof and bounds](proof.md) ·
[How to sample](audit.md) · [Results](results.txt) ·
[Open question](../../theories/current/pooled-runs.md)

**Measure whether the two outside calls separated by one known
source have the same origin.** In a three-source model that
single extra probability settles the expected excess of changes
over within-block shuffling at every fixed length. Even knowing
the true change frequency can leave the sign unresolved.

This distinguishes the frequency sought in
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
from the [#3974 permutation comparison](https://github.com/DenisSergeevitch/whales2human/pull/3974).
[#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
and [#4441](https://github.com/DenisSergeevitch/whales2human/pull/4441)
show how individual assignments affect a fixed roster.
[#4497](https://github.com/DenisSergeevitch/whales2human/pull/4497)
has three distinct labels with assignment errors. Here every
binary role is correct and no start is missed or displaced.
Two sources share one mark.

## Two positive alternatives

One source gives A. Outside sources B₁,B₂ both give B. A
stationary Markov chain on these three sources has the following
two possible transition matrices, ordered A,B₁,B₂.

```text
          First                       Second
[1/6   25/96  55/96]         [1/6   55/96  25/96]
[1/4   21/32   3/32]         [1/4   19/32   5/32]
[1/4   23/32   1/32]         [1/4   17/32   7/32]
```

For both, the true stationary shares are 3/13,15/26,5/26.
Either outside source returns to A with probability p=1/4.
The probability of another source after A is q=5/6.
Consequently every recorded binary word has the same probability
under the two mechanisms. Among outside starts the first source
has known share b=3/4. The chance of a true source change given
an adjacent BB pair is θ=1/3 in both cases.

| Population quantity | First | Second |
|---|---:|---:|
| True change probability per step | 15/26 | 15/26 |
| Expected true changes in eight starts | 105/26 | 105/26 |
| Expected excess over a shuffle of three starts | −5/2496 | +5/2496 |
| Expected excess over a shuffle of eight starts | −0.004004 | +0.004445 |
| Same outside source at the ends of BAB | 13/32 | 19/32 |
| Same outside source at the ends of BBB | 25/36 | 23/36 |

**Why can the sign differ?** In each realization we shuffle
the actual multiset of three source identities. At length n with
counts mᵢ the mean number of changes after permutation is
n−Σ mᵢ²/n. The two chains agree on the expected counts and
on expected true changes. The variability of the source counts
can differ. Those differences alter the expected permutation mean.
No joint record of all adjacent source judgments is provided.
The additional input θ is only their population fraction within BB.

## What survives more generally?

The [proof](proof.md) gives the exact range for any positive
shares, p,q strictly between zero and one, and a compatible θ.
One transition imbalance remains free. The expected excess is
monotone in it at every n≥3, including when both nonconstant
eigenvalues coincide. Hence the same two endpoint chains give
sharp bounds at all lengths.

For the table above the third eigenvalue ranges from −1/12 to
1/6. The two illustrated positive alternatives have interior values
−1/16 and 1/16. They give opposite signs for **every n≥3**.
At eight starts the entire achievable interval is about
[−0.00525,+0.01304] changes. The two effects displayed in the
table are small, and their per-step difference tends to zero.

Disagreement at **all** lengths needs exact centering. Here the
true change probability is 1 minus the sum of squared shares.
At any departure from that value, the two signs must eventually
agree. In a follow-up perturbation of θ by ±1/10000 at the same
two imbalances, the signs remain opposite at lengths 3 through 8.
At 100 starts they agree under the upward perturbation only.
At 200 they agree in both perturbed comparisons.

## What would an audit change?

An [exploratory extension](returns.md) after the initial calculations
removes the common-return assumption. Compare P(A next given AB)
and P(A next given B). At equality, the same conclusions apply
by reversing time if necessary. Otherwise the return probabilities
at lags one to three, true shares and known change rate already
fix the whole comparison. Near equality this recovery can be
extremely sensitive to measurement error.

In the example, the sign follows the same-source probability for
the two B starts of BAB relative to 1/2. It also follows the
opposite direction for the ends of BBB relative to 2/3. With the
other inputs exact, [a fixed sample rule](audit.md) using 400
independent BAB comparisons succeeds with probability 95.775%
in each displayed alternative. It allows abstention and controls
false signs even at equality. An audit using only BBB comparisons
cannot meet the same 95% target and error limits with 2,800 checks.
These are design bounds for this synthetic example, conditional
on independent and accurate source review. They are not estimates
of the number of events available in any recording.

## Replay and limits

Tested from the repository root on Python 3.12.14, standard library.

```sh
python3 -IB experiments/pooled-runs/check.py
python3 -IB experiments/pooled-runs/sample.py
python3 -IB experiments/pooled-runs/returns.py
```

[Direct enumeration](check.py) checks the [formulae](model.py)
on the two alternatives, perturbations and the prespecified grid.
Of 675 grid configurations, 210 give invalid entry probabilities
from A. For the other 465, including 46 repeated-root cases and 300
with zero transitions, the program checks 237,150 binary words
and weighs 4,570,020 true paths at lengths 3 to 8. It compares the
two audit probabilities by direct triples and 2,790 expected
excesses by path counts. [Sampling calculations](sample.py)
compare binomial probabilities with integer arithmetic before
rounding. All examples are artificial.

A third outside source, a missed intermediate start or dependence beyond
the last source can invalidate the reduction. These are stationary
blocks of fixed true length. There is no identification of a
recipient or response. See [the chance guide](../../theories/current/chance-summary.md).
