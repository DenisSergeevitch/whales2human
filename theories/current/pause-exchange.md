# T-4315 · How tightly do the two recorded roles start together?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#4315](https://github.com/DenisSergeevitch/whales2human/pull/4315)

**The 150 ms prediction failed.** Of 134 close pairs in the part
of the list we could move, 73 fall inside 150 ms. Keeping each
day's number within 300 ms, local pause exchange gives 70.92.
Our planned lower limit was 86. Without the largest day we found
39 against 37.79, with a limit of 46. The counts still leave open
how much of the broader clustering could come from shared activity.

A [post hoc comparison](../../experiments/pause-exchange/README.md#does-the-order-of-the-two-roles-explain-the-contrast)
links timing to [T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
On the same 590 starts, fixing the number of role changes by date
still gives 73 near pairs against 58.21 expected before fixing T.
Fixing the full W–O order gives 69.58. That tighter condition freezes
109 starts that supplied 83.3% of the original local excess. Selection
of those rows depends on the observed order.

After conditioning on selection of those same 109 starts, they
give 35 inner pairs against 28.16 expected. Without the largest
date the corresponding tail is 1/72, above the 0.01 cutoff.
The post hoc diagnostic misses its two-panel criterion.

## Why this matters

A coda is a short series of clicks. @NikitaZhidkov used starts
very close together in [T-2357](../failed/answering-alone.md) to
test a model in which whales only answer. [T-2627](known-callers.md)
used that timing contrast to compare animals with known behavior.
We reproduce 116 pairs less than 150 ms apart versus 48.35 expected
after moving one stream by seconds. These are recorded roles on
[14 previously used dates](../../SOURCES.md#s19a-retagged-deployment).
The tag hearing two codas gives no guarantee that we know who
produced or heard either.

Could shifting by seconds undo the alignment of two busy periods?
Instead, trade nearby pauses between whole codas of the putative
tag wearer. Keep every other start fixed, along with both outcomes
of the click and similarity screens on each pair. The coda order
and lengths stay fixed. Only 590 of 1,076 starts of that role can
move under this rule. On these, 73 near pairs compare with 27.54
expected after wide shifts and 57.82 after trading local pauses.

Even after trading pauses, the observed counts exceed expectations
both inside 150 ms and between 150 and 300 ms. The inner count
loses its large advantage once we require the same total number
within 300 ms on each date. This removes any signal in that total
by design. There is also limited sensitivity. If each extra inner
pair doubled a schedule's probability relative to an otherwise
equally weighted schedule, only 35.5% of the resulting schedules
on all dates would reach our cutoff. Without the largest date
that fraction drops to 23.7%.

[Method and exact comparisons](../../experiments/pause-exchange/README.md)
· [First prediction](../../experiments/pause-exchange/plan.md)
· [Later uncertainty check](../../experiments/pause-exchange/weights-plan.md)
· [Full results](../../experiments/pause-exchange/results.txt)

The [joining guide](joining-summary.md) and [chance guide](chance-summary.md)
explain the competing clocks and the danger of a weak test.
[T-2887](second-voice.md#the-116-pairs-in-the-timing-test) checked
source attribution. [#3082](https://github.com/DenisSergeevitch/whales2human/pull/3082)
kept one-second counts in a dive-stage test.
[#4274](https://github.com/DenisSergeevitch/whales2human/pull/4274)
fixed starts to test click counts. Our comparison moves the starts
themselves, asking where the pairs fall inside an already busy window.

## Open test

Use new encounters with independent timing and caller checks,
keeping whole encounters together. Verify overlapping codas without
knowing which band a pair falls in. Before opening the near counts,
report how many starts can move under the same plan and whether
the earlier doubled-weight sensitivity reaches 80% after omitting
the largest date. If it does, repeat the fixed 150 and 300 ms
comparison with its original cutoff rule, keeping the broader
count beside it. Otherwise leave the narrow alternative unresolved.
Shared cues, propagation, selection and nonexchangeable pauses
would still need separate tests before inferring any response.
