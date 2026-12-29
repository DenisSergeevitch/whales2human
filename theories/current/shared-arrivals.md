# T-4441 · Which other voice made that call?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [PR](https://github.com/DenisSergeevitch/whales2human/pull/4441)
· [Test and replay](../../experiments/shared-arrivals/README.md)
· [Proof](../../experiments/shared-arrivals/proof.md)

**An excess of speaker changes can change sign without changing
either recorder's wearer labels, its clock or the set of calls.**
On two reused [S19A](../../SOURCES.md#s19a-retagged-deployment) dates,
a single third source gives 2.47 fewer changes than a random order
of the same calls in one minimum-edit fit. Two unnamed sources
alternating through the unassigned stretches give 21.89 more.
The random reference is recomputed for each reconstruction.

### What two recorders can check

[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks when a path changes source more than expected by chance.
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
shows how the mechanism of missing calls matters for that inference.
Here we require adjacent shared calls and hold their matches fixed.
This differs from relaxing those matches in
[#4418](https://github.com/DenisSergeevitch/whales2human/pull/4418).
The rule uses [relative arrival](cross-view-callers.md) across the
two tags with one time conversion per date.

If both tags are attached and a wearer's call arrives at its own
tag first or at a tie, timing can contradict some wearer assignments.
In 269 shared calls both tags claim their own wearer 45 times.
Allowing ±0.5 ms per start and a relative rate within 20 parts per
million of one requires at least 56 bit corrections, while ±2 ms
requires only 45. Even with the tighter rule, all minimum-edit fits
together permit from 38.89 fewer to 31.75 more changes than random
order. Allowing one extra unlisted call per path expands those
extremes to 71.48 fewer and 63.72 more.

### What the clocks leave open

Neither tag naming its wearer is compatible with several outside
voices. A better time conversion alone cannot identify them under
this model. Opening clicks, echo paths, label errors or attachment
can also invalidate the timing rule. This is a finite sensitivity
test on selected, reused records. No listener or response is verified.

An independent marker distinguishing repeated outside callers, with
known timing and coverage, would test whether a small number of those
labels fixes the sign. Keep all versions of an encounter together
before judging transfer to fresh dates.
