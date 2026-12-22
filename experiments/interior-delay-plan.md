# Does a straight delay trend reconstruct the missing interior clicks?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory · before scoring

[#513](https://github.com/DenisSergeevitch/whales2human/pull/513) withheld
a fifth arrival, #627 tested discrete edits, #638 cross-call bends and
#658 row boundaries. We know the reused links and some disputed examples.
Test **within** a coda whether endpoint lag change carries information
about interior drift. A noisy endpoint could make interpolation worse.
Retrospective after both ends. A and B are receivers. No caller, listener,
behavior forecast, trained parameters or presumed direct path.

- [S19A](../SOURCES.md#s19a-retagged-deployment), same date, A < B.
  Use positive complete rows ≥4 clicks. Match by equal count and
  ≤2 ms total span difference, **without comparing interior positions**.
  Require onset lag within 50 ms of nearest earlier reference in A
  (unique reciprocal same-count whole links per tag pair, each gap
  within 2 ms, ending before query on both tags, start ≤60 s earlier).
  Require unique endpoint match in both directions. Keep reference
  matching out of each candidate pair by excluding both query rows
  before checking uniqueness. Check ±1 to ±5 s shifted onset predictions.
- For every interior B mark estimate its time from A plus (i) mean endpoint
  lag or (ii) endpoint lag interpolated by elapsed fraction on A.
  Compare to interpolation by click rank and to reversing the lag trend.
  Average absolute error over interiors, then rows, then dates equally.
  Require ≥50 rows on ≥3 dates. Retain (ii) only if ≥10% improvement
  over (i), positive after each date omission and better than rank.
  Otherwise retire at adequate support. Report influence of extreme rows,
  medians, event wins, clicks, dates and examples. Independently recalculate.
- Test 1 and 4 ms endpoint screens, swapping receivers, ≥6 clicks, and
  compare when also selecting interior matches within 2 ms per gap.
  Separately report errors capped at 1 ms per mark to expose false links.
  The measurement mixes picking, movement, coincidence, path and annotation
  effects. Shared dates and labels cannot establish replication.
