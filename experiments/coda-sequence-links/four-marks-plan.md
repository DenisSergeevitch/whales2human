# Four corresponding marks out of five, then chronological order

27 December 2026 · @Serouce · T-3651 · exploratory review follow-up

[The review from @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3651#pullrequestreview-6518885666)
reports 331 passing references, 330 required by order, 27 nearest
A-to-B substitutions and none forced by order after one partner loss.
Those counts and the [original results](result.txt) are known. The
review did not measure optional alternatives or a second loss. Does
one more loss turn an ambiguous choice into a compulsory substitution?
This can distinguish a link ruled out by order from one hidden by our
policy of abstaining on ties.

Reuse the [original plan](plan.md) through "Build the lists" with
its exact versions, qualifying five-click rows, clock masks, 366
one-to-one references and all other eligible rows. No two-choice
restriction. Both S01 encounters (29 April 2014 and 31 March–1 April
2015, including other views) have been used. No fit, holdout or new
recording. The reference itself uses clock and partial click agreement
([T-3074](../../tools/coda-pairs.md)). The [shared-rhythm guide](../../theories/current/shared-rhythm.md#could-one-displaced-click-explain-the-disagreement-between-tags)
describes a related two-gap problem. As in the original, this is
offline after both lists end. No claim about the emitter, listener,
true pulse, behavior or generalization. A change in direct path,
echo, propagation or annotation can resemble a displaced click.

## Distance and comparisons

For each possible pair of rows within a date take five relative click
times on each tag, starting at zero and accumulating the four gaps.
Subtract corresponding times. For each position j=1,...,5 omit the
same position on both tags and take the range (largest minus smallest)
of the other four differences. Use the smallest of the five ranges as
the distance. A pass needs distance ≤1 ms. Decimal arithmetic throughout.
Keep the **original** start times for ordering even when j=1. Do not
independently slide or reorder individual clicks. Without any omission
also count pairs with range ≤1 ms on all five.

Compare with largest absolute corresponding gap difference ≤1 ms and
≤2 ms on the identical pool. Cross-tabulate the old 1 ms gate against
the new one, including any old pass now rejected. Of the old misses
count those with largest gap error strictly below 2 ms and those
at most 2 ms. Among rescued misses give the count permitting exactly
one omission by position and the count allowing several. A compatible
omission does not locate an actual error. Keep the disjoint dates and
pool totals, grouping the two 2015 dates for encounter sensitivity.

Use the [original definitions](plan.md#same-graph-different-assignments)
for nearest (unique minimum or abstention) and order (largest strictly
increasing chain in the two start times, without distance tie-break).
Include all qualifying rows. Report references and unlisted edges in
any longest chain and in every one. Report newly compulsory and lost
reference links against the original 1 ms rule. Optional means possible
but not compulsory. A compulsory unlisted link is not necessarily wrong.

## Losing a partner

For every one of the 366 reference links in each direction remove
the reference partner, even when the pair failed the gate. At the
surviving query count **one** substitution if any link is forced
in all largest chains. Count possible substitutions separately if
a link occurs in any such chain. Count nearest choices after loss.
If no alternative edge at the query exists, all rules must abstain.
For each surviving alternative whose other endpoint has a distinct
reference partner, also remove that partner as in the original plan.
Report possible and forced by alternative, once per query direction.

Separately, after hiding the reference partner, allow *any* one more
row deletion on either tag, keeping the query. Count queries that
can have a possible or a forced substitute in at least one such
two-loss case. Include rows not linked in the reference. For a specific
rival edge e preserve both its endpoints. In the single-loss graph
let K be the maximum size and L the maximum through e. If K−L > 1,
one more removal cannot make e possible. If K−L = 1, one more cannot
force it. Otherwise test deletions of all incident rows except the
protected endpoints, and include unchanged outcomes if there is
an isolated row to remove. This is exact since removal destroys at
most one link of a maximum chain and cannot increase L. Give a
counterexample by date, direction and counts if recovered. No exact
event times or raw rows.

For the new gate reverse the B start ranking as a negative control.
Separately exclude any row with a gap strictly below 15 ms on either
tag and score references with both endpoints left. Repeat the intact
and single-loss tests for these two controls. No gate selection.

## Decision and replay

A reproduction needs the review's counts including 57 of the 92 old
misses passing and retained counts 76, 195 and 59 by date. Report
differences under the written rule rather than modifying it. A stronger
claim of exclusion fails with even one possible substitute. Protection
against a second loss fails with a single forced case. Independent
calculation on the same data checks the implementation only. Compare
with an independent grid or chain recount, small exact tests and the
previous gate. The new rule is a candidate to fix before examining
independent, synchronized recordings with blind marks and known missing
copies. Retain the original gate as comparator.

From this directory run `python3 -I four_marks.py S01.csv` and
`python3 -I test_four_marks.py`. Use the dialogue filename from
[the replay instructions](README.md). Public outputs are aggregates.
