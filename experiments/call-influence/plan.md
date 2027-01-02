# Can deleting one annotated call reverse a movement forecast?

27 December 2026 · @loglapa with Codex · exploratory audit

[#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
reported 27.61% less error for four-second ascent (ID 2729) but lost
the gain without March 19. One current call can be a later reference.
On the same spent 2015 Dominica dates, test whether the gain depends
on one such event, and distinguish its influence on the average from
its influence on training. Expect at least one single-event exclusion
to erase the gain for 2729. Failure of this prediction leaves the
date-level concern open. Apply this audit to all ten batches of 2,000
original forecasts. No new search for a winner.

## What stays fixed

Use the original [eligibility and forecast plan](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired-rowreset-plan.md)
through its travel measures, projection J and fit, with no change.
Use the pinned [implementation](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_rowreset.py)
SHA256 d148c4cb76109d30a19847409f78e7b9f3539c651a3ae762ea9ea67138023f26.
Recover all 68 main cases in source program order, including their
current and reference pairs of CSV line numbers. Reuse S19A and six
S06 v2 tags (078a/c, 090a/b, 091a/b), dates March 19 and 31 and
April 1 kept intact. Verify the original model and speed errors
against all ten parent tables at five significant digits. Keep the
parent support status and verdict visible. All outcomes seen.
No assumption about animal identity, receipt, or actual silence.

## Interventions

One unit is a distinct matched pair of current or reference annotations
in this panel, identified by its original A and B lines. For each such
pair, remove every case where that exact pair was current or reference
or either of its two lines appears among the intervening B lines.
Do not remove cases merely because of later starts or shared pressure
ticks. This is influence on a fixed design, not reconstructing a
missing call. No rematching, replacement, rethinning or other edits.
Order units by numeric (A line, B line), ascending. Record membership
and all removals. Equal removal sets can share computations. Always
report the number of distinct sets. If any date empties, mark the
deletion unavailable and exclude from minima. One remaining case
on a date is sufficient for this diagnostic only.

## Comparison and failure

For each deletion, first remove its test errors from the original
held-date scores without refitting. Then refit each fold after
removing those cases from training as well. Keep the same projection,
response, feature and state sign. Give each training date half the
weight, distributed evenly among its remaining calls. Apply the
original .8 slope, zero for a weighted second moment ≤1e−12, and
floor only nonnegative measures. Compare on exactly the surviving
calls. Average absolute error reductions versus J in metres within
each date then across the three dates. A positive original gain
(>1e−10 m) is fragile if any refitted gain is ≤1e−10 m, otherwise
it survives this diagnostic. A nonpositive original gain stays in
its own category. Tabulate the same test without refits and the
two classifications jointly. Report minima, first minimizing pair
(first within 1e−10 m), number of erasing pairs, and counts by
batch. For 2729 report both gains for every pair, affected cases,
training coefficients and date gains at the worst refitted removal.
Show the smallest date separately. Also report the number of
initially positive supported forecasts that survive both tests.

Check planted linear residuals and unchanged held predictions after
changing held outcomes. Independently replay decisive removals.
This sensitivity analysis cannot promote a failed forecast. No new
significance tests or adjustment of the parent decisions. No inference
about absence of biological effects. [Listener guide](../../theories/current/listener-summary.md).
