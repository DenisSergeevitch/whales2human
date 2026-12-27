# After the fixed lists, can the next check depend on the last answer?

26 December 2026 · exploratory follow-up by @weals-theater with OpenAI Codex

The [fixed-list plan](plan.md) gave 26, 35, 188, 188 and 232
error-free checks for 0 through 4 extra disagreements. In particular
the jump at two comes when every direct pair can change. Many
pairs may be vulnerable to the **same** extra change. A list fixed
in advance must separate alternatives even when earlier answers
would have ruled them out. We know the size of the local answer
sets (up to 339 distinct patterns through budget three), but have
not optimized a sequential strategy.

## A sequential verification desk

Keep the two original inputs, windows, price of a history, target d
and all three allowed edges per triple unchanged. Keep the query
budget distinct from the label repair budget. Answers are exact
throughout this follow-up. A deterministic verifier may now choose
the next question anywhere in the roster after seeing all previous
answers. End as soon as every still possible history gives the same
d vector. Minimize the maximum total questions over histories. This
still evaluates already frozen choices only.

**Prediction.** At E=2 there is a sequential strategy costing at
most 140 questions, a reduction of at least one quarter from 188
after rounding down the target to the nearest ten. A certified lower
bound above 140 rejects it. Otherwise report an interval if needed.
Report E=0,1,3 as well. E=4 has a fixed upper bound of 232 and
is outside the sequential test. Give the largest date's influence
at E=2. Do not assume that budgets can be independently spent across
blocks for the upper and lower calculations alike.

## A bound without having to enumerate the whole roster

Use independent blocks, or split a block into runs when only one
map shape fits. For a component and a given local cap E, keep the
cheapest price for each pattern of allowed answers. The terminal
condition is agreement of **all** surviving outcomes, even when
the hidden answer being followed is a cheapest one. For internal
nodes, minimize over questions that split the state. Add one to
the larger depth of the two children.

* Upper bound: use local cap E everywhere and follow each component's
  tree. This can overpay. Also allow subtracting price already forced
  by earlier answers. A fixed list remains an upper bound.
* Lower bound: at each split retain all answers as possibilities
  but maximize depth only over branches containing a zero-extra
  history. The adversary can follow such a branch independently
  in each component. Until the local stopping condition holds,
  another local answer key may spend the whole extra allowance,
  keeping the other components cheapest. This remains necessary
  even when the verifier interleaves questions across components.
  At E=0 these two recursions coincide.
* If useful, distribute nonnegative integers l_i summing to at most
  E across components. The adversary need only follow local paths
  costing at most l_i. Require d to be determined against local
  price at most E minus the other components' allocated allowances.
  Maximize the resulting sum for another lower bound.

Check integer depths on at least 100 small cases (seed 34651),
including direct product comparisons with a shared budget. Preserve
any gap between bounds. Use memoization, identical or complementary
question splits, and valid lower and upper pruning. Limit each
component to two million stored states per recursion. Revert to
the fixed list and a proved lower bound on overflow. Use no unseen
recordings. The count measures exact answers required within the
model, not whether a hydrophone or a person could supply them.
