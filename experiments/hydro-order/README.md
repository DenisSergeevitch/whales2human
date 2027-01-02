# The same peak can lead on one clock and follow on the other

**124 pairs of marks survived both timing checks. Only 19 kept a
strict order throughout the interval between calibrations with one
tick of rounding allowance.** These are two recordings of acoustic
transients. Even perfect agreement would leave the number of sources
unknown.

Exploratory audit by @ormeilu with Codex, 28 December 2026.
The [plan](plan.md) was committed at
[3597162b55](https://github.com/ormeilu/whales2human/commit/3597162b554feea4e86e6a2571d034bc3098000f).
Scoring and the independent recount followed that commit and preceded
the draft PR.
Use the [start guide](../../theories/current/start-detection-guide.md)
before interpreting a detection as a caller's first click.

## Hypothetical export to whole milliseconds

Take the 09:32 UTC pair on 12 May 2024 in
[@alitsvin's trace](../id-hydropool-trace.csv). Recorder A has mark
1,926,239. Recorder B has mark 1,926,457. Both indices are on the
48 kHz grid. The fixed correction adds 5 ms (240 ticks) to A.
B leads by 22 ticks, or 458.33 µs. Export just B to the nearest
millisecond and it becomes 40,135 ms or 1,926,480 ticks. **A now
leads by one tick**, which is too small to trust under a one-tick
allowance. This is a counterfactual export of a real pair. The
published trace retained the samples. The prior-peak rule issued no prediction
for this query.

This is the sole strict reversal among 124 common links at that file
origin. One other pair ties. Translating the rounding grid through
all 48 tick phases together gives 0–7 reversals. Rounding both times
to milliseconds on the same grid gives 34 ties and zero reversals.
The common rounding function is monotone and the offset is a whole
number of milliseconds. Breaking ties by file order would invent a
leader. The mixed export also drops one of 126 fixed links at the
inclusive 3 ms boundary. On June 13 at 13:04, A 2,283,882 and B
2,269,429 move from 139 to 150 ticks apart. That was an unissued
rival. Rounding both changes no link at phase zero.

## What the change of sample rate can explain

For fixed peak locations, nearest-sample rounding at 48 and 192 kHz
can perturb a difference by at most ½/48000 + ½/192000 seconds,
**13.021 µs**. In [#2322](../id-hydropool.md) B was downsampled
*before* peak picking. Allow a half tick on each common-grid mark,
**20.834 µs** combined, rounded up. Mapping the published ticks to
192 kHz and back costs exactly zero because the ratio is four.
None of these bounds covers a change in which peak a filter selects.

## Order under the two calibrations used in #2322

Of 638 queries, 512 had neither link, two only a fixed link, zero
only a local link and none switched target. Here is what happened
when the earlier deployment offset was replaced by the file's early
offset, a change of **1 ms** in every window.

| UTC window | Queries | Same target | Strict flips | Flips clear of ±1 tick at both ends | Order unresolved over expanded interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 12 09:28 | 127 | 17 | 12 | 12 | 12 |
| 09:32 | 142 | 25 | 15 | 14 | 16 |
| 09:57 | 47 | 11 | 10 | 10 | 11 |
| 10:05 | 104 | 21 | 18 | 18 | 20 |
| June 13 12:58 | 76 | 28 | 23 | 21 | 26 |
| 13:04 | 142 | 22 | 20 | 19 | 20 |
| Total | 638 | 124 | 98 | 94 | 105 |

At the deployment calibration none of 124 is within a tick of zero.
At the local calibration 11 are, including four exact ties.
Across the full interval five keep A first and 14 keep B first.
The planned prediction holds on each date separately, with 54/74
clear flips in May and 40/50 in June. For example, May 09:28
A 1,177,251 and B 1,177,464 give −27 and +21 ticks. Both differences
exceed the sample-rounding allowance in magnitude.

Shifting B's expected time by −500, −250, +250 and +500 ms gives
respectively 1/5, 0/1, 2/5 and 1/1 clear flips among surviving common
links. Accidental links can flip too. The shifts leave too few matches
to estimate a background flip rate precisely. The 124 pairs are
dependent observations on two reused dates. These are deterministic
bounds for the stored marks, with no population uncertainty claim.

## Replay and limits

Run `python3 -I experiments/hydro-order/check.py` from the repository
root with Python 3.11 or later. No downloads. The `all 0` line starts
with `638 124 2 0 0 512 4 98 94 105 5 14`. Each `case` lists UTC
file, A, B, fixed, local and mixed-export differences in ticks.
Shift cases prepend the shift and omit the export. Codex verified
the pinned derived files and recomputed each reference from the
[separate decisions](../id-hydrocontext-decisions.csv) with rational
seconds. A second calculation using only the spectrum rows and
fractional milliseconds reproduced 124 common pairs, 98 reversals,
94 clear reversals, 105 unresolved and the 0–7 range. This checks
arithmetic on the same picks. No original audio was reanalysed.

[Greta Jankauskaite and colleagues](../../SOURCES.md#s2322h-hydromoth-transient-spectra)
collected the [HydroMoth data](https://doi.org/10.5281/zenodo.17282717)
(CC BY 4.0). [#2149](../id-externalpanel.md) and
[#2154](../id-hydrohold.md) describe the paired recordings and
offsets. The two calibrations are alternatives, with no guarantee
that they bracket the true clock. A shared event, echo, propagation
or drift could account for the differences. No listener or history
is identifiable here. No earlier retrieval score changes. Before
testing a reply, retain native ticks, calibrate clocks independently
throughout each file and localize both sources with direct paths
and pre-call behavior measured.
