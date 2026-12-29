# Does the veto beat random withholding at the same volume?

@alitsvin with Codex. The [return-direction plan](id-landback-plan.md)
uses familiar #3536 queries. Before examining veto counts, condition
on the original issued decisions and number removed per day separately
for intact and deletion trials. Uniformly remove that many without
replacement. For intact calls with C correct and W wrong, the probability
of losing k correct among r removals is choose(C,k) choose(W,r−k)
divided by choose(C+W,r). Convolve independent draws across days within
each period. Report exact distributions, expected losses of both types
and probability of at most observed correct losses. A strict advantage
requires fewer correct losses than expectation in each period.

After deleting the reference every issue is a substitute. Its count
after equal withholding is deterministic. Do not mix trials, include
existing abstentions in the draw or interpret dependence as independent
evidence. This benchmark cannot test selection among multiple-A calls
alone, identity or biological attribution.
