# How much independent verification does a turn score need?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## A decision about observations

[#3449](https://github.com/DenisSergeevitch/whales2human/pull/3449)
asked what *one fixed forecast* could guarantee against both simple
rivals on these same 116 decisions. Even an oracle could guarantee
only 2.56 percentage points with equal dates at the cheapest label
repair, and 2.35 without randomization. Now allow **new evidence**
that answers specific same-caller questions. Which questions would
suffice to score **every** two-choice forecast unambiguously,
regardless of the answers? The possible histories, aggregate ranges,
window counts, block lengths and numbers of disputed positions are
known. We have not optimized the queries.

This is an offline verification task after predictions are frozen.
Never feed a query answer to a prediction about that window.
No new observation, caller attribution, listener, hearing, behavior,
probability of a reply or population claim. A minimum number of
answers need not correspond to a feasible field protocol. If the
true history lies outside the model these guarantees need not hold.

## Same roster, new target

Use exactly the [#3449 input and cost rules](https://github.com/weals-theater/whales2human/blob/d2447e59aa9f093cca2b6f3ae622fa57f7b9771f/experiments/turn-ceiling/plan.md)
and [#3445 screens](https://github.com/weals-theater/whales2human/blob/aea5e648b4130e7d246800ee5e372086f499aa97/experiments/turn-consensus/plan.md).
Both files are required, unchanged, after SHA-256 checks.

~~~text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  s19a.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
~~~

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
  Whale Project recordings retagged by Assayag et al. at aab40e2.
  @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  links at 986269c. All five dates spent including overlapping S01
  views. No splits. Use links unique at both ends per pair, choosing
  the most surviving links on each date, ties in tag name order. Within
  the intersection of both (tag, REC, Bout) blocks sort by left printed
  TsTo then file line. Require 447 links, 43 blocks.
* Slide U,V,W over links. Both tags must give the same order with
  consecutive unique start times among all rows of the local block.
  V follows U within 7 s and W follows V within 4 s. On both views
  U and V have two or more clicks and finite positive ICI1, each
  second click strictly before the next onset. The sign of ICI1(V)
  minus ICI1(U) agrees and is nonzero across tags. Use exact printed
  decimals. Stop unless the date counts are 29,1,55,30,1 on 29 April
  2014, 19 and 31 March 2015, 1 April 2015 and 12 May 2016.
* Use one partial one-to-one pairing of the two sets of local names
  per block, including unpaired and zero-count matches. At each link
  choose one label including a possible new name. Pay one change for
  each renamed view disagreeing with it. Price all positions even
  outside windows. Require the sum of block minima to equal 63.
  A history may cost at most 63 + E. Allow E = 0,1,2,3,4. Two is
  the first budget that reversed the #3449 sign. Four pays for
  replacing both ends of any one comparison. None estimates a
  recording error rate.
* For every window recover the difference d = 1[U=W] − 1[V=W].
  This suffices for any advantage between forecasts choosing U versus
  V at V click two, evaluated against the next mark W. It is also
  necessary, since two policies could differ at only one window.
  We do not require distinguishing two hits from two misses.

## Price a fixed set of checks

One check asks whether two linked series inside the same eligible
triple have the same latent label. It does not provide a name. The
available pairs are U-W, V-W and U-V for each window. Count a repeated
edge once across windows. Choose all questions **before** seeing
answers, with the same unit cost. The direct baseline verifies U-W
and V-W everywhere, 232 distinct checks. Also optimize using only
those direct edges to measure the value of U-V comparisons. As a
second baseline count the direct edges whose truth varies across
admissible histories. Ask whether knowing every U-V relation alone
determines d. Do not use gaps, clocks or evidence outside the
triples for independent answers.

**Prediction.** At minimum repair, fewer than half the 232 direct
checks suffice, yet at two extra edits more than half are necessary,
even with U-V available. Both strict inequalities are required.
Report the minimum for each budget, date contributions and influence
of each date deletion with the same extra allowance above the new
minimum. Report lower and upper bounds wherever the search is
incomplete. Give an optimal list or a reproducible way to obtain
one without releasing original names.

As a robustness check, repeat with at most one erroneous answer
anywhere in the entire returned list. Repeated separate judgments
of a pair are now allowed at one unit each. The goal is unique
recovery despite the error, without assuming a distribution for
it. Compare with three copies of a shortest error-free list. A
shared systematic error could defeat this protocol.

## Certificates and independent check

Two allowable histories with different d vectors must differ on
at least one selected answer. With one possible error their lists
must have Hamming distance at least three, because the radius-one
answer sets otherwise intersect. Those constraints are sufficient
as well. Thus require at least 1 or 3 total checks on every set
of differing edges from such a pair. Compare two histories that
can each use the full extra budget. Never split it between them.
Block minima add exactly since any counterexample within a block
can be extended by identical cheapest histories elsewhere.

Compute the smallest sets of differing answers by exact enumeration,
dynamic programming or separation. The last two labels of each
history suffice to extend it under a fixed map. Three spare labels
suffice because no query spans more than two indices. Disconnected
runs may still share the map. Check the price on unqueried links.
Use subset dominance only where it preserves all remaining
possibilities. Give exact upper certificates by checking no two
histories in a block can agree too closely on the selected list.
For a lower bound use explicit conflicting histories, disjoint
constraints, integer branching or another exact certificate. At E=4
try making the two ends of a direct question use a shared fresh
symbol in one history and two distinct fresh symbols in the other.

Independent check by exhaustive anonymous partitions on at least
100 synthetic blocks, seed 344951, length 3 to 6, including ties and
repeated questions. Compare the actual minimum with direct enumeration
of small designs where possible. Check monotonicity in E, invariance
to swapping tag names at fixed windows and bounds from direct checks.
Stop a block after 2 million retained states in one layer or 1 million
integer search nodes if needed. Keep all incomplete bounds visible.
A counterexample determines what the **score** requires under the
chosen error model. It supplies no new listener evidence.
