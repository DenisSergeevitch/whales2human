# Is a longest last gap more frequent in clear calls than in comparable pieces?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory reanalysis

[@Tenischev’s #5808](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/theories/current/patterns-again.md)
reports a Pacific Islands excess over ordinary pieces and no clear
Gulf lead. On these same [#5722 recordings](../../discoveries/coda-catalogue.md),
an excess under every maximum one-to-one pairing within recording,
click count, opening pace and level would separate grade association
from a comparison across different contexts and a favorable choice of
controls. The aggregate results including 1.92 and 3.22 times chance
for clear calls, the schemas and example rows are known.
[#1762](../../theories/current/rhythm-universals.md) by @boris-timofeenko
compared to chance. This tests the control choice, not its forecast.
See the [ending guide](../../theories/current/ending-guide.md).

## Rows

Check codas-gulf, codas-pacific, left-out-gulf and left-out-pacific
CSV hashes in [coda-catalogue](../coda-catalogue/) at
7c3fa798c083ac31a72abbe86505265e0ee5d7d3. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI, and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NCEI. No raw audio or use of depth, clock alignment or
location estimates. Exclude Gulf dep04_s9 files from 20200402 onward.
Use clear versus piece of a row as printed, nClicks 5 to 8 and n−1
positive printed ICIs. A hit means the last gap strictly exceeds all
earlier ones, matching the first-maximum rule of [known.py](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/known.py).
Check total hits divided by sum of 1/(n−1) over clear rows against
the two printed pooled scores. This is distinct from a date-weighted
forecast. Keep catalogue IDs. No caller assignment or chronology claim.

## Match before comparing

Separate by sea. Offer opposite grades with identical recorder,
recording and nClicks. Require starts more than 0.6 s apart (catalogue
copy screen) and no overlap, computing the end by adding all used
gaps, equality allowed at the end. Within those rules require the
larger first-two-gap sum to be at most 1.15 times the smaller and
level_db within 4 dB inclusive, borrowing the [catalogue's](../coda-catalogue/README.md)
pace and level scales. No endpoint matching. Also score the same graph
without the pace and level screens. Report each step's support.

Use as many pairs as possible without reusing either member. Within
that maximum compute smallest and largest possible sum of clear hit
minus piece hit. Divide by paired count. Use exact integer assignment,
check cardinality with a separate augmenting path implementation and
verify both extrema by enumeration on small cells and synthetic cases.
Show paired counts, unmatched totals, both witness directions, and
recording, recorder and date support. Join dates transitively whenever
an eligible recording touches more than one date. Use UTC field date
and first eight recording digits, fall back to the latter where UTC
is absent. Report per-block counts and sharp bounds after each single
block deletion, including largest by primary paired count, tie by first
date. No independent-trial interval.

A secure Pacific lead needs a positive lower bound overall and under
each deletion on the primary comparison. Upper bound ≤0 overall
defeats the lead, crossing zero makes it pairing-sensitive. Otherwise
report deletion sensitivity. Require five linked date blocks with
pairs, borrowing #1762's date floor. Score Gulf alongside, same rule.
A comparison limited to few clear rows can never cover the rest.
Piece grade depends on continuity at either end and can include actual
calls. Neither grade proves source, echo rejection or absence.
All rows spent. No fitting, biological endpoint, recipient or
progress change. Run `python3 -I experiments/last-peers/analysis.py`
with NumPy and SciPy.
