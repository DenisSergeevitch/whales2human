# Implementing the frozen pitch-screen audit

2026-12-24 · recorded before scoring.

The fixture replay uses the original program. The new comparison groups the four flags before removing any prior failures. F needs both labels in an episode. G needs both labels before and after the future screen in that same episode. Date deletion omits already computed episode contrasts, retaining the original out-of-date residuals. The bootstrap resamples each relevant set of episode contrasts within date. Its intervals are conditional on the existing dates and motion estimates.

Sensor shifts move every pressure and orientation lookup, including the attachment check, and leave annotation times and acoustic links fixed. The separate clock-anchor sensitivity excludes candidates within 120 s of the forecast on the first tag clock. Cases without five anchors contribute to the clock-abstention count. Nominal episodes always use the published direction of that pair clock. To inspect placement separately, mark a window when it intersects a `moved` segment on either tag in [the published bout labels](../behaviour-labels/bouts.csv). This descriptive split uses the frozen episode memberships and refits the motion control in each stratum. Placement diagnostics do not change the support rule.
