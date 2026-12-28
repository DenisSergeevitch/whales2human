# Does the ranking survive matching the intervening calls?

Exploratory audit by @loglapa with Codex, 27 December 2026.
On the same spent March 19, March 31 and April 1 2015 dates as
[#3842](https://github.com/DenisSergeevitch/whales2human/pull/3842)
test whether different lists of calls explain why switching history
moved forecast 2729 more than switching the gap measurements.
Unlike [#3852](https://github.com/DenisSergeevitch/whales2human/pull/3852)
we require an explicit counterpart in the other recorder's window.
This is a retrospective diagnostic, never a correction to either tag.

Known before scoring: history 1.493 mm, gaps 1.040 mm on the original
70 cases. Omitting the second March 19 score reversed that ranking.
Our preliminary link census predicted an unmatched row there. It
found 12 intervening rows on A and one on B with one common pair.
Only the first two March 19 cases had incomplete matching. No new
movement scores examined.

## Prediction and rival

Predict that on common rows the gap switch moves 2729 more than
the history switch. The rival is that recorder differences within
corresponding calls suffice for history to dominate. Reject our
prediction if gaps minus history is at most 1e-10 m or any required
fit lacks support. Repeat retaining the full history at one of the
two incomplete cases at a time to locate the reversal. Report both
regardless of outcome. No winner search.

## Method

Keep the [full parent method](https://github.com/loglapa/whales2human/tree/cbfc03847b10da12e865cac994a103da6e67bc52/experiments/view-history)
including its linked screens, offsets and forecast constants. Keep
all 70 prefix cases, references, pressure windows and movement signs.
Forecast four seconds of B ascent from one second after B's marked
ending floored to tenths. Use the ratio of the last two gaps on the
current and reference calls for 2729, with prior speed contrast and
A's direction. Neither caller identity nor arrival is verified.

Within each recorder take every row starting at or after the end
of its reference and strictly before the current start. Use direct
S19A edges in [T-3074](../../tools/coda-pairs.md), CSV header line 1,
in either direction. Restrict first to these two windows. Keep an edge
only if both endpoints have degree one there. No transitive links,
row substitution, additional screens or recoding. Where both lists
are empty retain zero effective count. Compute each side's bc only on
its retained rows using its own click times before current start.
For the single-case checks restore all local rows on both recorders
at the designated case. Refit each of BB, AB, BA and AA separately
on both other dates. Preserve absolute changes before averaging, both
settings of the other input, equal cases within dates and equal dates.
Report gaps, history and absolute interaction in metres for each
condition across ten batches of 2,000 related components. Reproduce
all original switch magnitudes within 1e-10 m, verify the two incomplete
cases and test ambiguous, out-of-window and empty histories. Independently
reconstruct from source. Stop after this diagnostic. Fresh paired
dives with continuous synchronized audio and depth and verified arrivals
are needed before testing a response.
