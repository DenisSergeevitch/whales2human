# How much neighboring pace survives exchanging calls one place apart?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
applies [@kviz781’s #2984](../../theories/current/cross-ocean-coda-tempo-lag1-autocorr.md)
to clocked codas of the same rhythm. Gulf duration persistence +.20
has a positive interval. The Pacific Islands +.18 on 69 calls is less
certain. Adjacent calls can resemble each other because stretches of
a recording differ. How much depends on local order when the two
calls in each short stretch stay together? #5848 examined inserting
calls into click-count sequences. Here the roster, count and rhythm
stay fixed. The recording families, parent associations and other tests
of these gaps are known. No new data or progress claim.

## Reproduce and test

Use the clear rows of codas-gulf.csv and codas-pacific.csv from
[@Tenischev’s #5722](../coda-catalogue/) at
7c3fa798c083ac31a72abbe86505265e0ee5d7d3, hash checked.
[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from BOEM,
Cornell and WHOI and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
from NOAA PIFSC via NCEI. No audio or raw rows redistributed.
Keep 3–10 clicks with positive n−1 used gaps. In primary results
exclude Gulf dep04_s9 files from 20200402 onward before grouping.
Show the original roster separately. Use UTC date or first eight
recording digits when absent, with recorder for a day. Within each
day and recording use start_s, ties by CSV line. Group formation is
retrospective. The nearest same-rhythm entry can have other calls
between and the gap in seconds can be large.

Use #5808's known.py procedure in each sea. For each count 4–10
center each call’s natural log intervals at their own mean. Take the
row with the most remaining neighbors whose every component differs
by less than .2, self included, tie by file order. Assign those rows
a common rhythm and remove, up to 60 rounds or until fewer than eight
neighbors. Within day, recording and rhythm retain cells with at least
eight rows and population SD of log total at least 1e−9. Write z for
log total minus cell mean. Score sum of successive z products divided by
sum of squared z, plus 1/n. Average cells within day, then days equally.

## Conditional comparison

In each cell pair rows (1,2),(3,4),... or offset by one as
(2,3),(4,5),... . Any unmatched ends stay fixed. Under a fair
independent swap per pair its internal product is unchanged. Between
pairs use the product of the two pair means, using individual values
at unmatched ends. Compute the exact expected score for both offsets.
For each separately also find minimum and maximum attainable scores
by dynamic programming over orientations. Verify with exhaustive small
cells and recover a minimizing and maximizing order for every cell.
This control deliberately retains around half the neighboring edges.
It does not estimate a proportion of variance due to drift.

Ask whether the observed Gulf score exceeds this conditional expectation
by at least .05 (a quarter of the published estimate) for both offsets
overall and after deleting each recorder-day separately with groups
fixed. Require at least five days. Retire the stable local excess
otherwise. Show the same diagnostic separately for the Pacific Islands,
and repeat omitting all same calendar dates one date at a time. Describe
any sign changes possible with selected swaps. No independence assumption,
time forecast, inference of missed calls or claim of speaker response.

Run `python3 -I experiments/speed-neighbors/analysis.py` from the root
with Python 3.12 and NumPy.
