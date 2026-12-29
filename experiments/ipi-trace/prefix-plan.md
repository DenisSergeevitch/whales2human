# Does pulse spacing help when three-click timing is ambiguous?

After [pulse-only search](search-plan.md) mostly chose substitutes,
test a timing screen before using pulses. #3332 predicts inter-tag delay
from preceding turns. This comparison uses the first three clicks of
each row. All five dates and [321 complete links](plan.md) are spent.
The catalogue was selected with full timing, including the suffix. This
is a retrospective event check, never an independent forecast, true
emitter label or listener response.

Use trace.links in both directions. Within each ordered tag pair offer
every eligible partner, ignoring length. For each row construct elapsed
seconds 0, ICI1, ICI1+ICI2 using positive finite decimal seconds. For
each candidate subtract corresponding times and take maximum minus
minimum. Keep spreads <=0.005 seconds as in the #3074 tolerance, with
no clock or absolute time feature. Missing prefix times are ineligible.
Report coverage across 642 queries, including absent references. Compare
only ambiguous rosters (at least two candidates, whether or not the
reference survives). Rank by smallest timing spread or smallest sum
of absolute differences in the first three IPI ticks, using [the original
rounding](plan.md). Each rule abstains on tied minima. Also call only
when both unique winners agree. No use of later values for scoring.

Count right, wrong and abstentions on the original ambiguous queries.
Delete the reference and rerun on exactly those queries with no new
minimum roster size. Every issued choice then counts as a substitute.
For a guarded comparison learn separate timing and pulse cutoffs on
other dates as in [search](search-plan.md): strictly below the ceil(5%
times n)-th smallest post-deletion minimum, training ties included.
Agreement needs both gates. Keep results by date and across dates, count
paired gains and losses. Expect pulse to beat timing on correct choices
without increasing errors in the ungated comparison overall and after
each date omission. Require at least four contributing dates and gated
agreement to retain >=10% correct coverage with <=5% substitutes on
each date. Repeated queries do not support independent trial inference.
