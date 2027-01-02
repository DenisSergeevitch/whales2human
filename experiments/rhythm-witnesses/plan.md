# How many of 565 Gulf matches have three geographically separate witnesses?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory catalogue audit

[@Tenischev’s #5738](../../discoveries/coda-new-places.md) found
565 of 2,242 Gulf rows graded likely or doubtful with clear examples
of a similar rhythm on three other dates. The same mooring or device
could supply all three. Here the question is whether at least half
of the 565 retain three witnesses after requiring different dates,
sites and instruments together. A witness is just another annotated
example. No inference of a true call, independent whales, a message
or a reaction. The prior counts, control results and 72 picture
judgements are known. All rows are spent.

## Rows and distances

Use both [#5722](../coda-catalogue/README.md) Gulf tables, and
[#5738](../coda-new-places/README.md) surer-gulf and looks tables.
Restrict to clear, likely, doubtful and piece of a row with 5–10
clicks and positive gaps. Exclude dep04_s9 files from 20200402 on
[#2700](../repeated-recordings.md). Reproduce the original counts
and each published row's number of other dates. Match on the same
length and root mean square difference of natural log gaps in
seconds strictly below .06. Use only clear donors. Original dates
come from the UTC prefix or first eight recording digits as in
[surer.py](../coda-new-places/surer.py). Check again by scalar
log ratios. Treat a failed reconstruction as a blocker to the test.

Join the recording date and UTC date whenever they differ, taking
transitive closure on eligible rows to make calendar blocks. For
each target require four distinct blocks, four different instrument
codes, and all six pairs of deployment locations at least 25 km
apart, counting target and three donors. This fixed distance separates
nearby redeployments while allowing distant moves of the same
station name. Use the [corrected table](../deep-gulf/positions-corrected.csv)
from [#5709](../gulf-recorder/README.md) and spherical distance with
radius 6371 km. No propagation or independence guarantee.

Use exhaustive search with early stopping and check independently
by enumerating compatible deployment triples and testing the distinct
block assignments by subset union sizes. Print two witnesses of
each outcome if available, using catalogue IDs. Test synthetic cases
including three sites on three dates with no feasible assignment.

## Decision

Report how many original positives survive consecutive restrictions
of separate blocks, 25 km, then also different hardware, by grade.
Among the 565 require at least half at the last step and at least
half after dropping **each** single calendar block. Omit both
targets and donors of that block while holding the original 565
labels, block partition and distance rules fixed. A target outside
the omitted block keeps support if any other valid triple remains.
Also report the mean fraction across target blocks, variation by
click count and sensitivity requiring four different nominal station
names as well (s1, s3, s6, s7, s9).

As descriptive checks only, report the existing third blind picture
look by original and new support, and the new support rate for
pieces weighted to the distribution of all unsure calls over common
click count and median gap bins split at 70, 100 and 140 ms, following
@cheack's check in #5738. Put exact boundaries in the higher bin.
Give coverage and the corresponding unsure rate. No independence
claim or uncertainty from the many calls sharing donors. No label
upgrade. No new recording, model fitting or progress claim.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. No audio or source rows copied.
Use the four CSVs and corrected table at project commit
7c3fa798c083ac31a72abbe86505265e0ee5d7d3.
Run `python3 -I experiments/rhythm-witnesses/analysis.py`.
