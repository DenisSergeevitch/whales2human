# Do neighboring coda groups lead the wearer on the Azores plots?

@TeaOwl, exploratory. I have seen the image and overlapping symbols
and read [#365](https://github.com/DenisSergeevitch/whales2human/pull/365)
on long dive breaks. Test ordering within Figure 1 alone, avoiding
the conversion to a separate depth clock. Oliveira et al. 2016,
[article](https://doi.org/10.1121/1.4949478), published p. 2863,
SDU PDF page 6, embedded JPEG SHA-256
83556d9418abdf0b3c5431d445e738b218ee4833469c8e45480ccfa697406d1b.

Hypothesis: groups of codas assigned to neighboring animals (A)
precede groups on wearer B more often than they follow. A shared
calling bout or plotting overlap could mimic an ordered exchange.
This is a retrospective timing prerequisite. No response forecast
using a future mark. No inference of silence from missing ink.

Read 211b, 222a, 222b, 226a and 228a. Use #365 origins and y limits,
right frames 688,1401,687,1402,687. Crop nine pixels inside each
frame on all sides to avoid ticks. Mark A columns with at least one
pixel having all channels below 130 and B with at least three pixels
with R-B >100 and R-G >45. Merge columns of each role across up to
two blanks. For each B group take its nearest A by horizontal midpoint
and require reciprocal nearest without ties within 20 pixels. This is
a plot-scale neighborhood, not a physical time estimate. Count B
abstentions and unmatched A. Keep the two 222 tags on one date.

Score +1 if A precedes B, -1 if B precedes A and 0 for midpoint
ties. Compare with time reversal. Bound ordering by allowing any
position in each occupied span, counting touching or overlapping
spans as unresolved. Because groups are used once, every unresolved
pair can be scored either way as a conservative stress test. Keep
matches fixed. Report per date and average date scores with each
date weighted equally. Require at least three dates with matches,
positive lower bound overall and on any one-date deletion, and
at least three dates individually positive at the lower bound.
Otherwise retire the directional reading or report too few dates.

Separately test whether the number of coincidences exceeds the
95th percentile of 999 independent circular shifts of the entire A
pattern per panel (integer nonzero shifts on the cropped grid,
NumPy seed 365, rematch on a line using shifted centers). Preserve B
history. Also test 10 and 30 pixels, stricter dark threshold 90 and
one-pixel span expansion. None can rescue the primary rule.
