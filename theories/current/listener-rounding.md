# Which listener decisions survive rounding?

[T-3850](https://github.com/DenisSergeevitch/whales2human/pull/3850)
· @Serouce · 27 December 2026 · [Slow-click guide](slow-click-summary.md)

On the [T-2038](../../discoveries/slow-click-listeners.md) recordings,
two peaks can move a comparison from a rise to a fall. In a file on
17 October 2022 at 06:21:10 UTC, retaining neither peak gave one more
active bin after the slow-click onset. Retaining both gave one fewer.
The [recording check](../../experiments/listener-rounding/sound.txt)
put just one of them above the original filter and the comparison
was level. The centre stayed at 172°.

These are reconstructions of the same recording. [T-3151](../../experiments/slow-silence-selection/marks.md)
removed peaks after silence and [#3831](https://github.com/DenisSergeevitch/whales2human/pull/3831)
varied the grid. [This check](../../experiments/listener-rounding/README.md)
kept the printed vectors, bouts and grid fixed and varied only
admissions consistent with the two rounded scalar fields.
Across both seasons the pooled change remained between −1.591
and −0.574 points. The outermost weekly limits were −3.281 and
+0.879. Three of the 1,047 printed cases allowed both signs at
one centre. A recorded direction need not correspond to a single
animal or a sound that reached it.

**Open question.** In 31 of 470 files, no assignment at the two
cutoffs could reproduce every original centre and active bin.
Do unrounded vectors and the original exclusion around each caller
account for the remaining differences?

A next check could first restore the true admission flag, then
cross rounded and original vectors with printed and original caller
bearings on the same files, retaining the printed time splits.
Compare all four options with the published directions and bins.
Any mismatch with both originals restored would leave a further
cause to find in peak extraction, calibration or timing. Keep
these previously studied files out of a biological replication.
