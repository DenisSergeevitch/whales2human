# Clock note for the second annotation

T-4100 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

After the [additional plan](annotation-plan.md) and **before** reading
the second annotation, I read [the T-2648 parser](../click-imprint/intervals.py).
The S429C raw-mark comparison is already known. Forty of the 47 joint
gaps in 2019 contained a raw mark in at least one of the respective
three-second windows. This note freezes the mapping for S2648R.

Use the table at uncompressed offset 527381899. Match both 2019
lists by the literal `ind` levels against the pair selected by
the clock rule. Require the displayed RC code to be equivalent
to the three original categories soc, cs and sc on those two
lists. Keep all RC intervals with finite start and positive finite
duration. Use `sfromtot` seconds through that value plus duration.
Check the spread about the median of GMTtime minus sfromtot on
each tag is at most 1 s, and the difference of those medians agrees
with the nominal paired offset within 1 s. Each interval stays on its
own tag's clock. For the common representation add exactly the same
constant to the second list as in the main analysis. Form unions of
overlapping and touching intervals before measuring intersection.
Treat a discrepancy below one microsecond as zero for overlap or
complete coverage. No alignment fitted from current outcomes.
