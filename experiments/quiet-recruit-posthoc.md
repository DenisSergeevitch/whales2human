# Post-hoc amendment: one wearer-date, three checks

Written **after** the frozen development score of
[the plan](quiet-recruit-plan.md) was seen. Nothing here can change its
verdict (**evidence gap**: two of seven development dates met the
minimum-data rule). These checks are exploratory descriptions of one
tag view, sw061b on 2015-03-02, the only development date with more than
ten quiet-wearer starts. One wearer on one day is one encounter.

What was seen before writing this: the frozen output, including 29/673
fresh-cue grid points with a wearer start against 45/8334 without, the
fold gains and the 17 quiet-wearer start events on that date. The frozen
cross-date model could not transfer to this date (baseline Brier 0.855,
because the other dates had starts only on one short tag view and no
wearer start after a stream's first wearer coda), so it says nothing about
the rival explanations here. The checks below were chosen to address
those rivals inside the date, not to search for a better score.

## A. Fresh cue against ambient activity and an older placebo, inside the date

- Points: the retained frozen grid points of 2015-03-02 (unchanged
  eligibility, features and outcome).
- Split: leave one `REC` out (each audio file is a contiguous block of
  time, so neighbouring overlapping grid points stay together). Score per
  file: mean Brier over its points; summary = mean over files that contain
  at least one start, and the point-weighted mean over all files.
- Models: baseline, baseline + fresh, baseline + old (placebo), exactly as
  frozen (same penalty, scaling and solver).
- Null: rotate `fresh` within each stream as in the frozen plan, refit,
  1000 times (seed 20261220). p = (1 + count of null gains ≥ observed) /
  1001, for the file-mean summary.
- Reading: fresh gain > 0, fresh gain > placebo gain and p ≤ 0.05 together
  would be **consistent with** a coda-locked start inside this one
  encounter. It would not identify a cause and would not replicate.

## B. Event-time counts

For each of the frozen quiet-wearer start events on this date (a wearer
start after ≥ 30 s without a wearer coda, same history, unknown-end and
duplicate rules), record whether a finished non-wearer coda ended in the
8 s before the start (the fresh window plus horizon, 0–8 s) and,
separately, 10–18 s before (placebo of equal width). Expected counts: for
each event, the share of retained grid points in the same stream on which
a non-wearer coda ended within the previous 8 s (respectively 10–18 s);
summed over events. Report observed against expected for both windows.

## C. Could the cue be the wearer's own first coda, mislabelled?

If a wearer begins calling and its first coda is credited to a non-wearer,
the "fresh cue" would be part of the wearer's own start. For each event in
B with a coda in the 0–8 s window, compare the median IPI of that cue
coda with the median IPI of the wearer coda that starts the event (finite
positive `IPI` values except 65535, at least three per coda). The 0.10 ms
band is the one used in earlier voice checks; band edges are compared in
exact decimal arithmetic (`fractions.Fraction` of the stored strings).
Report how many fall within the band. An IPI match is not proof of one
whale (within-caller IPI scatter is large); a mismatch makes the simple
mislabelling explanation less likely for that event.

## D. Coverage checks added after review (post hoc, descriptive)

Added on 2026-12-20 after the PR review, **after** the frozen output and
sections A–C were seen. Proposed by @vezmenov in a PR comment, then
re-derived from the pinned inputs by
[`quiet_recruit_coverage.py`](quiet_recruit_coverage.py). Every window and
threshold below is a post hoc choice. These checks describe the
dominant tag view, sw061b, on the original frozen grid. They cannot change
the frozen primary or its verdict (**evidence gap**).

1. **S01 labels inside `sw061b00`.** Map each S19A row of `sw061b00` to the
   [S01 dialogues](../SOURCES.md#s01-dominica-dialogues) `REC` label with the
   same tag prefix and the same `TsTo`, compared as exact decimals. Then
   restart the frozen grid at first + 30 s inside each mapped label.
   Rows, gaps, roles and the exclusion order stay as frozen. A label
   boundary may be only a file break. The check shows how much grid time
   comes from bridging labels.
2. **Recent annotation activity.** Count grid points more than 30 s from
   both adjacent annotated starts in their stream. Then keep only points
   with an annotated start (any voice) on the same `REC` in [t − w, t], for
   w = 30, 10 and 5 s. This uses the past only.
3. **Pre-cue depth.** Read
   [S06](../SOURCES.md#s06-depth-and-posture) `sw15_061bprh10.mat` pressure
   `p` at index floor(10 t), zero based. This is the nominal tag clock: S19A `TsTo` is
   taken as seconds since the start of the pressure record, and no clock
   offset is checked. Count points with |p| > 500 m.

## E. Section correction of `sw061b00` (post hoc, after review)

Added on 2026-12-21 after an automated review of #417, **after** every
output above had been seen. S19A `sw061b00` is a known truncated `REC`
label (see the record correction in
[local-turn](../theories/failed/local-turn.md) and `local_turn.py`). Its
838 rows belong to three S01 sections, `sw061b002`, `sw061b003` and
`sw061b004`, with breaks over 600 s between them. The frozen plan defines
a stream as one tag and one `REC`, and nothing may cross a `REC` boundary.
Treating the truncated label as one stream put 3,312 retained grid points
inside the breaks. Their outcomes there came from marks in a later
section.

- Rule: before any grid is built, each S19A row labelled `sw061b00` takes
  the single S01 `sperm-whale-dialogues.csv` `REC` with the same tag and
  an exactly equal decimal `TsTo`. A missing or ambiguous match stops the
  run. All 838 rows map: 74, 724 and 40.
- This is the corrected primary for the scorer, the checker and sections
  A–D. The raw-label run stays available as `--as-released` and is
  reported as the earlier version.
- Nothing else changes: no window, threshold, feature, model, gate, seed
  or minimum-data rule. The verdict is read from the frozen gates
  unchanged. It remains an **evidence gap**.
- The plan file is not edited. This section records the deviation.
