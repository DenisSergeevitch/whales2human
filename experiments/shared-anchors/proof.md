# Exact repair counts between shared calls

Performed by: @weals-theater with OpenAI Codex

These claims are conditional on fixed lists, distinct wearers, one
mark per physical call on each list, and the interval memberships in
[the plan](plan.md). The cost counts edits of individual recorded
Focal bits. No acoustic likelihood enters it. A *fresh* source is
distinct from both wearers and from every other fresh source.

## Why extra pairings cannot help

A feasible pair of marks for one call has at most one true wearer
claim. Split an optional pair into two consecutive events. Keep its
true wearer if present and give the other mark a fresh source. When
neither mark has a true wearer claim, use two fresh sources. This
preserves the corrected bits on both sides and cannot add an equal
adjacency. It also preserves local start order when required. An
unpaired true negative can likewise receive its own fresh source.
Here a true negative means only that this tag's wearer did not make
the call. The same choice works on a shared anchor with two true
negatives, using one source for that anchor on both sides.

Changing a recorded zero to a true one can be avoided. Replace the
newly claimed wearer by a fresh source. This removes an error, never
adds one on the opposite side and never forces a repeat. Thus it
suffices to change ones to zeroes. A shared double positive costs at
least one correction. One suffices to leave either wearer. Two
allow a fresh source. A single positive can remain, or be removed at
cost one. This argument uses unlimited other voices. In the separate
two-wearer control we instead forbid extra pairings and require the
two anchor bits to be complementary.

## One interval

A repeat means equality of the two sources at adjacent positions.
Inserting a fresh source between them breaks the repeat. Every repeat
needs a separate insertion if the original positions and their labels
are held fixed. This is why the minimum count H of calls unseen by
both tags equals the minimum repeat count in the observed union.

Suppose two endpoint sources are fixed. Among $m$ interior events
let $a_i$ come from wearer $i$ and let $b_i$ be the number of endpoints
from $i$. The remaining events can use fresh voices. Then the minimum
number of repeats over arbitrary interior orders is

$$h=\max\{0,\ 2a_A-m-1+b_A,\ 2a_B-m-1+b_B\}.$$

There are $m-a_i+1$ possible runs of $i$ at most: the non-$i$
interior events can each separate runs, with one additional run.
Thus at least $a_i+b_i-(m-a_i+1)$ repeats are necessary. At most
one wearer has a positive bound.

To show sufficiency for **any number of colors**, consider an arbitrary
multiset of interior colors with two fixed endpoints, counting each
fresh source as its own color. For each color $i$ put
$d_i=2a_i-m-1+b_i$. The sum of any two different $d_i$ is nonpositive.
If some $d_i>0$, write the non-$i$ interior events in any order.
Fill each of the $m-a_i+1$ spaces around them with a nonempty run
of $i$, using a fixed endpoint of color $i$ in its boundary space
if available. There are enough copies because $d_i>0$. The fixed
endpoints of other colors are now separated from all non-$i$ interior
events. The only repeats are the $d_i$ excess copies inside the runs.

Otherwise every $d_i\le0$. Use induction on $m$. At $m=0$ the two
endpoints differ. For $m>0$ choose a next color $j$ different from
the left endpoint $u$. If some color other than $u$ has $d_j=0$,
choose that one. There cannot be two such colors: reaching zero for
two requires that both endpoint colors lie among the pair, hence
one is $u$. A zero-bound color different from $u$ must occur in the
interior since $m>0$. If none is tight, choose any available color
other than $u$. Such a choice exists, for otherwise $d_u>0$.
With one interior copy of $j$ removed and $j$ now the left endpoint,
$d_u$ and $d_j$ are unchanged and all other $d_i$ increase by one.
They remain nonpositive. Induction completes the construction.
This also proves the formula for the two-wearer control.

A correction of one interior positive claim reduces its wearer's
bound by two. With $h>0$ the responsible wearer has at least as
many interior claims as either other wearer. Keep all reductions
up to the smaller of this count and $\lceil h/2\rceil$. With zero
interior events an endpoint repeat cannot be removed this way.

## Shared endpoints

[frontier.py](frontier.py) keeps a table of attainable (errors, H)
pairs for each possible current anchor source: A, B or fresh.
At the next anchor, pay its corrections once and add each attainable
interior pair. A cheaper prefix with no more H and the same last
source can always substitute for a dominated prefix. All remaining
decisions see the prefix only through that source, which proves
the recurrence by induction. Add separate chain tables by the same
minimum-cost rule. For fixed local order use the two prefix lengths
and the last source to enumerate both possible next lists.

This consistency can matter. With three successive anchors claiming
A alone, both wearers, B alone, the shared middle anchor needs one
correction. Each interval separately can avoid a repeat by retaining
a different middle source. The chain needs one unseen call or one
further correction.

## What changes if a shared anchor was a false match?

The [additional result](release-plan.md) applies to chains with no
interior observations and no double positive anchor. Turn each
non-wearer pair into a fresh source. Connect consecutive anchors
claiming the same wearer. Let $R$ be the number of these edges
and $K$ the maximum number with no common endpoints.

With at most $e$ wrong label bits and $f$ links allowed to split
while **retaining both observations**, the exact minimum is

$$H_{\min}(e,f)=\max\{0,\ R-2e-f,\ K-e-f\}.$$

First handle corrected positive bits as above. Before releasing links,
one correction touches at most two edges and at most one edge in a
matching. Hence at least $\max(0,R-2e,K-e)$ repeats remain. Each
path of length $l$ edges has matching number $\lceil l/2\rceil$ by
taking alternate edges and counting vertices. On that path change
the second, fourth and following even-numbered internal vertices,
up to $\lfloor l/2\rfloor$ of them. These each remove two edges.
If $l$ is odd, one last edge remains, removable by changing its final
endpoint. Use the two-edge changes first across all paths. Their
number is $R-K$. This attains the claimed minimum for labels alone.

Now consider any block of $m>0$ consecutive released links, after
label corrections. Split any optional new pairs as above. If a
boundary of the chain is released, at most $m$ old adjacencies
touch the block. Between two retained endpoints there are $m+1$.
To save more than $m$ repeats all $m+1$ must originally have been
the same wearer. But after splitting there are still at least $m+2$
positions from that wearer, including the two retained endpoints,
among $2m+2$ positions. Only $m$ other positions can separate them.
At least one repeat remains, **even with arbitrary interior order**.
Thus each block saves at most its number of released links. Sum
over the disjoint sets of affected edges.

For attainability, release the **right** endpoint of any remaining
repeat, putting its non-wearer mark first as a fresh source and its
wearer mark second. This removes precisely that incoming repeat and
leaves the outgoing comparison unchanged. Apply this to as many
remaining repeats as the budget allows. Both local lists retain
their order. The formula therefore holds both with and without that
order constraint. [release.py](release.py) checks this construction
at every budget through saturation and separately enumerates all
strings up to length six.
