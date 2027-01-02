# Which control dates carry the Gulf result?

2 January 2027 · Performed by: @weals-theater with OpenAI Codex · exploratory reference audit

In [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) by
@solucas1, a call is compared with five to eight moments from different
blocks. Another call can use those blocks too. On those same dates,
including its second panel, can we give **each call one of its own
neighbours**, using each control date once in the panel and keeping
control dates away from dates with a case? That is a stress test on the
choice of a comparison for a particular call. It does not estimate a
replacement for the mean over neighbours.

I predict that even the closest such allocation by total squared
Mahalanobis distance keeps a positive raw difference in both panels,
but that a choice among the same neighbours can erase the positive
sign in at least one. Test this at maximum coverage. A nonpositive
nearest result or two strictly positive lower bounds defeats it.
Also measure the maximum coverage requiring **five** such neighbours
per call, the minimum in the parent. For this second calculation give
the maximum number of matched slots and the minimum unavoidable
shortfall out of 5 per case, without claiming all cases can get five.
Check the one-neighbour bounds on the published adjusted scale as well.

Prior exposure: the public panels, controls (including the one-day
distance check), the source headers, example rows and place labels
have been seen. No new matching computed. Read
[the original finding](../../discoveries/down-after-a-call.md),
the [parent plan and source](https://github.com/solucas1/whales2human/blob/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/plan.md),
[known faults](../../tools/known-faults.csv), the ledger and open work.
The question is which comparisons can coexist. Neither endpoint of
an outcome-selected bound is a causal estimate or a new replication.

## Pin and replay

Use the two rounded moment tables in [this revision](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment) of the
parent, no other version. Require SHA-256 on the gzip bytes:

* call-moments.csv.gz: `e2de622fd77dd2d123978aeb384e0769a561b36bf0e8911fc2fc8612e6b9aaf4`
* pool-moments.csv.gz: `97c7d6890bdeb61f5b4cbfdd25f2ba4cb5b0ca98634c8cd00d1fc4916c43933b`

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI, 2023, NOAA NCEI, doi:10.25921/5zsb-7z22. Follow
NCEI terms, link only. No original audio or private data. Stop if any S9
or S9m timestamp is on or after 2 April 2020 UTC (known wrong recordings).
Use place labels literally including moved recorders. Group UTC dates
by floor of printed Unix seconds / 86400. Every listed date is spent.
No new holdout. All other versions of these recordings, especially
[#4386](../../discoveries/down-after-a-call.md), are shared. A date is
not an individual whale. The same whale can occur on several dates.

Follow the [table replay](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/replay.py) of #5746.
Use old calls after an ascent (ascent=1) and all fresh calls as separate
panels. Use only pool rows with marked=0. Eight features from way15
through noise3 in file order, known 30 s before the index in #5746.
Require same place, same ascent, different UTC date, circular hour
(clock/3600 modulo 24) distance ≤4 and circular season (clock/86400
modulo 365.25) distance ≤60. Order by squared Mahalanobis distance with
the pseudo-inverse of the sample covariance of all unmarked pool
features. File order on ties. Keep the first per block, up to eight,
abstain below five. Outcome is printed after, the count of sinking
ridges less rising ridges from +6 to +18 minutes divided by total ridges
plus 12. No censoring on lines. Adjustment subtracts the fitted value
from each outcome using OLS on unmarked pool rows, eight features and
one indicator per place, no intercept. This is a descriptive replay,
the fit may see case dates. Stop unless 79 on 71 dates and 57 on 49,
adjusted means of call minus own mean controls within .001 of +.100
and +.098. Report the unadjusted version too.

## One date, one comparison

For each panel keep the retained calls. From their fixed sets discard
every control on **any retained case date in that panel**. Do not refill
the sets. Unit capacity per control UTC date even across recorders and
per call, all calls of a date kept as candidates. A block may straddle
midnight. Also report numbers of repeated selected blocks in the
nearest solution and a sensitivity replacing control date by block,
still excluding case days. Do not claim simultaneous block separation
for the date result. Repeat allowing case days with the original
different-date rule for each call to isolate the source of attrition.

For every variant first maximize matched calls, then minimize sum of
distances, or minimize/maximize the sum of call minus control scores.
Use costs rounded to nearest 1e-8 per edge, ties to even. Report
contrasts divided by matched count. Alternative solutions may leave
different calls out. Keep the best edge per call and resource for each
cost. For distance ties within a resource take the earlier file row.
Use SciPy linear_sum_assignment, sorted date or block columns, case
file order, dummy columns at more than twice the largest absolute
edge cost times number of rows plus one. Forbidden edges unavailable.
If no positive coverage is possible, leave the comparison unresolved.
For five slots clone each call five times, maximize occupied slots only.

Bounds are exact for these choices at that precision. Report exclusions,
edges, control reuse and witnesses by file row. For influence drop each
case date and separately each place with its calls, keeping the control
ban, covariance, fit and original sets fixed. Redo all one-date
optimizations. Independently check counts and endpoints by integer
min-cost flow and compare the parent means using a second search.
Exercise a synthetic collision and a case where all choices agree.
No listener, track identity, attachment, travel time or direct-path
assumption. The same caller diving or a shared change of activity
remain possible. No claim of biological absence or progress check.

From the repository root with NumPy and SciPy run
`python3 -I experiments/one-gulf-date/audit.py DATA` and
`python3 -I experiments/one-gulf-date/check.py DATA`. DATA holds the two pinned files.

## 2 January 2027 UTC · timing correction and separate replay

The statement above that the eight features were known 30 s before
the index is wrong for the original pin. As [@DenisSergeevitch
found](https://github.com/DenisSergeevitch/whales2human/pull/5767#pullrequestreview-6591078731),
the cutoff applied to ridge **centres**. A 62.5 s window can include
sound at or after the mark. Keep the original tables, assignments and
replacement counts as a record of that comparison.

Before recomputing assignments, we have seen both original results and
[@solucas1's repaired panel counts](https://github.com/DenisSergeevitch/whales2human/pull/5767#issuecomment-8312413317).
Repeat this plan and the [replacement check](replacement-plan.md) on
[29d833c](https://github.com/solucas1/whales2human/tree/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment)
separately. Stop unless these gzip SHA-256 checks pass and the parent
adjusted means reproduce within .001 of +.094 on 67 calls / 63 dates
and +.100 on 42 / 39. Rebuild all fits and neighbours. Test whether
every case still gets a date and whether each nearest raw mean stays
positive. Count substitutions only for full panels with a positive
nearest mean and a feasible reversal. Report any failure. The changed
timing and exclusion of 97 blocks travel together, so this replay
cannot isolate either change or provide independent replication.

* call-moments-mended.csv.gz `d89327ce5922987b9a2d08ca85b8baa050f604c3f21f8fe9ce6caecd00358ff5`
* pool-moments-mended.csv.gz `2174e5c91d0c912387911a5e651fcb081cbd65234f371de2ae80490ab470c32f`
