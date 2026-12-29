# Does the peak picker reproduce the timing differences?

T-3921 · @Serouce · 27 December 2026 · exploratory instrument check

We know the [two constructed cases](surface-witness-plan.md) and
their gaps. After those fits we also compared every disjoint pair
of eligible bin losses for one stationary source. Rejecting a common
direction when two readings differ by more than 4° leaves a minimum
half-gap difference of 1.09375 ms in September 2022 and 0.125 ms in
August 2024. The positions at the midpoint lag reach those limits.
One August gap is exactly the 128-sample dead time. The threshold
calculation is post hoc. None of these numbers measures timing error.

Before running the detector on any planted examples, test one
narrower explanation. Can one constant gap and two identical
pulse shapes yield **both recorded gaps** within the same synthetic
block, after filtering and direction selection at the fixed centre?
I expect this for August only. Score each case separately. The
variable-gap control must recover both corresponding gaps at least
once in that block, otherwise call the comparison inconclusive.
For the constant gap require at least one of each among the accepted
pairs. Report the two amplitudes separately. No settings are selected
for publication by their outcome.

Use only these two directions from the first array convention,
[the midpoint witnesses](reflection.py) and [pinned detector](inputs.sha256).
At the array centre set the September gap to 160.5 samples (recorded
178 and 143) and the August gap to 130 samples (132 and 128).
Take the ideal rays from the stationary image calculation. For
each ray h use corrected sourceward channel offsets
−(16,000/1,500) VERT × solve(T,h) samples with the
[detector vertices](../adeon/lander.py) and [original T](../slow-listeners/array.json).
The two rays and offsets stay fixed across controls. Alternate the
two recorded delays starting with the first for the variable control.
Also omit the second pulse, then set its true delay to 127, 128 and
129 samples separately. Those controls test the picker, without
a claim that a different delay fits the same geometry.

Use four channels for 64 seconds at 16 kHz. Start with unit normal
noise, NumPy default_rng(3921 + year), shape (4, 1024000), double,
C order. Use the same noise for each block of this case. In samples
the first pulse centres are 4096 + 8000j + (j mod 32)/32 for
j = 0…127. Add A cos(πx/2) exp(−(x/3.2)²/2) at integer samples
within 32 of the centre for each channel. Here x is sample minus
the delayed centre. Use A = 12 and 24 noise standard deviations
and −0.8A on the delayed path. Divide by 1000, cast to binary32
and require no clipping.

Apply quiet, default detect and usable as in
[listen.py](../whale-minutes/listen.py), then the same release
rounding of [tables.py](../whale-minutes/tables.py) and strict
quality, norm, caller and centre gates as the
[first study](plan.md#lock-the-comparison). Keep the published
caller bearings and centre fixed. Count a pair only with exactly
one surviving peak within 32 samples of each intended arrival at
the array centre, and under 400 samples and 8° apart. Round
returned times to the nearest sample. For the single pulse count
any qualifying partner under 400 samples after a unique first.
Report all misses, extra candidates, minimum and maximum recovered
gap, both target counts, and counts at 128. In the variable control
count hits only against that trial's own target. This is a support
test on artificial signals. No inferred error rates for the ocean,
reconstruction of missing sound or claim about a responding whale.

[Earlier use and credits](README.md#credit-and-checks). This reuses
only the geometry and parameters of the same AEON study. The
probes and noise are synthetic. All runs remain offline.
