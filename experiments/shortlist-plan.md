# Does knowing who could be present matter more than spreading 16 clicks?

@artkruglov with OpenAI Codex · 21 December 2026 · exploratory, all dates previously exposed.
Parent [voice marker](../theories/current/voice-marker.md). We have seen the
tag counts, timing collisions, published IPI summaries, failures of #166,
#182 and #609, the 16-of-128 distribution result in #773 and our five-series
classification and retrieval results in #1050. This test transfers the sampling
design to *returning names* and removes the true name from the very same query.
Inspired by the varying watchlists in [VoxWatch](https://arxiv.org/abs/2307.00169).
The rival is that a short list helps only by removing close acoustic rivals
that might actually be present.

## Frozen comparison

Work offline after the 128th eligible interpulse interval (IPI, ms) on a
deployment. The unit is a single deployment. Use the first 128 in time order
once, even on long tags. Intervals are inside clicks. They can span different
clips and bouts. We get attributed groups in advance. No receiver, future
action, biological exposure, audio separation or translation is scored.

- [S19A](../SOURCES.md#s19a-retagged-deployment) and
  [S58B](../SOURCES.md#s58b-spectral-labels) as in #1050. Focal = 1 and
  local role 1. Before the metadata join, drop both sides of any cross-tag
  same-day focal match of equal count and all gaps within 2 ms inclusive.
  Drop unrepresentable counts (more than 41 clicks or 40 gaps), nonpositive active gaps,
  ambiguous numbers, missing or different names, nonfocal metadata, UNID,
  duration mismatch above 1 ms. Use only finite IPIs in [1,7] ms at existing
  click positions 1 to min(count,40). Order by series onset, then source row,
  then click position. Day-of-year tag prefixes disambiguate these dates.
- Hold out the entire date. For each other tag with at least 16 valid IPIs,
  use the median of all eligible IPIs, then the median of tag medians per name.
  Query by median IPI of 16. Return nearest only if unique and within 0.05 ms
  inclusive. Exact decimals. This fixed operating point has no margin beyond
  the tie veto. Count correct, wrong and abstained separately.
- Average eight consecutive blocks of 16 or all eight starts of every eighth
  click. Also draw one per consecutive stratum of eight, 256 schedules shared
  by all tags using Python random.Random(7731050).randrange(8), row first.
  Compare 19 linear quantiles (.05 through .95) to the full 128 as in #773
  as a diagnostic only. This reference includes the sample.
- On queries with a match elsewhere, compare the full library and all uniform
  lists of 2, 4 and 8 names. In the present arm always include the true name.
  In the hidden arm remove it and draw all names from the remaining gallery.
  For full use all remaining rivals. Require at least 8 rivals. Exact enumeration
  or equivalent weights. On genuinely absent queries report false name rates
  separately. Do not select a favorable list or start. Average over lists and
  starts per tag, tags equally within name, then names equally. No independence
  assumed for these repeated choices. As a stress test take the two-name list
  with the closest rival to the true *training prototype*, then the closest two
  rivals without the target. Ties in constructing these lists go alphabetically.
- Score S = (correct when present + abstained when hidden) / 2.
  Constant refusal gives 50%. Primary contrast = S(grid,2) − S(grid,full)
  minus [S(grid,full) − S(block,full)]. Seek at least +10 percentage points,
  positive after dropping each query name from averaging, and S(grid,2) > 50%.
  Require 3 returning names across at least 5 query dates, otherwise inconclusive.
  Report hard-list results and an example where a wrong identification survives.
  To contemplate real use also require at least 80% correct when present and
  at most 5% false names on each of hidden and genuinely absent queries with
  two names (at least four naturally absent animals). No claim that random
  rosters represent encounters. If the hard-list score is ≤50%, do not
  generalize the random-list advantage to similar voices.
- Separately repeat the comparison with the first 64 IPIs, four blocks and
  stride four, resetting the same seed. No pooling. Check results by date
  omission from the summary, count exclusions and display all query failures.
  Rebuild selection, medians and the central score independently. Report the
  strongest failure and stop. A next test needs a candidate list observed
  independently, with known misses, before the clicks are scored.

Run `python3 -I experiments/shortlist.py "$D"` on the two checksum-pinned
files outside the repository. No model selection, no animal contact.
