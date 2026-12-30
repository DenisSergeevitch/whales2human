# How many same-source lags settle the shuffle comparison?

T-4549 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

An audit may establish the true probability of a change between
neighbors. For four roles, even knowing every role's prevalence
and marking accuracy need not then tell us whether changes exceed
a shuffle. Another pair comparison can settle the question under
the model.

[First plan](plan.md) · [Proof](proof.md) · [Examples](check.txt) ·
[One mixed comparison](mixture.md)

## What to count

At distance j in **true events**, obtain the exact probability qⱼ
that the two endpoints came from the same source. For example,
j=2 skips one true start. An unrecorded start counts toward this
distance. Suppose the chain has k≥3 roles, k possibly wrong
reported labels, and transition-dependent misses. We have the
reported pair and three-mark summaries and true adjacency checks
of [#4497](https://github.com/DenisSergeevitch/whales2human/pull/4497)
with invertible reported pair kernel. Use its recovered matrix
W, similar to the true transition matrix P. Assume the latter is
strictly positive and the process is stationary. See the
[full assumptions](proof.md).

For a true block of length n≥3, compare its number of changes to
the expectation from uniformly permuting the same roles. Let Hₙ
be this difference averaged over blocks. The minimum worst-case
numbers of **individual lag probabilities** are

| Target | True role shares known | Unknown |
|---|---:|---:|
| Sign or exact value at length n | min(n−1,k−2) | min(n−1,k−1) |
| All lengths and adjacent change rate | k−2 | k−1 |

Measure **consecutive distances starting at one** up to the count
shown. Thus for four roles with known shares, if the change rate
of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
has already given q₁, measuring q₂ suffices for the whole curve.
With three known shares q₁ already suffices. When known shares
are equal, a trace gives every qⱼ at no additional cost.
These are worst-case results over unequal as well as equal shares.
For the adjacent change rate alone, one exact q₁ suffices and can
be necessary. The larger counts concern the shuffle comparison.

The difference [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks about compares **all** distances within a block to distance
one. Matrix powers satisfy a recurrence. Known true shares give
its constant contribution and reduce the number of needed lags
by one when n is large enough. For the lower bound, small changes
of the hidden labeling mechanism keep the entire reported law
unchanged. They can still move the weights in this recurrence
in every remaining direction. This defeats even an adaptive
selection of fewer lags.

The unit of cost matters. A [post hoc comparison](mixture.md)
using [@lwroo's observation about pairs](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069)
distinguishes selecting individual lags at random from obtaining
one pooled probability across many lags. Pooling with suitable
weights **can** target a single length directly. Blind selection
of a single lag at a time cannot promise to do so below the count
above. This is no lower bound on the number of field checks.

## Two exact examples

The following pairs give the same probability for every primary
word even with the positions of misses exposed. The overall miss
probability is 1/4 on every true transition. Both mechanisms in
each pair have identical true adjacent change rate and identical
classification accuracies for every retained true role.

| Roles | True shares | Minimum accuracy | True change probability | Expected H₃ |
|---|---|---:|---:|---:|
| 4 | 1/2, 1/6, 1/6, 1/6 in both | 119/120 | 0.631578987059 | ±0.000004145272 |
| 3 | Differ slightly | 397/400 | 0.624776876408 | ±0.000002318178 |

In the second row the first share is 71999/144000 or 72001/144000,
the third is 1/4. The small changes in labeling are enough to
reverse a **tiny** effect. These are mathematical examples of exact
ambiguity. They do not establish a practical problem for a large
effect. In [#4508](https://github.com/DenisSergeevitch/whales2human/pull/4508)
outside sources were pooled. Here there is one label per role
and the overwhelming majority of marks are correct in each class.

## Independent triple check

Following the [review](https://github.com/DenisSergeevitch/whales2human/pull/4549),
we took the same input matrices and rebuilt the probabilities using
Cramer's rule. We averaged all six permutations of every triple,
including repeated roles. If sⱼ is the switch probability at lag j,
the unshuffled mean is 2s₁ and the shuffled mean is (4s₁+2s₂)/3.
Their difference is **2(s₁−s₂)/3**.

| Roles | s₁, both mechanisms | s₂, negative excess | s₂, positive excess |
|---|---:|---:|---:|
| 3 | 0.624776876408 | 0.624780353674 | 0.624773399141 |
| 4 | 0.631578987059 | 0.631585204967 | 0.631572769151 |

The examples refute sufficiency of the **fixed** choice q₁.
The [general proof](proof.md) goes further. It fixes one spectrum
that works for every sufficiently short list of integer lags.
Following a deterministic adaptive procedure on a zero-excess
model selects such a list. Two admissible perturbations keep
all its answers, hence every choice made by the procedure, yet
give opposite signs. The [randomized extension](mixture.md)
assumes a hard query budget and no minimum separation from zero.

## How the examples were chosen

These are constructed, with no test sample. See [chain.py](chain.py).
Use α and R₀ of the [proof](proof.md), with s=99/100. Obtain a
rational set of spectral projectors by weighted Gram–Schmidt on
the constant column followed by the coordinate vectors for all
roles except the heavy one. Number roles from zero. Perturb
diag(α)R₀ by ±1/7200 times a unit circulation along 0→1→k−1→0,
with the reverse edges negative. For k=3 add 1/20 of the signed
flow in step two of the proof to that circulation before scaling.
This ensures that only the three-role example changes shares.

Let d,e be the resulting spectral weights, v=d−e. To keep q₁
equal, choose a vector t perpendicular to v. The choices for
k=3 and k=4 are respectively

~~~text
(1, −v₀/v₁),        (11/10, 1−v₀/(10v₁), 1).
~~~

Choose c=(d+e)·t / [(d+e)·(t²)] with the square taken entrywise.
The nonconstant roots λₗ=1−ctₗ then give equal q₁ and opposite H₃,
since (d+e)·(λ²−λ)=0. Verify nonzero effects, full rank, positivity
and every claimed equality using fractions. This bypasses a search
over near ties in floating point. No relaxation of the accuracy or
miss probability target was needed.

## Replay

From this directory use Python 3.12 with assertions and the standard
library.

~~~text
python3 -IB check.py
python3 -IB triples.py
python3 -IB mixture.py
~~~

[check.py](check.py) reconstructs W from the observed kernels,
verifies the operator identities and directly computes the
probabilities of all 340 and 780 marked words through length four,
including misses. Direct enumeration of 50,182 true sequences
in the two pairs checks changes against the permutation mean
through length seven. Matrix powers check both recurrences through
length 30. Separate controls include unequal shares with a
nontrivial Jordan block, uniform shares, and derivative ranks
at k=3 through 8. [Expected output](check.txt).

For the singular-spectrum check added at review, the true
transition P has rank two with two zero roots. The miss matrix is
0.24P + 0.01I. The retained transition matrix 0.76P − 0.01I has
full rank and the reported pair kernel remains invertible. The
direct and reconstructed same-source sequences both start at 1,
then 19/50, then 3/8 at every checked lag through 29. This extra
control is separate from the two sign examples.

[triples.py](triples.py) checks both signs and the table above
using rational arithmetic. The input construction is shared.

[mixture.py](mixture.py) independently checks the favorable-pair
identity on all short words without probabilities on the words.
[Additional plan](mixture-plan.md) · [Output](mixture.txt).

These calculations do not identify a source from a waveform.
Actual construction of true-lag pairs requires independent evidence
for source equality, order and completeness. If those cannot be
checked, an estimated lag curve could be a property of the
recording process. No listener or behavioral interpretation follows.
