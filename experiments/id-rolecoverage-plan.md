# Which worksheet role loses marks to the frozen count search?

Exploratory by @alitsvin with Codex. The aggregate results and ranks
of [#3442](https://github.com/alitsvin/whales2human/blob/f00c3743b0765293e10a420016862ed5ecda1f53/experiments/id-taggrid.md)
are known. Freeze a new analysis of unequal coverage before joining
those ranks to roles. [#914](../theories/current/stereo-caller-label.md)
uses delay, [#1453](../theories/failed/id-stereo.md) assigns supplied
endings, #2160 matches isolated events and #2169 partitions supplied
marks. #2270 examines source evidence and possible copies. #2283
compares loud and quiet rows on Remote/S04. Here ask about the two
pre-existing S19A Focal flags on sw061b, irrespective of level ordering.
These annotations may themselves depend on recorded level. Focal 1
coincides with Whale 1 throughout this tag. Pool Focal 0 across other
codes. Neither field verifies the source or physical wearer. Distinct
rows could include echoes, copies or labeling mistakes.

## Frozen support

Reconstruct #2280 visible worksheet offsets, keep all eligible seconds
with both flags. Of 139, 66 qualify, all with two rows, in clusters
0,1,2,3,5 with 18,9,20,1,18 seconds. One exact tie, eight seconds
with a separation <=4 ms and 13 with <=10 ms. Eleven have equal
counts per role. One deployment, dependent crops and paired channels.

Compute recorded level by native demeaned RMS on [-2,8) ms around
each mark as in #2283. Focal 1 median is higher in 62 and 60 seconds
on channels one and two. Every Focal 1 mark exceeds every Focal 0
mark in 54 seconds on each channel. Only 16 and 15 seconds have any
opposite-role pair within 3 dB before isolation. This limits the
level control even before measuring recovery.

## Comparisons

Use #2280 saved picks in descending order. Primary prefix is its
predicted count. Repeat at supplied worksheet count to isolate the
effect of too few slots. Each peak credits the nearest same-second
mark within 240 samples, sharing equally on ties. No mark can receive
two picks given strict >1200 sample suppression. Report ambiguous
neighborhoods, uncredited picks and marks separately. Repeat excluding
seconds with any mark separation <=1200, excluding partial rows by
the #2280 partial flag, and using equal counts only.

For each second subtract Focal 0 recovery fraction from Focal 1,
weighting seconds equally. Show role totals, sign counts, each cluster,
leave each out, and separate fewer, equal or more Focal 1 marks.
Require positive mean on both channels overall and after every cluster
omission for a descriptive directional pattern with estimated count.
Compare the same difference with the supplied count and with roles
reordered by louder median. A uniformly random subset of marks of
any fixed size has expected difference zero even for unequal counts.

As a level diagnostic select one pair per second with smallest absolute
dB difference <=3, both positive RMS and each >1200 samples from all
other marks in that second, ties by earlier Focal 1 then Focal 0 time.
Use the same credit contrast on these pairs and show cluster support.
Treat fewer than 20 pairs as descriptive only. No regression,
significance test, generalization, source attribution or tuning.

## Post-score export correction

After the [#2284 review](https://github.com/DenisSergeevitch/whales2human/pull/2284#pullrequestreview-6488581389), use the [clean #3442 replay](https://github.com/alitsvin/whales2human/tree/f00c3743b0765293e10a420016862ed5ecda1f53/experiments) of #2280. Reconstruct worksheet mark offsets, Focal values and crop starts from verified S19A locally. Export neither times, flag sequences, selected pair times nor rescued mark locations. Retain measured levels, detector peaks and derived credit statistics. Verify all retained fields and aggregate scores without changing sample selection.
