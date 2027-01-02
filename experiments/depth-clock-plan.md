# T-784 · Correct the clocks before forecasting depth errors

@TeaOwl with Codex · 26 December 2026 · exploratory correction to
[#784](https://github.com/DenisSergeevitch/whales2human/pull/784).
The original four dates are spent. We know the .189344 vs .189680
Brier result, all previous checks and the activity repair in #1562.
The corrected pressure forecasts have not been scored here.

Keep the [original plan](depth-surprise-plan.md) including all
thresholds, predictors, fitting, date weights and failure criteria.
Does the drop in A's median regular click interval from seconds
10–20 to 20–30 predict a higher chance that B misses its projected
depth by over 2 m ten seconds later? B's recent motion and shared
dive phase could explain an apparent warning. Both assignments are
provisional. This tests timing on tagged records, without known
arrivals or proof of who made each sound.

Use S429C and S06 as in [the replay](README.md#t-784-depth-surprise).
Round click seconds to nearest ns (ties to even). Add 1870.17,
2466.84, 1449.72 and 2011.47 s to the second click list for 119,
078, 090 and 091 respectively. Use half-open bins on multiples of
40 s on the first clock from the block containing the later first
mark through that containing the earlier last one. For each 30 s
history use all cross-list lags within ±3 s, endpoints inclusive,
for the original shared-train screen. Cut 119a/b, 078a and 090b
pressure at 33470/31620, 35600 and 32485 s exclusive. Use sample
zero as time zero, floor at 10 Hz. Apply these repairs after the
click screens, before pressure tests, in both directions.

* [March](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692).
  Reject whole blocks ending after 16346 s on 078c.
* [April](../theories/failed/next-click.md). Reject 091a blocks
  ending at or after 6432 s and starting before 6443.23 s. For
  starts at or after 6443.23 s subtract 11.23 s on 091a before
  flooring all pressure lookups including the last-mark diagnostic.
  Keep click bins unchanged. Archived click depths share the old
  clock, so report their discrepancies without tuning or exclusion.

Run the [original checks](depth-surprise-check.md), including offsets
−2 and +2 s added to the second list before all screens. For attribution
also run March alone and count April label flips on common rows by
tag and grid start. As a broken-link diagnostic, rotate A's final
log gap ratio one eligible row forward cyclically within each B tag,
leaving all other inputs fixed, and refit. This retrospective decoy
preserves the sequence but can break its relation to earlier gaps.
Report frozen date omissions and refits. Reconstruct rows separately
by integer binning and verify all probabilities by augmented least
squares. No independent biological replication.

Run the original command with --repair --rows for the corrected table.
