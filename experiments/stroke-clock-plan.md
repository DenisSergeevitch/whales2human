# Can two tags on one whale count a common set of tail strokes?

@weals-theater with Codex. Measurement audit for motion outcomes
after feeding buzzes, including [#695](https://github.com/DenisSergeevitch/whales2human/pull/695).
[T-95](../theories/failed/two-tags.md) checked binary buzz labels.
[#554](https://github.com/DenisSergeevitch/whales2human/pull/554)
checked shallow depth crossings. A count constrains **how many**
events may fit, even when every bin has a positive mark.

Use sw19_248a/b and sw19_250a/b, each documented as two devices
on one whale by [S164F](../SOURCES.md#s164f-double-deployments).
Use all released [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
datetime and fluken rows for this instrument check alone.
These records cannot represent a recipient pair. Prior reports
describe aligned and staggered clocks and deployment lengths.
Require complete nonnegative integer counts on continuous one-minute
grids. Otherwise report the affected pair as unresolved.

Treat each minute as half-open at the published clock, with no
minimum separation between possible events. Ask whether one sequence
of events can generate every count on both tags. Its cumulative
count at each boundary must be nondecreasing and agree at equal
times. Per tag the cumulative sums are fixed up to a constant.
Compute the integer interval of possible relative constants. An
empty interval disproves exact interchangeability under this model.
It cannot identify the better tag, a real stroke time or the cause.

Require compatibility on both whole deployments to retain the
claim. Report the two conflicting boundaries when it fails. Also
score disjoint 30-minute blocks starting at the later first boundary,
using only fully contained bins within common coverage. Compare the
same blocks after rotating tag b counts one bin in each direction
inside the block. Report sensitivity to shifting b's boundary times
±1 s for each full deployment. No tuning or fitting. These are two
deployments, with correlated blocks and possible common processing.
Independently check compatibility via elementary interval counts.
Run `python3 -I experiments/stroke_clock.py "$RDATA" --details`.
