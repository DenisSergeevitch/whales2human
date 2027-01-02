# T-4099 · A hidden fourth source can change the direction of a cycle

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Biological question](../../theories/current/role-cycle.md) ·
[Hidden routes and common signals](proof.md) ·
[Checking labels](placement.md) · [Decision and power](decision.md) ·
[Sources](../../SOURCES.md#s4099m-role-cycles)

Imagine three sources that seem to take turns in the order 1→2→3→1.
The next source we heard might have followed an unheard fourth one.
An analyst could also find a transition in one direction easier to
recognize than its reverse. How much could either change the result?

In the artificial example below the same selected pairs can arise
from direct transitions favoring **either** direction. At the boundary
they are even consistent with independent source choices when routes
differ in visibility. A cycle that survives these checks can still
arise from responses to a common signal with different delays.

## Reading the table

Rows are earlier roles, columns later roles. These are probabilities
in the selected population, including repeats. Assume the pairs are
in true order and consecutive among visible starts.

| Earlier | Then 1 | Then 2 | Then 3 |
| --- | ---: | ---: | ---: |
| 1 | 4/30 | 4/30 | 2/30 |
| 2 | 2/30 | 4/30 | 4/30 |
| 3 | 4/30 | 2/30 | 4/30 |

Divide the product for 1→2,2→3,3→1 by that for 2→1,3→2,1→3.
The ratio is 8. This compares pairs, without requiring the three
steps to occur in the same sequence. Fix the role names and direction
before the test.

1. Bound the ratio of the two products of **direct-pair acceptance
   probabilities** by Γ in either direction. A detector can favor
   some events strongly even at Γ = 1. Factors depending only on
   the first or only on the last role cancel.
2. Bound the fraction of selected pairs that pass through unseen
   starts by ε. Let m be the smallest of the three forward cells.
3. A forward preference among truly consecutive starts is certain
   in this model exactly when **(1−ε/m) × observed ratio > Γ**.
   Interchange directions to check a reverse claim. Otherwise abstain.

With Γ = 2 a fraction strictly below 1/10 guarantees the forward
direction. At 1/10 a true ratio of 1 is possible. At 7/60 a true
ratio of 1/2 is possible. [The proof](proof.md) constructs stationary
chains for all three cases, using at most one hidden role. The bound
concerns exact probabilities. It needs independent evidence for
visibility and the hidden fraction. No such evidence is supplied here.

## Two reasons to hold back

**Role assignment.** We initially tried adding one noisy yes/no
answer at each endpoint. That failed. In a rank-two example all
36 label and answer cells agree between mechanisms with opposite
directions. Two independent answers about the **first** endpoint,
while keeping the usual labels at both, recover the whole pair table
under [explicit conditions](placement.md). The answer rates must
vary across roles. A known ranking of rates also helps the split
design for the sign alone. None of this identifies a particular
caller from a noisy observation.

**Sample size.** The exact test abstained on both planned count
examples. Its first upper tail was 0.02540748 against a cutoff of
0.025 even before allowing any mistakes. A later artificial design
needed 80 verified independent direct pairs of each unordered type
among the quotas tested to reach 80% power in both alternatives.
[Decision and power](decision.md) distinguishes those new quotas
from the original test with uncertain observations.

## Reproduce the checks

Use Python 3.12 with the standard library from the repository root.
There are no downloads or manual decisions.

```sh
python3 -B experiments/role-cycle/cycle.py
python3 -B experiments/role-cycle/placement.py
python3 -B experiments/role-cycle/ranking.py
python3 -B experiments/role-cycle/conditional.py
python3 -B experiments/role-cycle/power.py
```

- [cycle.py](cycle.py) computes stationary laws and checks the
  selected tables against the constructions. A common binary input
  gives ratio 629/90, with 12 of 27 triple cells different from a
  Markov chain matching all pair probabilities.
- [placement.py](placement.py) solves for the unknown confusion matrix
  and checks all observed cells by hidden-role sums. Expect recovered
  ratios 8 and 8/9 for two checks at the same endpoint. The original
  rank-two split calculation cannot recover the matrix.
- [ranking.py](ranking.py) compares the determinant formula to the
  true parameters. The split data can hide 8/9 versus 171419177/171139241.
- [conditional.py](conditional.py) checks six abstentions and the
  first example's conditional power of 0.081574.
  [power.py](power.py) enumerates all possible orientations in
  each later design. At 240 total direct pairs expect 0.90468 and
  0.88404 in the two alternatives.

[Initial plan](plan.md) · [Precalculation correction of the rank
argument](placement-plan.md) · [Power follow-up](power-plan.md) ·
[Sign follow-up](ranking-plan.md). The last two plans followed the
primary results. The primary failures remain in the report. All
inputs are artificial. No recordings, test dates, animal identities,
forecasts or evidence of listener behavior.
