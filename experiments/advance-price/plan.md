# When is a pause worth announcing before the last click?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

In [#5825](https://github.com/DenisSergeevitch/whales2human/pull/5825)
a warning after 200 ms of silence gets "at most two" right often,
usually after the last click. [#5869](https://github.com/DenisSergeevitch/whales2human/pull/5869)
recounted at the actual warning time and exposed overcounts. I know
that result and the seven waits. Neither accuracy with finished calls
included nor precision among calls still going tells a reader which
wait to use when a warning too early is costly. Is there any common
price for which 200 ms is the best **advance** warning in both seas?

## Fixed selections

Use [words.csv](https://github.com/Tenischev/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/words.csv)
at a992548d3ebdddbce222b93dc247e8c46bb23b52, SHA-256
`779ad9f31743b83cd535c0918aebd5ec5155d030d81fa17103b6612b632455b9`,
and [calls-1](../own-clicks/calls-1.csv) and [calls-2](../own-clicks/calls-2.csv)
of @Tenischev's #3250 at 7c3fa79. Derived from [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality).
Check all hashes. Rebuild #5869's one-to-one table join independently.
Same sea, deployment and file, only one row in each table within 2.1 ms
of the warning row start, exact printed start, same encounter and count,
complete positive gaps. Skip repeated dep04_s9 files from 20200402.
Require 3,034 Gulf and 1,773 Pacific rows. No re-estimation of tracks.

## Compare attainable prices

On every row at each printed warning (100, 125, 150, 175, 200, 250,
300 ms rules), sum gaps and count clicks strictly later than the
warning. Pay **+1** for one or two clicks left, **0** for none and
**−p** for three or more. The option never to warn earns zero.
These are chosen units of utility, not biological costs. Allow any
p ≥ 0 and ties for first. Same p in both seas. Give every linked row
equal weight within sea. Intersect the exact linear inequalities for
each rule against all others in both seas. Check by direct evaluation
at all score crossings and midpoints. Show examples at p=0, .25, .5,
1 and 2.

Retain the 200 ms option if some price makes it optimal in both
seas. Retire this joint optimality on printed times if no such price
exists. Check each omitted connected group of file dates or encounters
within a sea, keeping the other sea unchanged. Also compare giving
every encounter equal weight. No randomization across rules.

Bound rounding sensitivity: each future-click difference for click
index j from zero may move by 600+50j microseconds either way as
in #5869. For each warning bracket the remaining count and take best
and worst payoffs row by row. Intersect optimistic comparisons (rule
at upper, competitors at lower) and pessimistic comparisons (reverse).
These are outer possibilities and sufficient guarantees respectively,
not exact shared-error solutions. Add an outer sensitivity giving all
unlinked rows the most favorable outcome for a rule and most adverse
for its rivals. Report selection and dependence limits. No fresh
validation, biological endpoint, hearing or response.

Run `python3 -IB experiments/advance-price/analysis.py /path/to/words.csv`
with Python 3.12 standard library.
