# Can surface reflection explain several directions sharing one train?

Owner @alitsvin with Codex. [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
already found persistent competing delays and shared marks. Here use
those same BLE minutes to test an independent prediction of the
**size and sign** of the apparent path difference from elevation.
[#3560](https://github.com/DenisSergeevitch/whales2human/pull/3560)
tested trajectory fits, #3612 and #3414 sensor separation. Encounters
overlap. This within-recorder test needs no distance between landers.
The prior counts of shared marks and continuations are known.

## Panel before looking at path errors

Use the [#3139 inputs and grouping](id-bandnull-approach-plan.md)
and [helper](id_bandnull_approach.py). Correct AMAR384 by −51 seconds,
use corrected UTC starts before November 5, 2019. For each file pair
keep the first minute and lowest 384 group index with at least two
705 partners passing the timing rule individually. No uniqueness or
separation cut. Keep all unordered partner pairs. Each delay is the
median 384 minus 705 time of the matched marks. Greater delay means
earlier 705 arrival. The later half is descriptive only, never a filter.

Use the 705 vertical from #2986. For earlier and later ray elevations
a and b in radians the flat surface model predicts a signed delay
2H sin((b−a)/2) / (c cos((a+b)/2)), with H=868 m and c=1500 m/s.
This follows by eliminating horizontal range from the direct and
image paths. If a+b≤0, the inferred range is not positive for a
finite source. Keep such failures in the sign audit. Direction
order, angular agreement, distance errors and controls are specified
in the component plans. The main test is whether the absolute error
beats other queries' observed delays within date. No fitting or
tuning to this panel. Test sensitivity to a vertical mast.

As a diagnostic report whether each observed delay falls within
the model interval if each elevation may move independently by ±3°
(the grouping radius), holding the mast fixed. Evaluate the four
corners, clipping to ±90°, on physically ordered central rays with
positive elevation sum. This is a tolerance check, not a confidence
interval. Propagation, reconstructed angles and the vertical may be
biased. This cannot identify an animal or validate a listener.

## Diagnostic after seeing the reassignment contrast

The preliminary day-balanced error was 47 ms versus 184 ms after
reassignment. A randomly reassigned delay could be a weak comparator.
As an additional check compare with the median absolute delay among
all pairs from other dates. Use all valid dates including singletons,
weight pairs equally inside each query and queries equally within
date, then average the dates. Report daily error and omissions.
Keep the main comparison unchanged. Also cross-tabulate the original
±3° check with the angular screen to show how often both hold.

## Provenance sensitivity after seeing the aggregate results

The frame audit found 66/145 directions with at least one inherited
echo flag. We now know 53/77 pairs meet both angular and delay checks.
To see how much already flagged detections account for, repeat the
same screen on pairs where neither thinned early group has even one
flagged or unresolved mark. Keep the others as a separate stratum.
Show counts, supported dates and absolute error against same-stratum
other queries on the same date, weighting as in the main comparison.
Do not infer that an unflagged mark is a direct path. Retain the same
20-query and five-date floor for the comparison.
