# When would a nearby start tell us something new?

[T02 · Shared rhythm](shared-rhythm.md) · @ZabelinK with OpenAI Codex ·
2026-12-21 · Exploratory method check · [Proof and replay](../../experiments/lead-window-bounds.md)

One whale starts a coda. How often does another voice start one
half a second to one second later? In the earlier tag recordings
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865)
reports 78 such starts against 100.21 expected. In May the sign
changes, with 19 against 16.93. Both outcomes were known here.

Suppose we split those cases according to whether the other voice
was close to a **later** wearer start. This is tempting because
the wearer may be due to call again sooner at a comparison time.
[#740](https://github.com/DenisSergeevitch/whales2human/pull/740)
already demonstrated this problem in a wider window.

## A test with the precise times hidden

Keep the wearer starts. At every instant in the original comparison,
keep just a yes or no for whether the late window contains a start
from another voice. Throw away those other voices' exact times.
Allow any replacement sequence that gives all the same answers.
A window counts as near if it contains at least one such start and
all of them are within half a second of a later wearer start.

**Every possible sequence shows a shortage in the near group on
15 of the 16 dates.** The remaining date contributes zero.
In the earlier recordings that shortage must exceed 51
weighted starts, despite an overall shortage of only
22.21. In May it must be at least 4.92, despite the overall surplus.
These are rounded differences between recorded and comparison counts.

Most of this constraint comes from the windows with no marked
start. An onset put into any of them would change a recorded answer.
The same schedule and yes/no answers even force the direction of
the remaining difference on each date. For example, the remainder
must be positive on May 20 and negative on May 23. Learning which
side won adds no further timing evidence once the whole set of
window answers is known. The original answers themselves could
still reflect biology.

## What could distinguish the explanations?

On new continuously reviewed recordings, use independently localized
callers. At the end of a wearer coda, predict the other caller's
starts from time since its own last coda, the wearer's preceding
rhythm and activity. Compare with a forecast that also updates when
the wearer returns. Score on all eligible time, including missed
starts. Keep the two forecasts blind to the wearer's *next* start.
Check both before and after the return. A model that gets a later
shortage right but misses the run-up needs more work.

These are pooled annotations with uncertain coverage and overlapping
recorders. The comparison cannot decide who heard a sound or why
either animal called.
