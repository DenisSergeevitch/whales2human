# Can geometry recover catalogue links on a held day?

Exploratory by @alitsvin with Codex. [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)
used paired bearings to assess range. [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600)
tested click continuation. Here ask whether position recovers a listed
partner against simultaneous listed alternatives. The parent reports
235 links, 98 file pairs and 12 dates. No scores examined for this test.

Use [table.csv.gz](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.csv.gz)
unchanged. Define day as the AMAR384 filename date following the
parent. For each catalogue track in a file pair sort rows by table
time then input line. Query its earliest row with another track in
that pair within 30 seconds inclusive. For each track within that
window use its nearest 705 row, ties earlier then line. The true row
is necessarily in the list. Time selects alternatives only, never
scores them. This is retrospective since the time comes from paired
705 arrivals and future neighbours are allowed.

For each held date remove all its rows and both its recording IDs from
training. Use the first row of each remaining track, including tracks
without rivals. Estimate one rotation as the argument of the mean
unit vector at bearing705 minus bearing384. No date-specific turn,
fit to range or tuning. Rank each candidate by absolute circular error
in radians after rotation, absolute natural log distance ratio, and
the Euclidean norm of those two errors (primary). Use fractional
credit for all minima within 1e-12, chance 1/list size. Require
positive primary gain over chance with equal weight per supported day
and after omitting each test day without refitting. Report pooled,
date and file-pair balanced scores. As dependence checks, join queries
sharing either recording transitively, weight components equally and
retain only the earliest query per component (ties by input line).
Check for any cross-fold recording overlap.

The [parent selection](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.py)
uses matched clicks and both echo geometry checks. No independent
source, absolute range validation, receiver response or online claim.
Publish aggregate counts only.
