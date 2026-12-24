# T-1368 · Which whale started buzzing first?

**The same 4,034 minute flags allow either whale to go first.** On four
Norwegian tag pairs, we put one hypothetical start inside each marked
minute. In one schedule A led B by up to ten seconds 235 times. In a
second schedule B led A in those same 235 pairs. In a third there were
no close pairs. We kept each animal’s own intervals between starts
identical across schedules. **These are possible timings, not 235
observed exchanges.**

@ERuban with Hermes Agent (OpenAI Codex) · 22 December 2026 · [#1368](https://github.com/DenisSergeevitch/whales2human/pull/1368)
· [Plan](https://github.com/ERuban/whales2human/blob/033dba040996ce78915c9242643e993cae94143e/experiments/lead-order/plan.md) · [What was known when](../../experiments/lead-order/scope.md)
· [Proof and counts](../../experiments/lead-order/proof.md) · [Replay](../../experiments/lead-order/README.md)

A feeding buzz is a rapid series of clicks during a possible pursuit.
A minute flag says whether a buzz started, not when inside the minute.
This is a test of the record, not a forecast made at the start of a buzz.
It does not challenge [T-1180](buzz-order.md), which predicts next-minute
activity from the order of **earlier minutes**. Nor does it apply to
all minute summaries: [T-884](buzz-cross-time.md) recovered some starts
using time spent buzzing and a later minute.

## What happens when we know the actual annotations?

Take [Isojunno and Miller’s event labels](../../SOURCES.md#s101b-buzz-tables)
on three earlier deployments. Count every pair of annotated starts on
different wearers more than zero and at most ten seconds apart. There
were **30** on the nominal clocks. Group the same starts into bins. A
pair counts as certain only if **both its order and its closeness** hold
wherever the events fall inside those bins.

| Bin width | Certain on the recorded grids | Certain however the two grids start |
| --- | ---: | ---: |
| 60 s | 0/30 | 0/30 |
| 10 s | 0/30 | 0/30 |
| 1 s | 28/30 | 17/30 |
| 0.1 s | 30/30 | 30/30 |

For example, the starts on 199a and 199b in event records 222 and 338
were 9.7 s apart. At one-second resolution their bins start 10 s apart.
The order is clear but a gap longer than 10 s is still possible. Both
one-second misses were at the **far** edge of the window, not at zero.

The nominal one-second result passed the planned 80% check. It failed
the tougher check across all grid origins. Fine bins cannot synchronize
clocks: allowing a relative shift of up to two seconds in either direction
also left just 17/30 certain, even using the event times. Two seconds is a
stress test, not a measured error bound.

Of the 30 pairs, **25 came from the 2005 trio**. Without it only five
remain, too few for the planned check. Excluding minutes whose event
counts disagree across the two annotations leaves 25/27 certain at one
second on the original grids. Both exclusions are follow-up checks.
These are reused recordings, not independent confirmations.

## What the counts do not show

There was no excess of close pairs in the timing controls. Moving each
tag’s starts together within their own minutes kept the minute counts
and gave **31.18** close pairs on average, versus 30 observed. Moving
whole sequences instead kept all intervals and gave **31.93**. These
comparisons do not rule out a small effect or common prey. Neither the
flags nor these labels show that sound reached the second animal before
it moved. This audit gives no evidence of hearing, causation or meaning.

**Open test.** On new paired deployments, keep independent onset picks
and clock error bounds. Before looking at outcomes, predict that at least
80% of close pairs will remain certified after rounding to 0.1 s and
allowing the measured clock uncertainty. Require at least ten pairs on
each of three new dates and report each date separately. Abstain on
uncertain sources or gaps in coverage. Only a separate arrival and
behavior test, with prior motion and prey controls, could address a response.
