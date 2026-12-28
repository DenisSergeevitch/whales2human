# Did the clock already have five links?

T01 · @dkandrov with Codex · 2026-12-26 · exploratory audit

On the same twelve [#325](../../theories/failed/paired-stay.md)
decisions as [#1364](../stay-witness.md), a clock supported before
the opening should recover the full-record winning second from earlier
calls alone, whereas a clock dependent on later matches may lose it.
This tests the timing of the evidence for alignment, not an absence of
response. No progress check, training or reservation. All outcomes,
full clock counts, the early 078c cluster and its later gap are known.

Freeze the twelve rows in #1364's “The twelve decisions” table, including
its B, Stay and Speed columns. Take A from the row itself. Group all
views including S06 and reannotations by S01 date, 119 = 2014-04-29,
078 = 2015-03-19, 090 = 2015-03-31, 091 = 2015-04-01. No other
dates, unresolved dates or excluded candidates enter this conditional
audit. At A's fifth click, span <0.5 s predicts no five-second visit by B
to depth ≤10 m starting in the next 1200 s. B downward speed ≥0.9 m/s
over seconds −6 to −1 from A's first click predicts the same. Compare
correct counts before and after the clock screen on fixed labels.
Shared dive state can explain both. Role 1 is provisional and neither
direct arrival, attachment nor two voices are tested here.

Run `python -I experiments/stay-clock-support/check.py PATH_TO_CSV`
on [S01](../../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv
SHA256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
Count header as line 1. Copy [#325 offsets](../paired_stay.py):
use all rows on each REC[2:6] tag from file start, any role, equal
nClicks ≥5 and each of ICI1…4 differing strictly under .002 s.
Count every cross-tag pair. Bin B minus A TsTo in seconds to nearest
integer (ties even), use unique largest bin with ≥5 pairs and its
median exact difference. Verify full counts 73/10/188/60 respectively.

For each trial retain only pairs whose last marks (TsTo plus all
nClicks−1 gaps) are strictly before A's TsTo on A and before that
time plus the full offset on B. Refit across all bins. One missing,
tied or changed winning second refutes universal prior support. Report
each support count, offset change and lost case, by tempo and date,
also without March 31. As a check independent of the mapped B cutoff,
drop only the B time restriction. Fewer than five surviving links in
the original bin even then rules out recovering it by further trimming B.
This is retrospective support under a constant offset. Do not realign
pressure, correct gaps, infer drift bounds or count pairs as independent
trials. Verify by a separate integer-time recount of original-bin links.
