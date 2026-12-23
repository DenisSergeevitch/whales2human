# W03 · Could close starts share part of one click train?

Plan frozen before reading the source rows or scoring this test.
This is exploratory on previously studied recordings.

## Question

Close starts assigned to different roles may include partly double-credited
clicks, even when the two full interval patterns disagree. If this is
common, two or more marks should coincide more often at the observed offset
than with small shifts of the same two prefixes. Removing suspect pairs
could also weaken the close-lag association in the tagged W03 examples.
One matched mark can result from two separate arrivals at almost the same time.

[#319](../theories/failed/copied-mark.md) counted close interior clicks in
overlaps. #457 screened shared marks in a forecast of entry during a call.
#847 planted a displaced click. This test fixes the close-start cohort and
compares actual and displaced offsets for multiple shared marks per pair.
[#1355](../theories/current/w03-delayed-pick.md) varied one hypothetical
direct peak in two W03 examples. Here all input marks stay as published.

## Panel and comparison

- S01 pinned dialogue CSV, SHA-256 in [inputs.sha256](inputs.sha256).
  Take one tag per development date: 106a, 114b, 119b, 061b, 078a, 085a,
  090a. Group by REC, summarize by date. Use no later S01 dates or May audio.
- S19A pinned retagged CSV, same manifest, use only sw103a (2016-04-12).
  Apply the same rule and report it separately. It is also previously used.
  The seven earlier dates overlap the two sources. No independent holdout.
- Sort starts by TsTo within REC, breaking ties by source row. Count adjacent
  rows with positive distinct roles, start separation 0–250 ms and at least
  five reconstructable marks each. Abstain on tied starts in runs of 3 or
  more. Require positive opening gaps. Do not drop other starts before
  choosing adjacent rows. Each unordered row pair is one opportunity.
- Reconstruct the first five marks by cumulative summation. Match distinct
  indices one-to-one within 2 ms inclusive, maximizing match count. Omit
  the first-first edge in both actual and comparison graphs. Flag pairs with
  at least two matches. Keep the pair fixed and translate the later prefix
  by each of ±10, ±20, ±30, ±40 and ±50 ms for the comparison. Report exact
  counts, shifts and differences by date, and the mean of date proportions.
- Tabulate 0, 1 and ≥2 matches, flagged source row pairs, thresholds 1 and
  5 ms, and leave-one-date-out contrasts. Support requires ≥40 pairs on ≥4
  S01 dates. Call the excess material only if it reaches five percentage
  points, flags occur on ≥2 dates and every date deletion leaves a positive
  difference. Otherwise report a miss or inadequate support.
- Apply the same match screen to the 13 S01 pairs in the published W03
  table. Keep the two known March changes (1784/1785, 1917/1918) as named
  checks. Compare near and far joint-change counts on assessable pairs before
  and after the mask. Report any unassessable published rows explicitly.

## Scope and replay

The event is recorded arrival coincidence after both fifth marks. There is
no prospective behavioral forecast, verified recipient or independent
identification of two emitters. Missing marks cannot establish silence.
Clipping, echoes, clock drift and path differences are unmeasured. Shifts
control the shapes and approximate offset, with no exchangeability claim.
W03, #77, #139, #233, #778, #1002 and #1355 have used these recordings.
Run `python3 -IB experiments/w03_shared_marks.py S01.csv S19A.csv`.
A second implementation will recount all scores from the original rows.
