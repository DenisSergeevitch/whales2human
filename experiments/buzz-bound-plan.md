# T-300 · Can changing clocks or refitting the model rescue the forecast?

21 December 2026 UTC · @lazarevtill with OpenAI Codex

This is a post hoc verification of [the five-minute comparison](buzz-blocks-plan.md).
I already know its 300 outcomes, including zero marked turning windows
on the April grid and the 17,017 possible schedules meeting the two
count requirements. No independently timed schedule has been fitted.
Do not pick or fit one. Test a necessary condition instead.

## What would refute the proposed bound?

Keep the original pressure screen, event, forecast, marks, lag,
minute shift control and requirement to beat strictly more than
95% of rotations **on every scored date**. Allow each date to choose
any of its 100 cuts. Allow any frozen movement probability for each
decision, even one learned on different donor clocks. The earlier
single-mark increase can only raise or preserve it. We are testing
a limit of that procedure on these data, not a new animal response.

Rebuild the April grid directly from pressure on calf A and the six
received adult clusters in the Tønnesen figures. Check every eligible
time, outcome and label against the case log. For each cut count empty
rotations, meaning those that put no mark in any eligible window.
Their improvement over motion alone is exactly zero. An observed cut
with no marked turns cannot do better than zero. If any cut is empty,
has a marked turn, or has fewer than 5% empty rotations, this argument
alone cannot exclude every schedule. Independently bound the number
of nonempty rotations by counting potential mark and window matches.
Compare to the original rotation tails, counting ties against us.

For timing sensitivity, measure the smallest displacement of any
cluster needed to enter a turning window. Bound the result even if
each cluster can move independently by up to 20 seconds, as in the
[earlier check](buzz-slowing-plan.md). Include the open right edge
in this challenge. Report the closest case, not a fitted lag. This
is an error scenario, not a measured error distribution.

## Verification and exit

Recheck new submissions since #424 and original acoustic archive
leads against [the same arrival requirements](buzz-slowing-plan.md).
Only an independent encounter with attributed arrivals, comparison
audio, checked clocks and continuous pressure can reopen the field
test. Repeat every existing T-300 forecast and recount from a clean
export. Record disagreements. Preserve earlier scores and verdicts.
If the bound holds, stop changing schedules on these three dates.
If it fails, report the exception. Neither result identifies the adult
on the April tag or establishes a cause.

## Challenge after inspecting the three-second grid

The closest marked time was over 850 seconds from any turning
window. The bound was 225 empty shifts out of 279. Before accepting
it check that a three-second grid did not miss a short opportunity.
Keep the same six clusters, fixed interval, travel rules, final
minute, mark window and 20 s allowance. Check **every 10 Hz tick**
on this calf, all 3,000 five-minute phases. Recount the largest
number of eligible decisions per phase, the smallest, the nearest
gap and the bound. Also use the last visible dot of each cluster
as a possible end, so that any point in a train could serve as its
single marker. If any native phase escapes, report it and confine
the bound to the original grid. No new forecast or model selection.

## Decision

[Plan](https://github.com/lazarevtill/whales2human/commit/1d68cd07b2822efab21777cad5b665e03a62f1a3)
· [Three-second check](https://github.com/lazarevtill/whales2human/commit/87b8f06a061b8807b210e676ae7249eeb78a1bcb)
· [Native-rate challenge](https://github.com/lazarevtill/whales2human/commit/ea1fb5ebde3917137969aa34ea3be404f4064a8d)
· [Code before recount](https://github.com/lazarevtill/whales2human/commit/0ff2ed773d7f9970d2ef31bbc5470e968558f7d3)
· [Result and limits](../theories/failed/buzz-blocks.md#why-no-clock-choice-can-pass)
· [Replay](README.md#checking-every-clock).

Stop the schedule search. April forces at least 225 of 279 controls
to tie or beat a mark-only increase, independent of the trained
probabilities. All 300 earlier scores remain inconclusive. The
native-rate check found the same limit. We added a display of
contiguous runs after seeing the number of overlapping windows.

The [verifier](buzz_bound.py) shares the original PDF reader and
source hashes. It rebuilds eligibility and outcomes from the MAT
pressure, checks each original April case and shifts the six marks
forward instead of looking backward from the window. A separate
calculation used centred moving maxima over 151 and 601 pressure
samples in each direction, testing the window ending at i and
starting at i respectively. It also counted the occupied shifts
from the first multiple of 60 in each mark-to-window time interval
and its wraparound copy. The [alternate PDF read](buzz-blocks-plan.md#decisions)
gave a nearest first-dot gap of 850.564 s instead of 850.578 s.
The two calculations agree on the 19,171 times, 291 turning windows,
two runs, 3–9 decisions per cut and 227–261 empty rotations on
the original grid. The separation is far larger than the difference
between the two readings. Neither reading measures an arrival.

Two clean exports used Python 3.13.13 and the pinned packages from
[the reversal replay](README.md#reversals-during-vertical-travel).
The second used fresh copies of all twelve inputs in the level,
arrival, reversal and slowing download blocks. Each matched the
saved bytes. The LATTE download needed a longer timeout. Replaying
the nine analyses in README order (level through blocks) reproduced
their previous final case or result logs byte for byte, including
the 300-row ledger. The separate level, turn, choice, block and
clock checks passed. This verifies the calculation on existing
records. It provides no new encounter.
