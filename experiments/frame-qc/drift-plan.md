# Additional processing check after inspecting early data only

Local, 21 December 2026. The primary rule in [plan.md](plan.md) is unchanged.
An initial execution stopped on the shape required by SciPy from_euler.
Reshaping to one column fixed it. No decisions were changed. The separate
implementation reported early primary counts during coding. The main early run
agreed (621/645 stable 20° step hits, 24/1448 sharp alerts vs 1408/1448,
0/55 reversal alerts). Slow changes stood out in the early inventory.
Five files had >0.5° map variation within screened tiles, no 1° plateau
transition. The later data have only been inventoried for names, fields,
rates and dimensions. This follow-up is exploratory on early files.

On both panels, independently fit a proper orthogonal map C by SVD to
each second's first sample of the two normalized vector pairs, checking
both residuals and the angular agreement with the triad construction.
As for the primary map check, use the full post-cut file, even near surface.
Enumerate uninterrupted runs of ≥10 consecutive valid one-second changes
strictly over 0.01° (above numerical noise), breaking at invalid pairs.
Report start and end, net angle, summed path, peak and maximum displacement
within each run. No bridging. These are changing conversions, never slip labels.
Count files with excursion >1° from first valid sample on each panel too.

To quantify a practical sensitivity, partition into the same 40 s tiles
and use all valid, continuously submerged (≥10 m) tiles *before* the map
stability restriction. At seconds 0, 10, 20, 30 and 39 of each tile compare
the tag and converted triad frames for 10 s pairs (0→10, 10→20, 20→30)
and 0→39 separately. At fixed conversion, rotation magnitude is unchanged.
With a varying map, |body angle − tag angle| cannot exceed map angle by
the triangle inequality. Check the bound to 1e−4°. Count shifts of ≥1°
in measured rotation and show the largest. This compares full sensor
frames, not the published heading or a biological turn. Report absolute
effects alongside the constant-map control. This diagnostic never feeds
the tag-only score. The directional expectation on later recordings
is at least one long gradual change with no sharp plateau at that location.
An absence will be reported. No refitting or pooling to rescue this.
