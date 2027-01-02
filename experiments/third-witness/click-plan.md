# A missing row or clicks already inside its neighbor?

28 December 2026 · Follow-up after [the clock check](clock-plan.md)
· Performed by: @weals-theater with OpenAI Codex

The single strict guarded placement passed the disjoint external clock
check at 30.900 ms using every eligible external link. It needs only
1.650 ms with one. I know [#3510](../lag-triangles/README.md)
previously flagged an ambiguous merge in these recordings. Before
looking at the individual placement or running the click allocation,
I suspect that the middle on C can fit **inside either one of the
neighboring pairs of rows on A and B**, while keeping the endpoint
itself. I predict at least three simultaneous matches covering at
least 60% of the C middle clicks in one such allocation. A lower
maximum for every option defeats the prediction. Test every eligible
guarded interior of the strict placed natural question, keeping them
separate. No new natural example or new replication is claimed.

1. For the placement use both endpoint triples and **all** the same
   disjoint external links. Keep the 200 ms spread bound and
   constant offsets in the clock check. Test each neighboring
   A–B link (left, right) as the possible merged row pair.
2. Select triples of click indices, one per recorder, from those two
   A and B rows, and from the corresponding C endpoint row or the
   C middle row. Corrected times of every selected triple must fit
   the same 200 ms bound with the same offsets as above. No mark may
   appear twice. Require strict order on A, B and absolute C times
   together. Keep the three first clicks of the selected endpoint
   paired. Each pairwise lag span within the endpoint group must be
   at most 5 ms, and likewise separately within the middle group.
   The endpoint group needs at least three triples and at least 60%
   of the shorter of the endpoint rows on each C–A and C–B leg.
3. Maximize the number of triples from the middle. They need no
   first-click agreement with the merged row. For a stronger diagnostic
   also require a 5 ms A–B lag span across both groups together
   and enough total triples to pass the A–B link threshold. Count
   whether each interior was already linked to a tested row in
   [#3074](../../tools/coda-pairs.md), including parts. These links
   must not guide the allocation. Include an independent check.
4. As a permissive ceiling count C middle clicks which individually
   fit a click on each selected row with the clock constraints but
   without order, lag span, non-reuse or common offsets across clicks.
   Also screen the C middle against each C endpoint for a repeated
   pattern using the relaxed pair criterion of the first plan.

Passing would expose an alternative to the interpretation that all
traces were lost twice. It would not establish a true split, echo,
source change or even a distinct coda. Failure could also mean that
the model is too strict, especially with incomplete or shared marks.

## Wider falsification added after the allocation

The test above gave zero compatible clicks on either side, even
individually, for the five-click interior. That leaves two checks
before describing what was absent. First count what could be
explained by **any** listed click on A or B, including tails of
earlier trains and rows failing the quality filter. For each
potential middle-to-click association and each endpoint compare
the two within-view time differences. If a click is consistent
with the same radius u as the ends, both absolute differences of
differences are at most 2u. Use u = 200 ms, no outside links,
and report the smallest necessary u and failures of reconstruction.
Predict no compatible marks on either list. Also check for a C click
within 5 ms on another C row.

Second, determine if both original endpoints are consecutive in
the first-view, post-[cut](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
sample of [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
as reconstructed for [#4398](https://github.com/DenisSergeevitch/whales2human/pull/4398).
For this membership check only require the first S19A tag in register
order and numeric Focal 0 or 1 at both ends. The other fixed-block
conditions already apply to A and B here. Check whether a queried tag
has a skipped-seconds warning across the interval. Report an aggregate
membership count without releasing positions, labels or times.
