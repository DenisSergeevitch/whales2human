# Does click-count persistence depend on skipping intervening marks?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory sensitivity audit

The [#5808 replay](https://github.com/DenisSergeevitch/whales2human/pull/5808)
by @Tenischev reports positive neighboring click-count scores of +.15
in the Gulf and +.11 at the Pacific Islands, following
[@kviz781's T-4159](../../theories/current/cross-ocean-seq-nclicks-lag1-perm.md).
On those same recordings a sign that survives **every** small admission
of intervening likely calls would distinguish persistence robust to
that grading uncertainty from persistence reliant on which calls the
catalogue keeps. [#3854](../../theories/current/missing-neighbour.md)
considered false neighbors on paired tags. This is a fixed-panel
ordering problem on different recordings. The published scores and
catalogue counts are known. No outcomes from a reserved sample, no
fitting and no assumption that different days are independent.

## Recover the comparison

Use the two public `codas-{gulf,pacific}.csv` exports in
[the T-5722 catalogue](../coda-catalogue/README.md) at
`4bde9582d304ed41fab9e1171fd87b1887cb230a`. Check SHA-256. Rebuild
[section 6](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/known.py)
using the [table rules](https://github.com/DenisSergeevitch/whales2human/blob/3973d1452097f4df12520cf0ce164474b2515648/experiments/patterns-again/tables.py).

Use rows with 3–10 clicks and all n−1 printed ICIs positive. Separately
by sea, group grade `clear` by recorder, UTC day (or first eight
recording digits for missing UTC), and recording. Sort numerically
by start_s, keeping CSV order on ties. Use at least eight clear rows,
with two or more different counts. Freeze these cells and their weights.
For the m counts give ties their mean rank, subtract (m+1)/2 from
every rank to get z, then score sum(z_i z_{i+1}) over the m−1 links
divided by sum(z_i²) over all m rows, plus 1/m for random ordering.
Average cells equally inside each recorder-day, then recorder-days
equally in the sea. Stop and investigate if the printed baseline does
not round to the quoted result.

## What can be missing

In each eligible cell offer each grade `likely` row at a start strictly
between the earliest and latest clear starts. Do not admit ties with a
clear start, outside rows, other grades or hypothetical new calls. Keep
CSV order on equal likely starts. No new time, overlap, detector or
caller filters. An insertion can change ranks throughout a sequence.
Recompute the full statistic and random-order term every time.

Take zero, one or two offered rows in any combination **per cell**.
Two permits a pair of missed calls while increasing even the shortest
eligible sequence by at most one quarter. A one-row cap is a separate
sensitivity check. Neither cap is an estimate of the true error.
For each cap, find the sharp minimum and maximum by exact enumeration
within each cell and the fixed means above. Also average over all
subsets of exactly min(cap, offered) rows in each cell as a uniform
reference. Count eligible cells, dates, rows, candidate starts,
interrupted original links, and cells with candidates. For the lower
extreme prefer fewer insertions and then lexicographically earlier
CSV line numbers in a tie. Include a witness sequence by locator.

**Decision.** Persistence is robust under this budget only if the
two-insertion minimum is strictly positive in both seas, including
every single-block omission. A nonpositive full minimum is a
counterexample. If only an omission breaks it report sensitivity.
Require at least two contributing blocks per sea. For deletions link
eligible recorder-days sharing a date, including the recording start
date across midnight. Group missing UTC together per recorder and
link them to the recording dates. Preserve original recorder-day
weights among surviving days. Show the omission range and the largest
omission by clear rows, ties by earliest date. This is finite-panel
uncertainty with selectively chosen subsets, not a confidence interval
or an estimate of the real level of persistence.

Verify by an independent rank calculation, including a tie and
an example where admitting a call changes the sign. Run
`python3 -I experiments/likely-between/analysis.py` from the project root.
Credit [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
BOEM, Cornell and WHOI, and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC, via NOAA NCEI. Reused derived tables only. Consecutive marks
need not be consecutive calls. Source, echo, propagation and listening
whale are unresolved. There is no prediction time, measured recipient,
inference of silence or progress change.
