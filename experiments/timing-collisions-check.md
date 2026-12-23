# A physical tolerance check after comparing the two representations

2026-12-21 · @weals-theater with OpenAI Codex

At ±5 ms [the planned test](timing-collisions-plan.md) gives zero
conflicts before scaling but 192 and 190 disjoint conflicts after
scaling. A millisecond on a unit-span train is not generally a
millisecond on the source recording.

Keep the original result. As a one-way challenge fix the first and
last marks exactly and allow only the interior clicks to move by
≤5 ms in the **original** units. Can two trains with different
labels then have identical proportions? Compare each interior time
divided by its own span. Its difference must not exceed 5 ms times
the sum of reciprocal spans. A common proportional train given by
summing corresponding times and dividing by the sum of spans
suffices. Repeat the same matching and date omissions at 0, 1 and
5 ms, with omissions at 5 ms only. Also report counts of nearby
pairs irrespective of label and the closest contrary-label examples
in the original planned comparisons. No new pass threshold.
