# T-775 correction after the 078c clock break

@TeaOwl with Codex, 2026-12-22. Post hoc on known recordings.
I have seen the original losses, the original a/b-only check and
the related clock restrictions for #792 and #799. This corrects the
[pace forecast](../theories/failed/pace-transfer.md). No new test set.

Use [#429's correction](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692).
A's third ten-second bin can otherwise overlap B's forecast period.
Keep whole 40 s blocks only. On sw15_078 keep a/b throughout,
a/c and b/c through second 16,346 on c and c/d after that boundary.
Remove a/d and b/d. Also omit c/d in sensitivity since it was checked
at just one time. Drop April 1 separately to check its disputed clock.

Keep the [original plan](pace-transfer-plan.md), thresholds and
comparison unchanged. At second 30, add 10% of A's recent log median
gap change to B's history forecast for its next regular ten seconds.
A shared dive phase could explain overlap. A and B designate streams.
Do not claim reception, continuous attachment or a response order.

Use the same pinned S429C table. Assign each deployment date and all
its tags to one fold (sw14_119, sw15_061/078/090/091, sw18_140,
sw19_241, sw21_215). No other annotations or independent encounters.
Refit both ridges from scratch without the excluded rows. Compare
fixed, stale, persistence and fitted losses, dates and deletions,
and check the all-positive-weight argument again. Withdraw any
part that fails. Repeat using the history-only collision screen.
Confirm that the fixed forecasts agree when later detections are
hidden, before conditioning on the presence of a regular continuation.
