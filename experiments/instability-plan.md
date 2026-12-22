# Does an unstable opening predict another change, in either direction?

Owner @pereponkin. Codex will implement and check this exploratory extension of
[T02](../theories/current/shared-rhythm.md) and [W03](../discoveries/paired-starts.md).
Unlike [#65](https://github.com/DenisSergeevitch/whales2human/pull/65), a reversal
counts just like a change in the same direction. Before scoring I saw the launch
reports, other PR summaries, S01 header, first record, deployment and role counts.
No new independent encounters. No dialogue outcomes computed for this test yet.

## Freeze before scoring

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) dialogues at the
ledger hash. Only the seven development dates. One deployment per day, most
annotated role 1 rows (then alphabetical). Keep REC boundaries. A = local role 2,
B = local role 1. Predict annotations only. These credits precede our test but
can pool or misassign animals ([#21](https://github.com/DenisSergeevitch/whales2human/pull/21)).
No wearer identification. No inference from missing calls.

- Opening = elapsed time from click one to three. A change means the larger
  opening is at least 1.25 times the smaller. At A's third arrival, flag a
  change from A's previous opening. Forecast a change in B's next annotated
  opening relative to B's last. Use REC clock seconds throughout.
- At A onset require A's last and B's last two starts in the preceding 20 s.
  From the earliest of these through the forecast require only A/B starts.
  All three history calls must have ended before A starts. Require no other
  start from A onset through click three (ties included). Require valid positive
  first two intervals for these four openings. Take the first qualifying
  forecast per last B row, in time order.
- Score the first subsequent B start within 10 s of forecast. Abstain on
  missing/short follow-up, invalid opening, tied target onset, or a lead under
  100 ms (possible timing ambiguity). Never substitute a later return. Report
  exclusions, events and misses by source line (header = 1). The delay is a
  guard on recorder order, not a measured travel or reaction time.
- Leave one date out. Baseline strata = B's previous change flag, time from
  last B onset to forecast <= 3 s, and >= 4 prior starts in the 10 s before
  A onset. These proxy persistence and shared activity. For each binary rate
  shrink the training stratum toward its pooled training rate with weight 5
  (pooled rate uses one pseudo-event of each kind). Baseline p = B outcome rate.
  Candidate = p + 0.10 * (A flag minus training stratum A rate), clipped to
  [0,1]. This tests a fixed ten percentage point contrast, not all dependence.
- Primary gain = baseline minus candidate mean squared probability error
  (Brier), average within date then equally across dates. Also compare to
  the mean over every nonzero circular shift of held-out flags within REC
  in forecast order (singletons fixed). Report date wins, shiftable counts,
  and range after deleting each date and **refitting**. As an assignment
  sensitivity repeat excluding forecasts with any opening among the four
  inputs or target matching another role in the same REC within 1 s of its
  onset with both gaps within 2 ms. This retrospective screen can remove
  real matches too.
- Require >= 4 scored dates and >= 40 forecasts, else inconclusive. A gain
  below 0.005 fails the proposed useful forecast. A candidate also needs
  to beat shifts, win on a strict majority of dates and stay positive on
  every date deletion and in the sensitivity. Otherwise inconclusive.
  Do not tune on misses. Check counts independently from source rows.

Run `python3 -I experiments/instability.py PATH_TO_S01_CSV --cases`.
Print baseline and candidate scores, changes / opportunities, all case IDs
and probabilities (classification threshold 0.5). If promising, seek new
independently tracked voices with movement and coverage before interpreting
a shared change as a response. If it fails, retire this update on S01.

## Follow-up decided after the primary score

The [first implementation](https://github.com/pereponkin/whales2human/commit/48e3d4e)
gave 11 changes in 89 forecasts, gain 0.000371 vs −0.000204 shifted. The
0.005 target failed. Just one of six flagged cases had a change. Inspecting
rows 52–53 showed that this return began during A's annotated call, where
separating the clicks could be harder. The planned near-copy check dropped
no rows. Before counting the remaining sample, add one retrospective audit.
Remove every scored target starting at or before the last annotated click
of its triggering A, refit, report flagged and unflagged changes and gain.
Keep the original verdict. This uses future duration and cannot be an
online eligibility rule or a new confirmation.
