# Post-score checks, 26 December 2026

The [primary screen](plan.md) at
[`c7f482ff`](https://github.com/Waland2/whales2human/commit/c7f482ff217b3283d2d3474ce377621e7f15b11c)
found a candidate in both folders at **one** of the simultaneous hours
under the noon reading and none under midnight. I have seen both Oct 14
13:00 panel pairs. Their energy traces look very similar despite the
different numbers of extractions. Their common strongest printed label
is 3.8646 ms. Folder 3 shows five red dots but only four numeric values.
The archive has 73 screened 2005 clocks in at least one view, ten in
every available view and four with agreement across both folders. The
printed 341 eligible energy labels in folder 3 exceed the 183 IPIs in
the paper. These are reasons for the checks below, **not a new screen
for whale identity**.

1. Are two nominal views consistent with replotting the same energy
   trace? Use every 2005 time with a standard-sized plot in folders 2
   and 3, excluding the extra September wide rendering. The first plot's
   time vs energy interior is x [157,966), y [91,360). Identify pure
   red as R−G = 255, pure blue as B−G = 255. Mask every pixel occupied
   by blue in either image. Require at least one shared visible red pixel
   and zero discrepancies in visible red occupancy over the whole
   interior. Report shared reds and discrepancies on the Oct 14 example
   and counts for all paired times. Roll folder 3 circularly by ±27
   horizontal pixels (10 s on a 300 s axis) before comparing as decoys,
   preserving the complete set of its colors. Also tabulate outside the
   heaviest date by paired times (earliest if tied). Report axis legend
   agreement separately. No physical channel assignment follows.
2. Count red centers in the Oct 14 13:00 cepstrum panels. In x [150,973),
   y [84,367), find all centers of completely red 5-by-5 squares.
   Group consecutive x columns, take midpoint of the outer centers
   and check against x = 156 + (IPI−2) × 810/8. Allow ±2 pixels
   for grid occlusion and rendering. Count missing or extra positions,
   never infer a numeric label from a surplus dot.
3. Does the paper chart cover these two delays, or only part of the
   numeric list? Preserve display order and give Fig. 7 coverage per
   printed position among labels eligible under the 50-count rule in
   2005. Repeat within multi-label views. Flag each visible value's
   coverage at zero shift in the index. For the four two-folder cases
   check whether any complete agreeing pair has coverage for both
   labels in both views by the original pixel rule. No re-fitting of
   the chart, digit order, tolerance or delay screen.
4. Check the extra clock information from the logs by month across
   both folders. Count names parsed from Loading but not Loaded,
   from Loaded but in neither folder and from plots in either folder
   without an exact Loaded key. Track each source name in the output.
   The separate reader has already reported aggregate missing keys.
   Give bounds from the union of starts, never filling missing clicks
   with zeros. Keep the ambiguity about the 2015 selection.
