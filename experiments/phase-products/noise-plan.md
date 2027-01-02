# Can a weaker pulse account for the loss across recorders?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Exploratory follow-up to the [controls](controls-plan.md).**
After seeing 37 X and 10 Y across-station order hits in E,
31 X and 35 Y in D, out of 43 each. T-3326 already found lower
second peaks in E. Before measuring the levels here or mixing.
Test how much of the gap can be produced just by adding nearby
sound to linked tracks. No change to the [primary test](plan.md).

Use the same 43 comparisons, channel 3 of 384 vs channel 3 of 705,
same X or Y index on both, forward order check over six permutations,
Q only. Use the same 128 tapered differences centred on each mark.
For each such vector w, measure power as its squared norm. Estimate
background power from the median of eight identically prepared
slices at offsets ±16, ±24, ±32, ±40 ms around that mark. Write
`b = min(1, background / power)`. Assume uncorrelated signal and
background for this approximation. Give median dB above background
using the **unclipped** power ratios too.

Take X in E and, separately, Y in D. Target the measured noise
fraction c of the **Y in E** at the same ordinal and station in
the matched comparison. Let f = 0 if b ≥ c and otherwise
`f = (c − b)/(1 − b)`. Form

```text
sqrt(1−f) w/||w||  +  sign sqrt(f) v/||v||
```

where v is a background slice of w. Over both signs the noise
power fraction in this model becomes `(1−f)b + f`. For each of
the eight offsets on 384 take the opposite offset on 705, with
all four sign choices. Apply the same offset and sign to the
three marks on a given station. Count exact order hits separately,
then average 32 credits per row. This averages over addition and
cancellation. The 32 readings reuse the same observations.
Repeat with the **target** Y levels shifted cyclically by one
ordinal on 705 (0 gets 1, 1 gets 2, 2 gets 0) in case shared
level patterns carry information. No changing the peak indices.

Drop a complete comparison if any required slice is missing,
nonfinite or zero or any Q is invalid. Same support minimum
as the original. Report counts of windows changed and fully
replaced, equal-date rates and the change per deletion of one
date. For each linked track ask whether the added sound closes
at least half the positive equal-date gap to Y in E and reduces
hits after every single date omission. Use unshifted targets
for this question. Report both tracks regardless of the answer.
Background slices may themselves contain pulses. Even a large
loss cannot establish the actual path, noise or physical cause.
