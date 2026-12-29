# Why fewer questions cannot give the same assurance

[T-4097](../../theories/current/role-audit.md) · [Executable proof](check.py) ·
[Incidence data](graph.json) · [Witnesses](proof.json)

## From a changed score to a set of questions

Fix the complete truth table of the [planned test](plan.md). A failure
is a set of up to two original roles whose reversal makes the score fall
short or empties a day under either coverage rule. A role can affect several forecasts. A pair can
introduce a failure or repair one. No monotonicity of the score is needed.

For any realized random choices let P be the distinct questions asked
if every answer agrees. If P misses a fixed failing set E, exactly the
same answers occur under E. The procedure must then falsely certify.
Conversely, draw P in advance and withhold certification at the first
discrepancy. This achieves exactly the miss probability. Thus the optimal
risk under a cap k is

$$
r_k = \min_{\mathcal D:\ |P|\le k}\ \max_{E \text{ failing}}
       \Pr_{P\sim\mathcal D}(P \cap E = \varnothing).
$$

The assignment precedes the draw. Neither a prior over errors nor
independence between calls is involved. We count the cap on the agreement
path, with no retries or abstention on full exact agreement. This
reduction would fail if a design could always refuse to certify, if the
adversary saw the draw before assigning roles, or if one had to resolve
a discrepancy.

It suffices to keep inclusion-minimal failures, because missing a superset
implies missing its subset. In particular, a pair containing a harmful
singleton can be dropped from the *list of failures to hit* even when
other pairs repair that singleton. The raw replay tests all assignments.

For both end rules together this leaves 11 singles and 1,096 pairs.
The [small graph](graph.json) has one vertex per relevant role, numbered
only for this calculation. The first ten are targets from the last-mark
test and the eleventh is also a required single. Each remaining row
`[i, neighbors]` stores the edges from i to larger indices. The 249
irrelevant vertices are counted in `sizes`. Group codes 0–3 are W and
C on 20 May, then W and C on 23 May. [The encoder](graph.py) releases
no clock, file, mapping to worksheet rows or audio. The lower bounds
apply even if a panel spends questions on the other 249 vertices.

## Lower bounds for all lists

Use disjoint blocks. A singleton represents a failing single and a
clique of two, three or four vertices represents *every* pair within
it. If t vertices of an m-clique are queried, there are exactly
`choose(m−t,2)` unhit pairs in that block. Minimize the number queried
plus a penalty per unhit failure. [The checker](check.py) also enumerates
all subsets of each block.

| Block | Penalty per miss | Minimum charge | Lower bound on expected questions at risk r |
|---|---:|---:|---:|
| Single | 1 | 1 | 1 − r |
| Pair | 1 | 1 | 1 − r |
| Triangle | 1 | 2 | 2 − 3r |
| Four-clique | 1/2 | 5/2 | 5/2 − 3r |

Sum the charges, take expectations, and use the risk constraint on
each failure. The hard cap bounds the expected number of questions.
The 45 common blocks in `proof.json` consist of 11 singles and 34
pairs. Ten **other** vertices, listed under `ten`, support three
alternative extensions in `EXTRA` of [check.py](check.py).

| Extension | Necessary inequality |
|---|---|
| Two triangles and two pairs | k ≥ 51 − 53r |
| A four-clique and three pairs | k ≥ 50.5 − 51r |
| Five pairs | k ≥ 50 − 50r |

For example, if k = 48, the first inequality requires risk at least
3/53, above 5%. A deterministic cover of size 51 must spend every
question in the first packing. A new failing triple disjoint from its
vertices needs one more question, or 1−r in expectation. [The stress
test](stress.py) finds three mutually disjoint triples outside it.
Three errors **in total** let an adversary choose any one of them.
Thus k ≥ 54 − 56r. This needs at least 52 questions at 5% because
54 − 56/20 = 51.2. We do not claim tightness for three errors.

[RoleAudit.budget](RoleAudit.lean) is an averaging lemma for finite
lists with rational weights. In this application `miss p e` is the
unweighted zero-or-one indicator that panel p misses failure e. The
penalty `v e` enters separately through `v e * miss p e`. Nonnegative
weights and penalties, normalization of the panel weights, pointwise
charges and per-failure risk bounds are hypotheses. The expectation
argument above works for arbitrary real probabilities.

`RoleAudit.fivePercent` assumes 20r ≤ 1. It proves two arithmetic
implications. From 51 ≤ k + 53r we get 48 < k. From 54 ≤ k + 56r we
get 51 < k. [Python](check.py) checks the actual graph witnesses and
attainable two-error designs. The [source replay](replay.py) builds
the graph. Lean checks neither the empirical inputs nor the optimality
of a design.

## Matching upper bounds

For every integer k from 0 to 51 the optimum is

$$
r_k=\max\left\{ \frac{51-k}{53},\ \frac{101-2k}{102},\
                    \frac{50-k}{50}\right\}.
$$

The third term is sufficient through 25, the middle from 26 to 37,
and the first from 38 onward. At 51 and above, use the checked
51-cover. The [distribution table](check.py) gives explicit lists on
the ten extra vertices at risks 0, 1/8, 1/4, 1/2 and 1. Each string
selects indices in `ten` and strings at a knot are equiprobable. At
the required risk mix the two adjacent knots linearly. Fill the remaining
slots by a uniformly rotated consecutive subset of the 45 exterior
cover vertices in increasing order. For k ≤ 2, touch one of the ten
uniformly with probability k/10 and otherwise only use exterior slots.

