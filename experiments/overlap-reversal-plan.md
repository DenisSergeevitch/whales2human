# Does a swapped boundary reverse an overlap on a second date?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory · before scoring

[#658](https://github.com/DenisSergeevitch/whales2human/pull/658) already
found a March 31 overlap on one recorder and pause on another using
the same ten marks. Exclude that **entire date** from the repeat test.
#457 checked duplicated clicks, #627 edits in one call and #383 cue
order. Here count all comparable boundaries and their vulnerability.
No training or biological forecast. Both receivers' complete annotations
are available. Row membership may reflect path or picking differences.

- [S19A](../SOURCES.md#s19a-retagged-deployment), same-day tag pairs
  A < B. Take consecutive rows by onset in each tag, same excerpt (REC)
  within each pair, ≥3 clicks per row with all positive gaps present,
  distinct starts and signed pause ≤1 s (include overlaps). Require the
  same **ordered** counts. Pool and sort clicks within each pair.
- Require first starts within 50 ms after shifting by the nearest earlier
  ≥4-click unique reciprocal link (equal counts and each gap within 2 ms,
  per tag pair) starting within 60 s and ending before the pair on both
  clocks. No shared anchor rows. Allow ≤4 ms spread of B minus A across
  pooled ranks. Require unique match in both directions. Compare shifts
  ±1 through ±10 s of the predicted B start only. Count ties separately.
- An overlap means second start strictly before first end. Count a repeat
  only if opposite signs, strict pooled times, same ranks except one
  exchanged pair of marks ≤50 ms apart on both tags, spread respecting
  rows >4 ms and no shifted hit on that A pair. One on another date
  suffices. Zero in ≥20 new boundaries spanning ≥2 other dates retires
  recurrence in this sample, fewer inconclusive.
- For each strict match enumerate **all** single exchanges of opposite
  memberships ≤50 ms apart, preserving counts and order of starts, plus
  unchanged. Can a pair of tags supporting one sign also support the other
  with identical revised rank memberships and ≤4 ms spread? Repeat at
  25/100 ms and 2 ms spread. Show dependence on dates, shared rows,
  competing marks and roles. Report exact examples, no independence claim,
  check by a separate enumeration. No inference of identity or silence.
