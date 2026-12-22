# Does a receiver's last noise class predict a second annotation?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[#556](https://github.com/DenisSergeevitch/whales2human/pull/556)
required a match and compared labels. Here **hide the target on B**
when placing it on B's clock and test whether there is a match at all.
We have seen #556's low within-pair variation, #345's depth and clock
concerns, #585's prior-label forecast and #591's noise prediction.
No training or untouched encounters. A and B are recorders. The
question is about annotation availability, never hearing or behavior.

- Reuse [S82R](../SOURCES.md#s82r-recording-identifiers) tagged
  allcodas rows. Try every ordered same-date tag pair. Query every
  complete positive A train of at least four clicks, including nonfocal
  marks. Take reciprocal unique full-gap links (equal count, every gap
  within 2 ms, no role test) as clock anchors. Use nearest strictly
  earlier and later anchors within 60 s on A, omitting the query. Require
  ordered B times and offsets within 100 ms of each other. Use midpoint
  offset. This is retrospective. Bracketing is local support, not
  proof of recording coverage.
- Outcome one if any equal-count B row within ±100 ms of that projected
  start matches every gap within 2 ms. Compare ±5 s decoys. Check a
  looser first-three-gap match and timing alone to diagnose why links
  fail. Count ambiguity and possible double focal credits. A role is
  local and multipath, selection or copied marks can create agreement.
- Take B's latest focal onset 0.2 to 30 s before the projected start,
  rejecting ties or nonbinary URN. Expect lower match fraction at URN 1.
  Compare raw and within ordered tag pair, A focal status and count.
  For each such stratum compare **all** opposite-label nonreused pairs
  by bounding the number of positive (class 0 only matched) minus
  negative outcomes over every maximum matching. Also restrict to the
  same A excerpt and separately to 10 s label age. Contrast with B
  labels rotated one position in time within direction.
- Require 10 nonreused contrasts over three dates, else inconclusive.
  For support require a worst-case margin ≥10 percentage points with
  pairs pooled, positive after omitting each date and beating the
  rotated upper bound. Otherwise retire that prediction if testable.
  Count the maximum comparisons even with **only** direction held fixed.
  Report exclusions, examples and independent recount from the workbook.