The checker constructs every list and verifies its size. Bit j marks
inspection on rotation j. The union of those bits for a failure set
counts exactly how many rotations catch it. Weight the misses by the
rational mixing proportions and maximize over all minimal failures.
All 52 maxima attain the lower bounds. At 49 this gives 2/53.
Simply drawing 49 of a certified 51 uniformly also meets 5%, at
worst 2/51. It does not attain the optimum.

Forcing all ten original targets removes ten guaranteed single
inspections and the failures already covered. Subtract ten from both
the intercept and slope of each bound on the remaining budget k−10.
Keep the extra vertices and reduce the rotating pool to 35. We check
attainment at 32 and 48 through 51 only. The results at 32 are 37/102
without and 37/82 with those requirements.

## Why the balanced cost jumps

The quotas are equal on **each drawn list**, using the original roles.
The 20 May C group contains two mandatory singles and 18 independent
pair requirements on disjoint vertices (`disjoint`). With q places in
each group at least one of these 20 requirements is missed with
probability at least 1−q/20. The second cover (`balanced`) uses 9,
20, 15 and 7 roles. Pad it to 20 in each group, then sample q of each
20 uniformly. Every failure touches a cover member with retention
probability q/20. This proves equality. For q = 8 the optimum is 60%.
At 5% and zero risk the totals are 4 × 19 and 4 × 20.

Now require the ten priority roles too. The two singles in 20 May C
are always checked. At q = 19 at least one of the 18 remaining pairs
has miss probability ≥ 1/18. This exceeds 5%, so both criteria need 80.

At q = 8 only two additional checks remain in 23 May W. The `weighted`
list consists of 15 failures with repetitions in this group, disjoint
from the ten targets. A vertex touches at most two entries. Two queries
can hit at most four of 15, so worst risk is at least 11/15. To attain
it, choose one of the 15 pairs in `design` uniformly. In the 20 May
groups rotate the available slots through the other roles of `cover`.
In 23 May C rotate through all relevant roles. Use independent rotations.
The program checks the exact product of miss fractions for every
minimal failure. This constrained optimum still improves on using the
original random controls as a certificate.

## What if the reviewer can miss a discrepancy?

This sensitivity was [added after the exact-answer analysis](https://github.com/astandrik/whales2human/commit/c7112d7eacd6697979b34c0bac96fb935088d1d7).
For each fixed failure and each draw intersecting it, assume that the
probability of *no detected discrepancy anywhere on that list* is at
most ε. In this separate model a reviewer can miss all discrepancies
at once. For a draw missing the entire failure, allow certain agreement.
Then worst risk is bounded by r + (1−r)ε. This is sharp because with
probability ε a reviewer can always agree and otherwise answer exactly.
For the optimal list distribution the largest admissible ε at 5% is
(1/20−r)/(1−r).

| Required roles | 49 questions | 50 | 51 |
|---|---:|---:|---:|
| None | 13/1020 | 33/1040 | 1/20 |
| Original ten | 3/820 | 23/840 | 1/20 |

This is an allowance for each affected list, not an estimate per
recording. It does not establish independence or a real error rate.

## Other end rules and possible missing starts

For a covered window, write p and q for Self and Activity probabilities
scaled to integers by B = 10⁸. The signed margin in integer units is

`(p−q)(p+q−2By) − B²/200`.

Sum before comparing to zero. This handles changes in denominators
without assuming independent windows. For each file, end rule and subset
of original edits, [enumerate](insertions.cpp) all admissible candidate
configurations. Minimize the file sum separately. These minima add
across files because roles have already been fixed and insertion choices
factor by file. The conjunction fails if **any** day and end rule has
a negative minimum. Different rules need not share their worst witness.
At least three files per day keep a covered window at both ends under
every permitted insertion when no original row is flipped. At most two
files can lose that property. The [empty-day guard](stream.py) checks it.

For each scenario, [brackets.json](brackets.json) gives a partition of
some vertices into disjoint pairs and triangles after removing forced
singles. The first vertex of each block is outside the proposed cover.
Cover the rest and all singles. Check every edge. The corresponding
lower line is k ≥ K − Ar, with K the cover size and A the number of
block failures including singles. Hence k ≥ K−floor(A/20) at 5%.

[brackets.py](brackets.py) checks a matching construction at that cap
and one less. For a saving s from K, take A equally likely lists. In
s of them replace the specified cover subset by all its outside
neighbors. In the other lists omit each member of that subset s times,
at most one per list. Rotate omissions among the other cover members
to reach size K−s. Directly count misses on *all* failing assignments,
including supersets. The worst risk is s/A for each checked budget.
This is a certificate for these graphs, without a claim about general
graphs. The first trial using uniform subsets of one cover left a
130–131 gap for file end with all shifted candidates. The exchange
construction attains 130 at risk 7/142.

## Precedents

- [Aaronson, Definition 3](https://arxiv.org/abs/quant-ph/0210020v1)
  gives a randomized verifier at a fixed input. We impose a hard cap,
  vary the error level and give exact finite witnesses.
- [Dahan, Sela and Amin](https://arxiv.org/abs/1705.00349v4)
  use covering and packing in randomized inspection. Here failures are
  the targets and questions are roles. The mixed block penalties and
  explicit lists close the gaps for the May graph.
- [Ottoboni et al.](https://arxiv.org/abs/1809.04235v1) consider
  stratified risk-limiting audits. This experiment uses a fixed
  all-agreement rule and takes a maximum over score-reversing edits.
- [The two-shift inspection preprint](https://www.alphaxiv.org/abs/2612.two-shift-robot-audit-sampling)
  is an AI-generated example with a lower bound on hidden exceptions
  and randomized quotas. It motivated the separate recognition check.
  No estimate or proof here relies on that preprint.

See the [methods ledger](../../SOURCES.md#s4097m-audit-methods).
