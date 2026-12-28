# What would undo a sign that survives minimum repairs?

27 December 2026 · @weals-theater with OpenAI Codex · After seeing
that the [primary paired result](plan.md) for A stays positive. The
broader errors below have not been scored. The same recordings are
used again. No estimate of an error frequency is proposed.

[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
computed edit costs on one fixed sequence. Here two lists constrain
one latent assignment and may disagree even before any extra errors.
Keep exactly the primary runs, first and last anchor in each, order
windows, known links and every recorded row. How many **additional**
errors would allow a nonpositive sum of within-run excesses?
I predict that incorrect credits alone can do it with fewer edits
than missing starts alone. A tie or a larger cost fails this
follow-up prediction. The primary verdict stays unchanged.

* On each merged event assign one of 10, 01 or 00 for the two
  wearers. Charge one per disagreement with an observed bit. A
  missing bit costs zero. Deduct the unavoidable one for every
  observed 11. Thus changing a single inferred caller can cost two
  extra edits when it contradicts both observed bits.
* Independently, allow any number of extra starts **missed by both**
  strictly between successive events in the chosen order. Charge
  one per inserted event of either projected role. Give them no
  minimum spacing and no credit cost. Do not extend the outer ends,
  impose a new block split, remove a row or change a link.
* Find the smallest total additional cost reaching zero or below for
  credits only, missing starts only and both together. For each
  calculate the minimum excess up to that cost and one edit earlier.
  If the minimum-repair lower bound is already nonpositive, use zero.
  Always recompute 2ab/n with the final counts in each run. Use
  unnormalized sums since the number of edges stays positive but
  can change. Report pooled results, single dates and all planned
  date omissions for projection A, and the pooled check for B.

For fixed projection choose the cheapest compatible assignment at
each event. Keep the least number of changes for each prefix state
with the count of ones, last bit and extra credit cost. Given a word
containing both bits, extra starts can be inserted at a change with
no extra switches, taking the composition as near half as attainable.
A constant word can stay constant or acquire the other bit for two
extra switches around one interior stretch. Use exact fractions,
minimize over words and allocations, and combine runs by cost.
Check these shortcuts against explicit inserts and assignments on
short examples. Verify the threshold with a rescorable witness.
The adverse edit costs are deterministic. Double misses need
independent coverage to measure, even if both recorders agree.
