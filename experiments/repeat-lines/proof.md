# What the bound counts

[Plan](plan.md) · [Program](paths.py) · [Results](README.md)

A line is an ordered subset of one block with no overlapping marked calls.
A cover places every call on exactly one line. We charge a link if its
two counts agree but a different count started between them. Since the
linked calls are consecutive **on their line**, the intervening start
must be on some other line.

## From lines to edges

Make a left and a right copy of every row. Connect left i to right j
if the mark interval of i ends before the start of j. A matching means
each row gets at most one successor and one predecessor. Following
links cannot make a cycle since start times increase. Thus a matching
of size m on n rows gives exactly n−m lines, and conversely every
cover gives a matching.

* K = n minus the largest matching. It is also the maximum number of
  calls occupying time together. Such a group needs that many lines.
  Assigning each new start to any line already free meets this bound,
  because opening a new line means every old one is occupied.
* Delete the charged edges and repeat. The answer J is the fewest lines
  avoiding every return. A matching and a set of vertices meeting every
  edge, of equal size, certify the maximum independently. Each matched
  edge requires a distinct vertex from any such set.
* For k between K and n, R(k) is the minimum matching cost among
  matchings of size n−k. Allowing fewer lines gives the same minimum,
  since cutting any link adds one line and cannot add a return.

To solve the last problem with square assignment, add k dummy vertices
on each side. Real-to-dummy and dummy-to-real edges are free. Give
dummy-to-dummy edges and forbidden real pairs cost n+1. A feasible real
solution costs at most n−1. The optimum uses exactly k dummy partners
on each side and therefore n−k real links. We check the assignment,
reconstruct the lines and verify integer dual weights for the rows and
columns. Their sum must equal the assignment cost and each pair of
weights must sum to no more than the corresponding cost. Every assignment
costs at least that sum.

[Independent check](verify.py) stores, for every line, the first legal next
position, the previous count and whether a different count intervened.
At each start it tries each available line. Sorted line states merge
equivalent histories. Only the cheapest way to reach each state matters
because future costs depend only on that state. Thus this calculation
requires no graph matching.

## A shortcut with a counterexample

Cutting every charged link of a k-line solution gives a cover avoiding
returns, hence R(k) ≥ max(0,J−k). When R(K) = J−K the **entire curve**
is known. Cut any k−K of the charged links up to J and use the same
zero-cost cover thereafter. All observed blocks passed this equality.
It is unsafe to assume it before checking.

**The difference can be arbitrarily large.** Take n ≥ 3 rows with alternating
counts A,B,A,B,…, and intervals [2i,2i+3]. Each overlaps its immediate
neighbours alone. K = 2 forces every second call onto the same line.
Every one of n−2 links is charged. Three lines, taking rows by index
modulo three, always link different counts. Thus J = 3 and J−K = 1
whatever n. These are abstract time units. One may scale them freely.

**The reverse trap.** Take r pairs of simultaneous or overlapping A calls,
each pair followed by one separate B except after the last pair. Pairs
are separated in time. The [example](paths.py) uses distinct starts.
With no returns the only possible links join unlike counts. Each B
can supply at most two such links, so at least (3r−1)−2(r−1) = r+1
lines are needed. Use one line through one A in each pair and all B
calls, leaving each other A alone. This attains r+1. With two lines
put the remaining A calls together, paying r−1 returns. Even a spare
line still costs r−2 returns for r ≥ 2. Fixed periodic schedules give
this record without any response.

**A positive minimum does not locate a link.** With one spare, start from
any K-line cover. If it contains the proposed link, cut that one link.
The result respects the budget without it. A count can therefore be
forced when no single pair is forced. The block's row list and count
labels must be fixed for this argument. Splitting a line removes an
edge. Deleting a recorded event instead changes the graph itself.
