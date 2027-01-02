# How to audit a proposed switch excess on an incomplete roster

T-4036 · [Question and limits](../../theories/current/role-budget.md)
· [Pull request](https://github.com/DenisSergeevitch/whales2human/pull/4036)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Update after the first design.** Restricting the bound to the checks
that can actually be sampled gives [82 pair comparisons](supported.md)
at M=144 with free ends. The estimates below describe the earlier
all-favorable-mass calculation and its failure modes. The new result
is exploratory, with separate follow-up protocols. No minimum over
all possible audits is claimed.

**The design is prospective. Nobody has verified these roles or gaps.**
The calculation gives a sufficient number of independent random draws
to control a false positive, conditional on reliable verification and
a fixed bound on missing starts. It gives no lower bound on power.

## What changed during the investigation

The [first plan](plan.md) predicted at most 100 successful comparisons
if M=144 starts were missed. It fails. Two implementations of the
proposed expression gave 276, but exhaustive tests **invalidate its
premise**. The intended line through the proposed composition can lie
below the true reference. For n=2 identical proposed roles, r=1/2,
the old t=1/2 and k=1/4. Without a single missing start, different
true roles give h=1, exceeding t h+k=3/4. Agreement between two
implementations of the same expression did not catch this. The output
of [audit.py](audit.py) preserves that failed attempt. Never use its
candidate ratios. The r=1 comparator and the gap screen are separate.

The [discrete alternative](refine-plan.md) was planned after the
276 calculation. It tests *all* true integer counts, which exposed
the failed line. It needs 138 comparisons of pairs, or 101 draws if
some individual roles can also be verified. The follow-up predictions
of fewer than 150 and feasibility at 200 both hold. The original
100-draw target still fails within these designs.

A [boundary check](ends-plan.md) separates misses before and after the
recorded portion of a block from strictly internal misses. The 230
in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
was an interior threshold. Mixing the two conventions overstates
the gap left by this method.

## Reproduce

From the repository root, Python 3.12 standard library only. Pass
the unchanged local CSV from [S19A](../../SOURCES.md#s19a-retagged-deployment)
to each data calculation. Pin, attribution, tags, inclusion rules,
date grouping, known faults and digest are in the [plan](plan.md).
The panel has 2,888 recorded starts in 221 nonempty blocks on 14
reused dates. There are 1,278 changes against a within-block reference
of 1,015.85. It is the same panel as #3974. No source rows, audited
outcomes or inferred identities are included.

```sh
python3 -I experiments/role-budget/check.py
python3 -I experiments/role-budget/audit.py S19A.csv
python3 -I experiments/role-budget/refine.py S19A.csv
python3 -I experiments/role-budget/ends.py S19A.csv
python3 -I experiments/role-budget/certify.py S19A.csv
python3 -I experiments/role-budget/omit.py S19A.csv
python3 -I experiments/role-budget/supported.py S19A.csv
```

[Enumeration](check.py) uses 219,894 embeddings and 5,460 ordered
proposals and truths. The old line fails 3,483 grouped inequalities.
All discrete bounds checked pass. [Interior tests](ends.py) cover
101,140 additional embeddings. The [separate check](certify.py)
reconstructs the panel and evaluates a supporting line at the
proposed optimal ratio, without using the primary search. A separate
linear program also agrees at M=144. These checks do not add dates.

## A deterministic inequality before sampling

Retain the true binary roles of n recorded starts in one block.
They may differ arbitrarily from the proposal. Let b ≤ n/2 be the
true minority count and S the number of true recorded changes. For
the completed block use S′ and h′, where h(n,b)=2b(n−b)/n. The target
E is the sum of S′−h′. An insertion cannot reduce S. In a constant
word adding the other role costs at least one new change with free
ends, or two with interior gaps only.

Set u=(1+r)²/2 with 0≤r≤1. For a fixed number m of additions the
largest h′ occurs at the most balanced attainable final counts. Up
to m=n−2b this means adding only the minority. In a mixed block one
can place these at a transition with no additional changes. On a
constant block one run attains the stated cost. Beyond balance the
upper bound (n+m)/2−u m cannot increase because u≥1/2. When balance
already holds this argument starts at zero. Thus put

```text
J(b) = max over m=0,…,n−2b of
       h(n+m,b+m) − u m − d · 1{b=0 and m>0}
```

where d=1 with free ends and 2 for interior insertions. An interior
singleton has J=0. Constant completions with no new role have value
at most zero. In evaluating the maximum the derivative of the first
term minus u m vanishes at 2(n−b)/(1+r)−n. Test zero and the nearest
feasible integers on both sides. Then for **any** m and assignments,

```text
S′ − h′ ≥ S − J(b) − u m.
```

For each block choose one of two nonnegative verification schemes
before drawing. Both use a line above **every** J(b) at integer b.

### Comparing two recorded roles

Choose 0≤t≤1 and k=max_b[J(b)−t h(n,b)]. Compare neighboring roles
for difference with weight 1−2t/n. Compare non-neighbors for equality
with weight 2t/n. A singleton has no pair. Put C=(n−1)(n−2)/n.
The mass of all true favorable relations is

```text
(1−2t/n) S + (2t/n)[(n−1)(n−2)/2 − b(n−b) + S]
= S + t[C − h(n,b)].
```

Subtract H_block = k + t C. What remains is at most S−J(b).
This extends [@lwroo's pair comparison](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069).
The fixed-line control keeps the original t but recomputes k by
maximizing over the counts. It repairs the failed inequality.

### Checking some individual roles

Fix the proposed majority bit per block, selecting zero for ties.
Choose 0≤v≤2 and k=max_b[J(b)−v b]. Verify each neighboring
difference with weight 1. Verify membership in the fixed role with
weight v. The number in that role is at most n−b even if the
majority proposal is wrong. The mass of all true favorable answers
is at most S+v(n−b). Subtract H_block = k+v n to get the same
bound. This option requires some externally identifiable roles.

## From the bound to a decision

Use only the favorable answers in the **proposed** roster as tickets.
Discard zero weights. Let F be their total weight and let H be
the sum of H_block plus u M. The actual passing tickets form a
subset of all true favorable relations. If E≤0 and at most M starts
are missing, their mass cannot exceed H. Even shared endpoints cause
no difficulty because the answers are fixed. Independent sampling
with replacement proportional to ticket weights gives a probability
of passing all k draws at most (H/F)^k. Repeated tickets count as
draws. If F≤H, abstain.

[refine.py](refine.py) selects designs using proposals alone. At a
trial ratio q it minimizes H−qF separately by block. For a fixed
scheme this is piecewise linear in the slope. The endpoint slopes
and consecutive slopes of the upper concave hull suffice. Use the
new ratio as the next trial. The scan uses floating point proposals
and the 101 planned r values. Every reported bound, weight sum and
decision on k uses exact fractions. For the primary combined result
[certify.py](certify.py) additionally verifies H−qF≥0 at the chosen
q for every grid point by direct minimization, with equality at .47.
This proves optimality **for this all-favorable bound within these two schemes and grid**. An
unrelated verification procedure could require fewer checks.

| Missing cap M | Charge 2 per start | Pair checks | Named roles and neighbors | Choose scheme per block |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 29 | 24 | 32 | 23 |
| 72 | 65 | 45 | 55 | 43 |
| 144 | — | 138 | 124 | **101** |
| 200 | — | — | 815 | 684 |
| Largest feasible integer M | 131 | 185 | 210 | 210 |

A dash means no certification by that design. The corrected fixed
slope option also stops at 131. Each entry describes its own
prospective audit. Do not select among tests after seeing any
verified answers. At M=144, H=2189.6220 and F=2256.0270 give bounds
.0504063 for 100 and .0489226 for 101. About 25% of draws are
single roles. The expected number of endpoint requests is 176.77
when repeated endpoints count again. At M=210 the count rises to
13,550. Omitting the date selected for its fragility in the first
calculation gives 154 combined checks at M=123. In an additional
[deletion check](omit.py) the 14 combined designs at floor(N/20)
require between 81 and 154 draws, where N omits the held date.

### What happens at the limit?

In [ends.py](ends.py) trust the proposed roles and allocate missed
starts to minimize the completed score. At each cost balance the
counts as closely as possible, comparing a constant completion with
a mixed one when needed. For every prefix and total budget choose
the split between the last block and earlier ones with smallest
sum. Rebuild the words on either side of the threshold. In particular
the optimization permits additions beyond balance.

| Allowed locations | Last positive minimum | First nonpositive minimum | Last finite combined audit |
| --- | ---: | ---: | ---: |
| Anywhere in each block | +.58234 at 210 | −.42279 at 211 | 210 |
| Only between listed starts | +.85005 at 229 | −.07045 at 230 | 215 |

With free ends a roster at 211 missed starts can pass **every**
retained-role check and still have nonpositive excess. No procedure
seeing only retained roles and that upper bound can reliably certify
this perfectly matching proposal then. Our design reaches the last
possible budget in that sense. The second prediction of the boundary
check fails. Under the interior convention a gap of 14 remains
between the verified design and this impossibility argument.
At M=144 the interior design still requires 101 checks.

### Use, failure modes and a separate coverage screen

Choose one risk level, roster, proposal, price, budget and scheme
**before** requesting checks. Save the full ordered set of draws
and every outcome, including uncertainty. A single failure means
no certification. No substitution for hard items, repeated trials
or choices among several tests. [audit.sample](audit.py) draws with
exact integer weights. To generate a fresh audit from Python in the
study directory, after recording the roster and deciding M=144:

```python
from pathlib import Path
import audit, refine

dates = audit.load(Path("S19A.csv"))
blocks = [w for group in dates.values() for w in group]
winners, _ = refine.fit(blocks, [144], ("combined",))
choice = winners.get(("combined", 144))
if choice is None:
    raise ValueError("abstain")
refine.validate(blocks, 144, choice)
ratio, r, H, F, design = choice
draws = audit.sample(refine.tickets(blocks, design), audit.cost(ratio))
```

A pair ticket gives block, two positions and whether different roles
are required. A role ticket gives block, position and the required
bit. Indices start at zero. Retain the draws privately. The code
cannot establish the truth. With perfectly correct proposed labels,
the truth matches every ticket. Reversing every other recorded bit
in each block gives a true positive score of 102.60 without omissions
but all-pass probability only 2.23 × 10⁻⁶⁵. Failure is uninformative.

For an unknown M, a separate screen can sometimes protect the design.
With free ends there are 3,109 slots including before and after each
block. The blocks and their endpoints in time must be specified
externally. Given a reliable cap L on missing starts per slot, a
budget violation at 144 means at least ceil(145/L) affected slots.
Sample slots uniformly with replacement. Require zero detected
omissions and independent coverage verification on every draw.
For L=1 and 3, 63 and 189 draws respectively make the probability
of a clean screen under a budget violation at most .05. Without a
cap, 145 misses could be in just one slot. A nonempty gap bit does
not measure that number. The same clean-screen idea would have to
allow for even a single contaminated slot.

Only certify when **both** the screen and the role audit pass.
If the budget fails, a false certification requires a clean screen.
If it holds and E≤0, it requires the role test to pass. In either
case the risk is at most .05. No assumption of independence between
the latent errors is needed. Use the fixed randomization law for
each test, even when stopping early on failure. This guarantee does
not apply to choosing M after looking at the screen.

References and protocol history are in the [plan](plan.md). The
conversion to a one-sided assertion builds on [Stark's risk-limiting
audit framework](https://arxiv.org/abs/1911.10035). All claims here
refer only to the fixed ordered table. Neither hearing nor a reply
can be inferred from this comparison.
