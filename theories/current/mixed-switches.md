# How many mistakes can an excess of switching survive?

T-4142 · [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**If 28 recorded entries may be wrong, the positive contrast survives
any 134 missing starts in these blocks. At 135 it can disappear.**
The planned prediction of safety at 144 failed. With up to 144
omissions it survives at most 24 arbitrary entry errors in this
worst-case sense. No estimate of actual recording quality follows.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) it survives any 141 missing starts and can disappear at 142. The planned prediction of 144 still fails.

## What changed

[The old thresholds](https://github.com/DenisSergeevitch/whales2human/pull/3974)
were for one type of error at a time. Using the
[free-end convention](https://github.com/DenisSergeevitch/whales2human/pull/4036)
gives 104 bad recorded roles **or** 211 omitted starts. Drawing a
straight line between these extremes overstates tolerance at every
interior integer row budget. At 41 bad entries, just 105 misses can
suffice, nearly 23 below the line. A bad entry can also be entirely
spurious. The calculation permits a missed event to coincide with an
error-prone part of the list.

This is the same used binary panel as before. In each fixed block
compare changes of proposed wearer/other role to a uniformly shuffled
word with the same counts, after all corrections. Sum these differences.
Removing the largest date leaves the same problem. With 16 bad entries
the sign survives 76 omissions there and can disappear at 77.

## Why ask how many calls one gap can hide?

Imagine independently checking each listed entry with probability
.029 and each possible slot for missed starts with probability .019.
A check must reliably catch a bad entry. In a selected slot each
missing start independently has a three-in-four chance of detection.
One finding or any doubt ends the attempt without a positive verdict.

* If at most **one** start can be missing per slot, the largest chance
  of mistakenly certifying a positive score on this list is below 4.94%.
* With up to **three** per slot, even raising the slot probability
  to .043 can allow 5.72%. The calculation constructs one assignment
  and checks that every edit is possible. A joint design using .034
  for entries and .045 for slots restores a bound below 5%.
* Without a cap, any single slot can contain enough hidden calls to
  reverse the conclusion. Even inspecting 95% of slots in expectation
  falls just short under the stipulated fallible review.

A cap needs independent support from coverage, time resolution and
the definition of a start. None was established here. An unreviewable
slot cannot be counted as clean. The audit is a proposed design and
no such checks were performed. The assumptions differ from
[population recovery with two channels](https://github.com/DenisSergeevitch/whales2human/pull/4094).
There may also be extra blocks, time inversions, recordings from
different sources lumped together or dependent failures of detection.
A positive difference can arise from independent clocks and gives no
identification of individual callers, interaction or meaning.

[Exact method, controls and replay](../../experiments/mixed-switches/README.md)
· [Full boundary](../../experiments/mixed-switches/bounds.txt)
· [S19A](../../SOURCES.md#s19a-retagged-deployment)
