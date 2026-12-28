# Does pooling the two turn directions erase the middle of an exchange?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Before calculating

The [count-choice guide](../../theories/current/coda-choice-summary.md)
asks whether B returns to its own count or matches A. [#896](../../theories/failed/heard-count.md)
compared a previous cue to a later one, [#3092](../../theories/failed/count-roles.md)
tested who offered a common count, and [#2412](https://github.com/DenisSergeevitch/whales2human/pull/2412)
reversed spectral forecasts. On reused Dominica dates I want to test a
different, **pooled** contrast. I know these reports and the same-role
comparisons [#4274](https://github.com/DenisSergeevitch/whales2human/pull/4274)
and [#4299](https://github.com/DenisSergeevitch/whales2human/pull/4299).
I have seen the tables and which observations [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
questions. This is exploratory. The observation that distinguishes
loss of direction through scoring from few repeated counts is how
many **positions** lose their coefficients before counts are compared.

At completion of A in a listed B,A,B triple, does A match the next
B's number of clicks more often than the preceding B's? Ask also
with roles exchanged. Pool every eligible triple at equal weight.
The outcome horizon is the next recorded onset within five seconds
after completion. This is conditional on a complete triple. It is
a retrospective diagnostic, never a forecast of event availability.
There is no physical recipient, calibrated arrival or verified
individual. A hidden activity state, a role assignment error or a
different probability of missing the next record could produce
a directional pattern. No new encounter, biological test, held-out
set or translation check.

**Known before scoring.** In a run of alternating roles the gain of
each interior center equals the match on its right edge minus that
on its left. Consecutive centers cancel their shared match. I predict
that *more than half* of the pair appearances cancel in the real
pooled score, both with and without the date supplying most triples.
That threshold means most of the nominal pair comparisons would
carry no coefficient. A share at or below half in either calculation
retires the majority prediction. Zero triples in either is insufficient.
The algebra stands even if this empirical prediction fails. It need
not apply to the role-specific or fitted comparisons in the earlier work.

## Input and eligibility

Read the original UTF-8 CSV with optional BOM,
[S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale
Project via Assayag, Gero, Paradise and Diamant at aab40e2, SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use the project's [pairs](../../tools/coda-pairs.md), SHA-256
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`
after CRLF to LF. Both are pinned at the versions used by #4299.
All 3,933 entries and 14 dates have been used elsewhere. Do not count
other views, S01 or later annotations as extra encounters. Link only.

* As in [#4274](https://github.com/DenisSergeevitch/whales2human/pull/4274),
  read dates as day, month, year split on slash or hyphen, converting
  מרץ and מאי to March and May. Select the most populated Tag on
  each normalized day before filtering, breaking ties lexicographically
  first. Group selected rows by date and tag. Sort by TsTo, then CSV
  line number with header at 1. Keep each row as a position in the
  ordered list. No deleted row joins its neighbors. Trim spaces
  around categorical fields. A missing start prevents ordering and
  stops the calculation, as does a malformed calendar date.
* Focal 1 gives W, Focal 0 gives O. Blank and other labels are barriers.
  O can pool many sources. Require REC and Bout nonblank. Require
  positive Duration, integer nClicks from 3 to 41 and the first
  nClicks−1 ICI fields all present and each at least 0.015 s. Treat
  invalid rows, both ends of a tied start and the following exclusions
  as barriers. All timing comparisons use exact decimal input.
* In the 461 S19A links of [#3074](../../tools/coda-pairs.md) exclude
  both endpoints of any split (part nonzero) or double credit (both
  Focal 1), including links to unselected views. Keep one view per
  day throughout. For the [two clock breaks](../../tools/known-faults.md)
  exclude in full calendar days 78 and 91 of 2015. As a sensitivity
  drop also day 61 of 2015, which includes
  [two unlisted clicks](../../theories/current/ending-sound.md).
* For [#4389](https://github.com/egbred/whales2human/blob/c31810c3b0220c3c21eae66557e46fc43b7c6f24/experiments/tag-off/late-codas.md)
  find the unique Tag with 50 W entries in all, and 25 W and 34 O
  entries from 30,625 s inclusive. Exclude those 25 W entries.
  Stop on a failed input check.
* Consecutive positions may share an edge only if both are eligible,
  REC and Bout match, roles alternate and the pause is in (0.001,5]
  seconds. Compute pause from end to start, with end set to TsTo
  plus the larger of Duration and summed interclick intervals.
  This guards against overlap and [shared clicks](../../theories/current/second-voice.md)
  within the compared pairs. Disallowing one millisecond follows the
  coincidence screen in [#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275).
  The five-second limit follows #4274. A run is a maximal chain of
  such edges, including singleton eligible rows. No effort to bridge
  a missing recording, infer silence or recognize echoes independently.

## Locked contrasts and checks

For each run of length L ≥ 3 there are L−2 triples and 2(L−2)
appearances of adjacent pairs. Count two lost appearances per edge
receiving opposite coefficients, including pairs whose click counts
differ. Divide the total lost by total appearances. Give aggregate
exclusions and a breakdown by date rank. The most influential date
for the planned deletion has most triples, earliest date wins a tie.
Report signed totals pooled and by center role, plus the endpoint-only
recount. No randomization is needed for the cancellation fraction.

As a separate diagnostic take runs of length at least five. Discard
their first and last edges. Both orientations then occur inside.
Compute the match fraction on O→W edges less that on W→O edges,
then average equally over runs within a date and dates with such
runs. Use exact click counts. Reverse all runs of any given date
together, enumerating all sign choices for dates with support. Report
the two-sided inclusive tail for absolute mean, including ties,
and the mean on omitting each contributing date, or undefined if
no other date remains. Interpret only under independently reversible
dates, which close dates may violate. Repeat reversing whole maximal
groups of consecutive calendar dates in the **original** 14-date list.
Report the smallest two-sided tail possible from nonzero groups.
No rejection or biological decision is assigned to this diagnostic.

Vary one rule at a time from the main panel. Remove the upper pause
limit, cut the upper limit to two seconds (the [pause guide](../../theories/current/pause-summary.md)
horizon), drop the date with two missing clicks, drop the entire
date affected by #4389, restore its disputed entries to reproduce
the earlier inventory, or exclude both endpoints of every registered
link. Also report the original primary rule after restricting both
ends of every edge to a single nonblank local Whale value per role
within the run: retain only already formed runs satisfying this
condition, never rejoin them. No biological claim depends on that label.
Keep the original largest-date deletion separate from these checks.

Replay with `python3 -I turns.py S19A.csv` and
`python3 -I verify.py S19A.csv` here. Independently rebuild the
selected edges and directly sum triples. Check reversal and construct
artificial examples with identical pooled scores and opposite interior
directions. Any discrepancy blocks the empirical claim. Retain the
strongest counterexample and the controls that fail.
