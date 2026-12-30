# Can a second observation tell us who made 48 search clicks?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory source audit

[#4614](https://github.com/DenisSergeevitch/whales2human/pull/4614)
picked the listing tag on 60.01% of trials averaged by wearer
(59.02% without training). The same train can reach two tags.
A location or a field observation assigning the clicks independently
of that list, its rhythm score and the movement being tested could
distinguish a producer from a nearby recorder on those same dives.
[The earlier search](../gap-and-mount/search.md) needed a record
of **missed** emissions. Here even one positively identified run
could help. [The paper screen](../caller-located-papers.md) sought
codas. We want regular echolocation clicks.

## What would count

This is an offline availability check after the whole run. No
recipient, movement outcome, forecast horizon, training, holdout
or progress check. No new inference about sound reaching a whale.
First look for an **event reference**, even on one whale. Require

1. Publicly checkable individual times for sperm whale search
   clicks, recording key and clock units, and a route from those
   marks to a particular observed animal or tag wearer. Report an
   anonymous acoustic track separately. A study naming a focal
   animal or reporting a count is a lead.
2. Inspectable independent attribution evidence for the same marks,
   e.g. array arrivals tied to a separate animal track, or synchronized
   observations isolating one animal with a check for other callers.
   Require a check on direct arrivals versus copies, plausible
   competing sources and clock uncertainty at the match. Matching
   gaps can align two records but cannot alone identify the emitter.
   A second label on the same list or movement under test fails.
3. For a **block** require 48 consecutive assigned times for that
   animal in a continuous segment of one dive with all 47 gaps in
   [0.25, 1.5] s, inclusive, as in the [parent plan](https://github.com/ivanbaluta/whales2human/blob/ee886a90152c276de3c77bc544602eb643487322/experiments/rhythm-transfer/plan.md).
   Split on any uncertain mark, clock break or out-of-range gap.
   Count disjoint blocks from each run start. Never concatenate
   cuts or infer silence. This precedes wear and matching filters.
4. For a **paired lead** also require synchronized three-axis
   acceleration on two documented wearers through that block, wear
   bounds and a clock mapping to each. A reference alone is useful.
   Leave the full matching, shifts and any biological score for a
   separate plan. No animal names from deployment numbers.

## Search and checks

Freeze these eight routes from prior work, counting each once
regardless of papers, dives or mirrors. Compare documented leads
with inspectable events, blocks and paired leads. Seek at least
one event reference. A missing, closed or unreachable link leaves
that route unverified. Report which direct file or methods check
failed, the strongest near miss and what could change the answer.

- Dominica [Bøttcher et al.](../../SOURCES.md#s785p-pulse-intervals-across-receivers)
  compared a tag and remote hydrophone. Recheck all same-click
  comparisons against the original paper and look for the join
  to [S06](../../SOURCES.md#s06-depth-and-posture) /
  [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
- Dominica 1991, [S1575W and S63W](../../SOURCES.md#s1575w-dominica-transponder-cruise),
  tape 91003. Check the tagged-animal excerpts individually.
- [SIRENA-01 SW01-275b and DETEKT](../gap-and-mount/search.md)
  (two routes), [Norway sw19_241a/b](../click-imprint/intervals.md)
  and [SWSS 11 September 2002](../../SOURCES.md#s174g-gulf-trio).
- Wahlberg (2002, Andenes) and Thode (2004, towed array),
  rejected for a different signal in the paper screen.

Also search the public web for the studies and open recording
releases using sperm whale, echolocation or usual clicks with
localized, hydrophone array, tag or ground truth. Follow archive
links and record queries and any additional concrete recording
leads separately. No claim about the fraction of all archives.
Check [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
no contact. Link only to material under its original terms.

Two necessary conditions can be checked even without the marks.
For each S785P same-click set of N over D represented dives,
give the optimistic ceiling floor(N / 48), then the tighter
maximum sum of floor(n / 48) across D positive integer dive counts
summing to N. These assume no missing clicks or bad gaps. For
91003 verify both [catalogue hashes](../../SOURCES.md#s1575w-dominica-transponder-cruise).
Use the [earlier selection](../independent-recording-leads/check.py)
(genus name lowercased Physeter catodon or Physeter macrocephalus,
21 October 1991, record number starting 91003). Count finite
positive signal.cut_size seconds reaching 47 x 0.25 = 11.75 s,
report missing durations and maximum. Compare by record ID and
duration between conversions. This tests advertised cut lengths
only. No sample-rate inference from WAV headers. Independently
recount from the sources before reporting.

Earlier reviews, including [T-785](../../theories/failed/duet.md)
(414 and 46 matched clicks), [#1575](../../theories/current/independent-recording-leads.md)
(76 cuts), the Norwegian interval agreement and all #4614
results were known. Keep the 1991 cruise together. Dominica
2014-16 may reuse the exact #4614 observations. Count no new
date without a verified join. The [known faults](../../tools/known-faults.md)
on 90039 concern other recordings. Do not use tag clocks, gaps
in S429C, repeated tags or duplicate annotations to certify an
animal, a date or independence. Reproduce the bounds and catalogue
check with `python3 -I experiments/caller-evidence/check.py OLD NEW`
using the two compressed catalogue conversions, oldest first.
