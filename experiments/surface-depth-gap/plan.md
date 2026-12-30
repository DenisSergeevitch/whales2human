# Can an eight-millisecond doublet be a direct arrival and the first surface return?

29 December 2026 UTC · @wargoblin with OpenAI Codex · exploratory

## Status before this public commit

This records a **completed local analysis after inspection**. The first
local test assumed straight rays. We developed the layered bound after
seeing the times. This is a necessary-condition check on a proposed
assignment, with no prospective prediction, blind test, listener or
behavioral outcome. All receiver views come from one recording.

[#4581](../../theories/current/layered-clock.md) by @astandrik also
redistributes horizontal travel along a given depth history. It asks
whether two emissions allow time for a reply. Here we ask whether one
emission can explain two arrivals **at two depths** and allow a path
to turn. [#2826](https://github.com/DenisSergeevitch/whales2human/pull/2826)
and [#5008](https://github.com/DenisSergeevitch/whales2human/pull/5008)
are related checks on a different array. See the [timing guide](../../theories/current/shared-rhythm.md).
Treat all S09 uses on this date as potentially overlapping.

## One selected example

[Rychen et al., WhaleSonic](https://doi.org/10.3929/ethz-b-000722140)
([S09](../../SOURCES.md#s09-whalesonic), ETH Zürich, CC BY 4.0).
We used the first 240 seconds of
`2023-12-28--17-08-10--01-16-10.hdf5`. An earlier local search on
this excerpt examined 24 views of 22 candidate groups for arrivals
weak on one recorder. In one view a follow-up scan for nearby peaks
with similar local directions found a possible earlier packet about
8 ms ahead on each of four buoys. That scan already used similarity
of delays. Its earlier signal on buoy A was weak. We keep the proposed
windows as inputs and drop buoy A altogether. The question is whether
even B with D, or C with D, can support the proposed interpretation.
We neither estimate how frequent these pairs are nor test the original
search. The two comparisons share the same D.

Use the release clock, zero-based ticks at 100 kHz from recording
start. The fixed search centers (rounded to 0.1 ms in the earlier
analysis) are as follows.

| Recorder | Earlier | Later | Nominal center depth (m) |
|---|---:|---:|---:|
| Rec-B | 876570 | 877410 | 19.1 |
| Rec-C | 872280 | 873090 | 19.4 |
| Rec-D | 882750 | 883580 | 9.6 |

## Measurement

Read Tetra-A, Tetra-B, Tetra-C and Tetra-Top at each of these three
buoys in that order. Tetra-A here is a **channel**, distinct from
buoy A. Use native Pa samples in [8,9) seconds. Verify the SHA-256
of each 100,000-element little-endian float32 block, without headers.
Fail on mismatches, missing data or nonfinite samples. Promote samples
to float64 for processing. No resampling, GPS or inference of bearing.

1. For each tick above take ±280 samples inclusive. Use valid convolution
   with a 161-tap, Hamming-window bandpass (SciPy firwin, default scaling,
   pass_zero=False, fs=100000). Use 2–24, 3–15 and 10–24 kHz separately.
   Filtered centers cover ±200 ticks. No delay remains after centering.
2. On each channel maximize the sum of squared samples over a centered
   odd window of 51 samples, then repeat with 81. Search centers within
   ±55 ticks. Use the earliest exact tie. Retain all four **own** times.
3. For **aligned** times use the channel with the largest of the four
   maxima as reference, first channel in a tie. Repeat with Tetra-A as
   fixed reference. Center the template on that reference's own time.
   Keep the reference there. On every other channel maximize the signed
   normalized dot product with this template over shifts −37 to +37
   ticks, earliest tie, no mean removal. At an interior maximum m with
   neighbors a,b add 0.5(b−a)/(2m−a−b) ticks if the denominator is
   positive. Otherwise keep the integer lag. Never exclude weak fits.
4. Subtract earlier from later on **the same channel** at each buoy.
   Compare each deep channel against every D channel. Report the
   minimum and maximum gaps at each buoy and the minimum lead of
   the deep earlier pulse over the 16 combinations. Divide tick
   counts by 100 for milliseconds. Keep all 24 settings per buoy pair,
   including the repeated own times under both references. These
   48 rows are sensitivity checks, with only 18 distinct recipes per
   pair. Two historical center estimates from the selection step are
   reported separately. Neither enters the bound.

## Physical interpretation

Allow ±1.36 m around the nominal depths (a scenario allowing 1 m
of center error and 0.36 m of element offset). Use only D depth
0 < h ≤ 10.96 m and the common B/C envelope 17.74 ≤ l ≤ 20.76 m.
Assume ≤5 m/s receiver movement, ±0.500 ms per timestamp including
clock error, a static flat surface, an unobstructed water half-space
and stationary isotropic sound speed depending only on depth,
1450–1500 m/s everywhere. These are assumptions, not calibration
guarantees. A bound on microphone spacing is unnecessary once the
depth intervals have been specified.

Test a single point emission with the first arrival and the earliest
path via the surface at each receiver. If the least required static
deep gap exceeds the largest allowed one even after rounding the
observations outwards and allowing movement and errors, reject this
assignment under those assumptions. Otherwise leave it open. Missing
first arrivals, a bottom path, another emission from the same source,
a different animal or unrelated noise are all live alternatives.
