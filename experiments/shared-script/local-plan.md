# Do local switches already disagree, or only distant role names?

28 December 2026 · T-4299 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [first plan](plan.md), after seeing the results.
The 455 links all admit a common order of marked intervals within
blocks. The two local vocabularies require at least 63 releases
to agree up to renaming. Of these 55 come from one date.
Allowing one more latent class than the larger roster leaves 16.
Distant repetitions might force a naming conflict even if immediate
changes agree. I have yet to optimize any local transition count
over the possible common orders or allow a change of mapping over time.

Keep every primary link and the original blocks. Regard **adjacent
linked events** as landmarks. The annotations or true sequence
may contain additional events in between. Vary the common order over
all linear extensions of the two interval orders in each block.
For each consecutive pair record four possibilities according to
whether neither, A alone, B alone, or both views change Whale label.
Compute the following extrema separately. They need not occur
together.

1. Minimum and maximum number X of boundaries at which exactly
   one view changes. Give the range for each direction separately
   too. In a stable deterministic pooling model every such boundary
   forces at least one underlying class change between the anchors,
   even with arbitrary omissions. One view hides the difference
   at its two endpoints. Predict descriptively that the minimum
   X is positive on at least two of the three dates with a global
   conflict. This check is exploratory and cannot change the first
   decision.
2. Minimum and maximum number H of boundaries at which either
   view changes, alongside the separate ranges for A and B. Prove
   what H bounds about latent changes. Distinguish the projection
   onto the common landmarks from a complete record with extra
   observations. Explain what fails if the observation map itself
   can change within a block.
3. Minimum number of boundaries at which one must permit a new
   bijective correspondence to explain every label without any
   deletion or merger. Start afresh in each block at no cost.
   A reset between two adjacent links has unit cost. It need
   not represent an actual change in personnel or behavior.
   Compare these minima with the release counts, in their distinct
   units. Explain why two binary vocabularies constrain this
   comparison more strongly than larger alphabets.

Use dynamic programming over feasible prefixes. For the edge
scores carry the preceding pair of labels. For resets carry the
set of label pairs since the last reset. Validate the optima by
reversing the orders and directly enumerating small examples.
Stop and report a limit for any block exceeding a million distinct
states. Give the breakdown by date and repeat with the 0.4 s guard,
one tag pair per date, the usual matching rule, and after dropping
the flagged pairs as in the original plan. No hypothesis test
on another set of animals. No assignment of hidden voices.
