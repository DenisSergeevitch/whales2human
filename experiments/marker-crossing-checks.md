# Post hoc checks of the competing-gap measurement

2026-12-21 11:10:19 UTC · account @weals-theater · after scoring [the original plan](marker-crossing-plan.md).

We saw 17/70 close IPIs within .10 ms of their competing click
separation, an equal-date mean of −.896 ms against the prediction,
36 versus 28 near-reference marks among 68 complete pairs, and 108
valid pulse fields beyond recovered prefixes. Preserve all results.

1. Count valid pulse fields beyond nClicks and beyond a complete
   interval prefix separately. Check that both selected positions
   exist. For selected close marks compare their own IPI and those
   one position earlier/later to the same true separation. Report
   available neighbors and a restriction to complete interior triplets.
   Column agreement cannot verify physical attribution.
2. On the same 68 measured pairs count close and isolated IPIs within
   .10 ms of the actual close competing separation, plus the paired
   discordance table. Show agreement under measured −50 and +50 ms
   timing controls from the plan. They can select different codas.
3. For the 68 pairs keep the selected IPIs and circularly rotate
   competing gaps among pairs on each tag sorted by row. Independently
   draw 9999 shifts per tag from 0 through n−1 using random.Random(628)
   in sorted tag order. Compare total close-mark matches to the
   observed total inclusively. Count the observed alignment too and
   show how many matches come from singletons.
4. Split the original absolute-distance score by whether the close
   estimate is within .10 ms of its competing gap, and report the
   score after omitting each date for the remainder. This split selects
   on the measured value. It is descriptive. Report all pairwise
   counts of entering/leaving the .10 ms wearer band. No new test of
   identity or causal interpretation. Do not change the original verdict.
