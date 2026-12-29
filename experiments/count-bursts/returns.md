# T-4274 · A test of immediate returns can miss arbitrarily long memory

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[Main comparison](README.md) · [Further checks planned](followup-plan.md)

**A process with no finite memory length can have exactly the same
return statistic as a first-order chain, even at every window length
and conditional on all directed step counts.** The example below
is artificial. It clarifies what a result on real sequences can tell us.

## A different comparison on the same table

After the first scores, @sergey-nechaev proposed the
[return test and simulations](https://github.com/DenisSergeevitch/whales2human/pull/4274#issuecomment-8137536999).
See also the earlier
[calculation](https://github.com/DenisSergeevitch/whales2human/pull/4168#issuecomment-8135693873)
and [discussion](https://github.com/DenisSergeevitch/whales2human/pull/4233#issuecomment-8135756176).
The return test follows one role past calls of other roles.
This differs from scoring neighbors with eligible pauses.

Use the [same input and versions](README.md#run) and
[selection](followup-plan.md) on reused
[S19A](../../SOURCES.md#s19a-retagged-deployment) from the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant.
Separate data terms unclear. Link only.

```sh
python -I experiments/count-bursts/returns.py S19A.csv
python -I experiments/count-bursts/memory.py
```

Among 3,933 entries we omit 748 on secondary tags and 102 in
sequences shorter than three. The 3,083 remaining entries give
316 sequences on 14 dates. There are 2,173 repeats among 2,767
steps. Shuffling within each sequence gives 1,979.960 expected,
summing c(c−1)/m over counts occurring c times in a sequence of
length m.

A **return** is an equal count two steps apart with a different
count in between. Keep the first count and every directed step
with its multiplicity. Give all distinct allowed sequences equal
weight, independently between sequences. A homogeneous first-order
chain has this conditional law since all products of transition
probabilities agree.

| Test | Returns | Exact mean | SD | Inclusive upper tail |
| --- | ---: | ---: | ---: | ---: |
| All dates | 142 | 141.042 | 3.417 | .4417 |
| Without the date giving 297 of 594 changes | 66 | 64.696 | 2.396 | .3634 |

The tail over all single-date omissions ranges from .363 to .579.
Only **37 of 316** sequences can vary their return count. The exact
answer agrees with the comment's simulation, which also showed
sensitivity to some specific models with temporary favorites and
exceptions. A redraw in such a model can select the same value again.
The lack of extra returns does not bound the full predictive history.

## Two ways to count

[returns.py](returns.py) first sets self-loops aside. Starting at
the fixed first count, enumerate distinct walks using every remaining
transition once, branching once per available destination. At one
vertex let v be its visits in a walk, r the visits at return centers
and l the loops to put back. A return survives if its center gets
zero loops. The number of allocations preserving exactly k returns is

```text
choose(r,k) × choose(l + v − r − 1, v − k − 1).
```

Choose the k empty centers. Put one loop in each other center.
Distribute the l−r+k remaining loops among the v−k available slots.
Negative remainder gives zero. With zero slots count just the
zero-remainder case. Multiply the count polynomials in the number
of surviving returns over vertices and sum over walks. This counts
each allowed word once. Multiply again across groups and divide by
the total count.

These results were known before the [supplement](followup-plan.md)
committed locally at 03:36:31 UTC. In checks beginning at 03:38:10 UTC
a second search kept all steps and counted possible suffixes given
the last two symbols and unused steps. Both full distributions agree
in every group, at most 6,166 prefix states. Both also agree with
all words of lengths 2 through 8 over three symbols, grouped into
3,129 distinct problems. The checks use exact integer counts.

## Same return test at every length

Start with independent, uniform letters A, B and C on the integer
line. Between successive C's mark any interior equal to AABA or
ABAA. Erase only the choice between these two. Conditional on what
remains, the choices are independent fair bits. This still holds
for a stationary first-order chain with positive transitions, since
both fillings have the same endpoints and directed steps AA, AB, BA.

Take any stationary, pairwise independent field of fair signs Z
independent of the original letters. At a marked site with left C
at position i choose AABA for Zᵢ = +1 and ABAA for Zᵢ = −1.

Consider **one fixed contiguous window**. A fully included interior
has the same edges, ends and one return under either filling. Any
triple crossing the boundary either has C opposite A or B, or C
in the middle with unchanged neighbors. At most two interiors can
be cut by the window ends. Their signs have exactly the original
independent law. Hence the joint distribution of the first and last
letters, directed counts and number of returns is unchanged for
every window length. Conditioning on the first letter and directed
counts preserves equality. Several windows scored jointly on one
record can behave differently.

## Make the past matter

Divide the line into successive blocks of length 3L. Use independent
ordinary lengths with probability p(l) = 2^(5−l) for l ≥ 6, mean
L = 7. Make the partition stationary by drawing the block containing
position zero with probability l p(l)/7 and choosing the offset
uniformly among its 3l sites. Use the ordinary block law to either
side independently. Each offset then has probability p(l)/21.
A shift preserves these probabilities, with mass p(l)/21 at a new
left boundary supplied by the preceding block's right edge.

For each j from 0 to L−1 choose two fresh independent fair signs
X and Y. Assign X, Y, XY to positions j, j+L, j+2L in that block.
Each pair remains independent even given the partition. Yet

```text
E[Z₀ Z_l Z_(2l)] = l p(l)/21 = q_l > 0.
```

Only an assigned triple contributes. This requires L=l and position
zero in the first third of its block. Conditional on Z₀=x and Z_l=y,
the mean of Z_(2l) is therefore q_l xy.

In the uniform-letter example condition on a history through position
2l with marked sites at 0 and l having choices x,y, and C everywhere
else outside their interiors. No other choice is revealed. The
current letter is C. The probability of AABAC next is

```text
(1 + q_l xy)/243.
```

Indeed the chance of a marked interior is 2/243, followed by the
conditional choice just computed. Holding y fixed and changing x
changes this forecast. Both histories have positive probability and
can have an arbitrarily long common suffix. Thus no finite Markov
order suffices. For a positive first-order source replace 1/243 by
the corresponding probability of AABAC given C.

[memory.py](memory.py) checks all eight fillings of three marked
sites against the four with positive sign product. Single-window
summary laws agree for all 136, 171 and 300 windows at spacings 5,
6 and 9 respectively, including shared delimiters. The 171-window
case was known before the supplement. An asymmetric first-order
example also gives equal weights. **Three** four-letter windows
starting at the marked delimiters expose the difference. One minus
twice the return count in each of these windows is its sign. The
product averages 0 on all eight fillings and 1 on the restricted four.

The construction shows a limit of the score. It supplies no evidence
of such memory in animals. A next test could score several separated
return positions jointly, with histories fixed before predicting on
new encounters and independent checks of caller assignment.
