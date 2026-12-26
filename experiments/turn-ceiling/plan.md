# How much can any two-candidate forecast guarantee on disputed histories?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## A limit even with arbitrary information

[#3445](https://github.com/DenisSergeevitch/whales2human/pull/3445)
asks about a **fixed opening rule**, then lets label repairs help it.
Here replace the rule with an oracle. Give it both recordings, the
future and a free choice at each position. But require **one vector
of predictions before deciding which repaired answer key to trust**.
Even an acoustic feature we have never measured cannot beat the
resulting ceiling on these binary decisions if required to pass
for every allowed repair.

This query reverses two quantifiers. An oracle that first chooses
a convenient answer key or sees it before forecasting has a different
advantage. A pair of simple policies can have uncertain absolute
accuracy while bounding the advantage of every other policy sharply.

We know the five-date window inventory (116 decisions), 63 minimum
edits, the fixed rule's signs and its best and worst scores. We have
seen that two extra changes can rescue its best equal-date score,
driven by a date with a single decision. We have not optimized this
oracle or evaluated this adversarial game. Earlier
[#3212](https://github.com/DenisSergeevitch/whales2human/pull/3212)
bounded opportunities remaining at cue time. [#2102](https://github.com/DenisSergeevitch/whales2human/pull/2102)
audited conditional selection. [#3012](https://github.com/DenisSergeevitch/whales2human/pull/3012)
allowed hidden handoffs. [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342)
studied ambiguity under physical path assignments. No path,
listener, identity, hearing or behavioral assumption enters this game.

**Prediction.** Four extra edits suffice to put the equal-date
guarantee strictly below .05, and at zero extras it can reach .05.
Both are required. The budget asks what four additional disagreements
with one tag view in the whole sample could do. It is not a field
error estimate. The .05 scale comes from #3445.

## Fixed questions, uncertain answers

Use the full primary [selection and sources of #3445](https://github.com/weals-theater/whales2human/blob/95d3020c1ac2f8ed1512c2e8c2daf6918700178a/experiments/turn-consensus/plan.md).
DSWP recordings, Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2, and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
cross-tag matches at 986269c. Both pinned digests required.
One tag pair per date. All five dates were already analyzed,
including overlapping S01 views. No data split. The rule is scoped
to these retrospective inputs. The next start may be unmarked.
A linked series could be an echo or wrongly matched.

* Use all S19A links unique at both ends within each tag pair,
  header line one. Keep the pair with most surviving links per date,
  ties by ascending tag names. Per intersection of (Tag,REC,Bout)
  on the two sides use one free partial pairing of their Whale labels,
  including zero-count matches. Require the [full cost model](https://github.com/weals-theater/whales2human/blob/22accbcc4eda8fa87e1bbd5ae7c8452db3fb2ec1/experiments/turn-consensus/extra.md).
  Per linked position pay one for each renamed view that disagrees
  with the chosen label. Any number of additional labels, including
  ones from neither view. Every position counts toward the price.
  No cross-block name constraint. Require all 447 linked positions,
  43 blocks and total minimum 63. On deletions recompute minima.
* Take each sliding triple U,V,W after sorting links by left TsTo
  then line within the intersection. On both tags require consecutive
  rows among all starts in the respective local block, the same order
  with no time ties to other rows, V−U at most 7 s and W−V at most
  4 s. Require U and V with nClicks ≥ 2 and positive finite ICI1,
  each reaching click two strictly before the next start on that
  recorder. Keep ICI1(V)−ICI1(U) with the same nonzero sign on both.
  Use exact printed decimals. Keep 29,1,55,30,1 windows on 29 April
  2014, 19 and 31 March 2015, 1 April 2015 and 12 May 2016 respectively.
  Stop on disagreement. The signs determine eligibility only.
* At V click two choose the **position** U with probability p_i,
  otherwise choose V. Credit the prediction if that position has
  the same repaired label as W. Keep U=V and third-label W windows,
  on which both choices tie. Do not abstain or choose other symbols.
  Scope excludes a rule that adapts its prediction to the repair.
  Give every window its own free probability. This includes hindsight
  choices. No score here estimates real forecast accuracy.

## A game with two simple rivals

Let d_i = 1[U=W] − 1[V=W] in a coherent repaired history.
Weight each supported date equally, then each window in its date
equally. Define the guaranteed gain in expected hits over the stronger
of always V and always U by

    max over p in [0,1]^N
      min over histories costing at most minimum + E and c in {0,1}
        sum_i w_i (p_i − c) d_i .

The same competitor c applies to every position. The adversary sees
the probabilities, never a sampled choice. This payoff includes the
case of deterministic forecasts. A positive ceiling only permits a
gain. It does not exhibit any usable signal.

* Primary equal dates, E=0 and 4. Also compute E=1,2,3,6,8,12,16.
  Repeat pooled over windows and with equal weighting after removing
  both one-window dates. Measure the loss of guarantee as E increases.
  A negative value means no fixed policy ties the better rival on
  every permitted answer key.
* At E=0 and 4 on all dates give the equal-weight range after each
  single date deletion. Separately allow the oracle to see the
  answer key first. Its optimal gain on that key is the smaller
  total weight with d=+1 or d=−1. Take the worst case over allowed
  keys for each main budget. Check that the fixed forecast bound
  never exceeds this informed value.
* As a conservative deterministic lower bound round each p at 1/2,
  ties toward U. Also report the best of always U, always V, and
  the two directions of the opening rule from #3445, each against
  the same adversary. No threshold pass inferred from rounding alone.

## Certification

Use floating-point proposals only. For a lower bound specify a
vector of rational probabilities and compute its exact worst-case
score. Enumerate partial label pairings, merging equivalent problems
only when local costs and attainable equality patterns agree.
In a run joined by overlapping windows use the observed renamed
labels plus three external symbols as in the cost proof of #3445.
Track the last two symbols and price, retaining the lowest weighted
sum at each state. Combine minimum costs across runs at one label
map, then allow different maps by block, distributing the shared
budget by all integer splits. Alternatively enumerate the same
attainable d-vectors and minimum costs. A position outside every
window can always be assigned at minimum cost. For the informed
oracle minimize each of the two possible counts separately.

For an upper bound provide a mixture of feasible (history,c)
constraints with nonnegative rational weights summing to one.
The value is at most the maximum average payoff against this
mixture. Add its constant and the positive parts of the mean
coefficients of p. Verify feasibility of every constraint by
reconstructing a history or proving the minimum price for the
claimed d-vector. Do not publish the original label sequences.
Use a linear program to propose the mixture and add violated
constraints as needed. A restricted optimum by itself cannot
certify passage. Report exact endpoints or brackets narrower
than 10⁻⁶. If the gap is larger record both bounds and label the
case unresolved. Use unrounded endpoints for threshold decisions.

Check monotonicity of both games with budget, invariance to label
renaming and exchanging views at fixed windows, and recovery at
zero budget of the pre-existing fixed-rule ranges. Independently
test ≥100 tiny problems, seed 34453, by enumerating anonymous
partitions and the binary rival. Include tied mappings, zero
information, reversed always winners and at least one example in
which seeing the answer key helps. Verify the rational certificates
without calling the optimization software. Report failures.

The guarantee concerns the specified correction cost only. Missing
observations, selection by correspondence, split rows and correlated
mislabeling can invalidate a key. No discovery or progress change.
