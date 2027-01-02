# Why did the boundary guard leave no pairs?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc diagnostic.** The [primary score](plan.md) is 28, the guard
gives zero. After seeing this, I read the first 17 S1645E data lines.
Some row_id values recur across adjacent bins with the same begin and
end fields, but a positive fluke_ups entry appears only in their last
bin in those examples. A guard against spans crossing the issue time
could remove exactly the sequences that track the same observation.

Use the [same files](plan.md#material-already-seen). Within the 23 common
dates define an apparent record by (Date, row_id), *not* a whale. For
each check whether the begin, end, Ad and state fields are constant
and whether its bins are consecutive without repeats. Define terminal
as the last interval_start in that record, even if only one. Count
positive entries (>0) on terminal and earlier rows, separately in
multi-bin records. Also count last bins containing Date.time.ended.f
(inclusive of either endpoint). If any multi-bin positive precedes the
terminal bin, the strict terminal-only description fails. A tie to the
end cannot establish whether a fluke-up ended the record or how the
annotation was constructed. Do not use end time as a predictor.

Among eligible primary cue bins, report how many have at least one
record ID that also occurs in the next bin and how many pass the
boundary guard, split by positive versus zero next bins. Count next
bins with at least one positive on such a shared record. For primary
pairs, recompute the maximum with one additional constraint: no record
ID may occur in two of the selected ten-minute windows, even within a
pair. It may span a cue and its own outcome. Use binary optimization
and check by direct subset search. Keep the main acoustic supply cap.
If this reduces the maximum, nominally disjoint windows can still be
linked through records. If unchanged, they need not be so linked.

No further decision about power or behaviour. Report as a sensitivity
check and a reason to seek annotation details before scoring real clocks.
