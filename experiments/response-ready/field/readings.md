# Audit conventions after seeing titles and figures

This exploratory check follows [#300](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/failed/buzz-level.md#a-virginia-pair-with-audio-on-both-tags)
and [the VACAPES note](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8039769768).
Both the nominal 126-minute discrepancy and a roughly two-hour
start mismatch were already reported. I inspected the plots before
choosing the test. The additional check compares both ends of all
five recovered deployments and varies the plot readings.

For Figures 12–16 read the first and last *labelled* ticks and tag-on
and tag-off dashed centres in original raster pixels from the left,
zero based. Unwrap midnight. Use a straight line between labelled
ticks. Subtract the figure reading from the corresponding printed GMT
time, accounting for overnight intervals. Compare the offsets needed
at the two starts on 7 May. Vary all four horizontal readings independently
by ±4 px (more than half the apparent dashed-line width) and each
table time by ±1 min. Take every corner. This is a sensitivity test for
reading the graphic, with no bound on errors in the report itself.
Repeat with ±8 px. For Figure 16 compare only the times of day and
the indicated overnight span because the years conflict. For a second
reading use a linear fit to all bottom ticks, including unlabelled ones,
and detect the dashed lines by colour in the PDF.

For the DataCite audit count distinct DOI strings in the union of the
two title pages, the single larger title request and the contextual
query. Check case-insensitive keywords in the first title as written
in screen.py and review every contextual result. Grouping by exact
title is for navigation only. Review missing DOI strings in the
local ledger, keeping reissues together for scientific interpretation.
A keyword miss is unreviewed. A metadata miss is unresolved. The
stopping rule applies only to accessible evidence at this snapshot.
