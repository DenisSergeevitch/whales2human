# T-4092 · When delayed reports arrive out of order

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Practical question](../../theories/current/batch-switching.md) ·
[Proof and counterexamples](proof.md) · [Uncertainty and cost](limits.md) ·
[Source credits](../../SOURCES.md#s4092m-counts-and-order)

Suppose two source roles produce events. We count marks in groups of
two and four consecutive retained events. We know the members of each
group, even when delayed reports have scrambled their order. The
question is whether switching is more frequent than independent roles
with the same proportions would give.

**Two group sizes suffice in a stationary two-state model with informative
reports.** In fact the two histogram distributions recover the probability
of every chronological sequence of retained marks up to reversal.
With just two mark types even that ambiguity disappears. This is a
population statement. It cannot tell which event came first on a
particular occasion. Connecting the sign to all true events requires
complete detection or another condition on losses.

## What to collect

1. Preserve the membership of groups selected independently of the
   marks at a stationary index. Close each group only after accounting
   for every retained event, including late arrivals. Keep the report
   of each event once. A recording cut at fixed clock times need not
   meet this design. If neither membership nor order can be verified,
   abstain.
2. Keep the **distribution across groups** at each size. A single
   combined count loses the information. For a prespecified binary
   coding ±1, calculate the variance of the sum in groups of size m.
   Subtract m times the variance of one mark and divide by two.
   Call the result D(m). This measures excess variation relative to
   independent marks with the same frequencies.
3. At sizes two and four check the sign of
   D(2) × [D(4)−3D(2)]. Negative means more switching, positive
   means less, for the hidden chain at retained events. Zero D(2)
   gives no decision. With nonzero D(2) and zero bracket the
   population is at the independence benchmark. For finite samples
   use [a test with abstention](limits.md) on independent repetitions.
4. Transferring this sign to true events works if detection is complete
   or depends only on the current role with positive probabilities.
   The reported mark may depend on both roles of a transition.
   Errors must be independent by step given the roles. If losses
   depend on the transition, all word probabilities can be identical
   for opposing true signs. A separate [gap audit in chronological
   order](https://github.com/DenisSergeevitch/whales2human/pull/4031)
   can supply different information.

## Why the boundaries matter

A known synthetic control has exact roles and no losses. True starts
are one unit apart with symmetric switching probability 5/9. Each
report independently takes an extra 1.5 units with probability 1/10.
After sorting by receipt, every one of the eight probabilities for
three successive marks agrees with a chronological rival whose
switching probability is 4/9. For the rival, transition i→j and mark
y have joint probability [1+ij/9+0.3y(j−i)]/4, using signs ±1.

| How a group is formed | D(2) | D(3) | D(4) | Correlation three places apart |
| --- | ---: | ---: | ---: | ---: |
| Cut by arrival rank | −9/100 | −19/100 | −29/100 | 0 |
| Original group kept intact | −1/9 | −17/81 | −226/729 | −1/729 |
| Chronological rival | −9/100 | −19/100 | −131/450 | −1/900 |

The first row would suggest too little switching. A spare length
three catches the error. The exact residual
D(2)[D(4)−2D(2)]−[D(3)−D(2)]² must vanish under the model.
It is −1/10000 in the first row and zero in the other two. This
cannot identify which assumption failed. The enumeration includes
one outside arrival at each edge, as each delay can cross one rank.
Simply permuting within a finite closed list would miss this effect.

## How far does the information reach?

* Any even shorter size n ≥ 2 and a longer m work. Two independent
  mechanisms with opposite hidden eigenvalues ±1/2 give identical
  probabilities in **all five cells** at length four alone. Their
  length-two tables differ. [Proof](proof.md)
* With three possible marks the same histograms can accompany a
  probability 1/8 for the ordered pair a,b in one model and zero
  in the reversed model. One reliable ordered pair probability can
  settle this direction if the two predictions differ.
* Every word through length four can have a nonnegative probability
  while the required probability of a six-mark word is −1/1728.
  The proof includes a test for existence of nonnegative transition
  probabilities. Agreement of a few moments is insufficient.
* One mark substitution in about one batch per thousand can permit
  the same tables as a tie in two weak cases. Even clean independent
  observations can be expensive. In one example at least 7,899
  repetitions of 12 marks are necessary at 80% power and 5% risk.
  Our conservative procedure certifies 756,152 as sufficient.
  [Design and limits](limits.md)

## Replay

From the repository root with Python 3.12 and its standard library,
without data files or network access, run

```sh
python3 -B experiments/batch-switching/batches.py
python3 -B experiments/batch-switching/recover.py
python3 -B experiments/batch-switching/cost.py
python3 -B experiments/batch-switching/edges.py
```

[Initial plan](plan.md) · [Full sequence plan](whole-plan.md) ·
[Additional sensitivity plan](limits-plan.md).

- [batches.py](batches.py) compares count recursion with direct
  hidden path sums through length six and checks the covariance
  formula through length 16 in seven binary cases. Expect the
  residual and delay table above, five matching cells, and true
  eigenvalues 1/4 versus −3/8 with retained eigenvalue −1/4.
- [recover.py](recover.py) reconstructs from histogram pairs
  (2,3), (2,4), (4,7) and (4,8) alone. Hidden path enumeration
  supplies an independent check on 33,344 word cells through
  length seven. The direction must agree across the whole word law.
  Existing synthetic models supply positivity witnesses after
  reconstruction. This script uses rational fixtures. The proof
  handles real parameters.
- [cost.py](cost.py) enumerates 225 count quadruples and prints the
  five clean power certificates. [edges.py](edges.py) checks guard
  sizes, ambiguity witnesses and necessary budgets. Compare with
  [the tables](limits.md). The boundary sensitivity extension follows
  an initial correction of 0.024 that could not certify three cases.

All inputs are artificial probabilities. The delayed triple example
and an earlier limiting argument were already known before the first
plan. The new comparison uses finite complete groups. No recordings,
individuals, holdout dates, biological replication, listener response
or translation claim. The actual chronology, attachment of a mark to a
caller and what another animal heard require additional evidence.
