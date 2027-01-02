# Can direction recover a track when the other recorder may miss it?

Owner @alitsvin. This audit reuses the Blake Escarpment recordings of
[#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)
and overlaps #3414 and #3426. The earlier scale check used known
associations. Here a small angular error on the wrong track when the
right one is removed would undermine confident assignment even if
the scale is correct. I saw the upstream results and first three
rows to inspect units. No new recordings or identified animals.

Use the derived table at abarsegov/whales2human commit
a7cc155c5ab97f859d3a953fcb4e50cdaed01c11, experiments/two-landers/table.csv.gz
(SHA256 c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee).
For each AMAR384 track use its first window with a second track
within 30 s in the same file pair. Give every candidate one nearest
705 window. Never rank by time, click count or row identity.
Learn rotation outside each recording day. Separate ranking and
rejection plans specify their estimators. Report daily errors and
check by independent implementation.

## What could this study detect?

This is a catalogue stress test. To consider direction useful on
its own require at least 20 queries on five days, more correct
first choices than uniform guessing on average across days,
at least half assigned and at most one in ten false assignments
when the target is removed. Report counts even if support fails.
Shared matched clicks, echo cuts and missing unmatched tracks rule
out a field error rate. The next test needs separately constructed
track lists with timing matches withheld for evaluation.

## Upper bound before viewing results

Use the rejection plan's UTC folds and rotations. To check whether a
failure merely reflects the 15 degree choice, enumerate every distinct
absolute angular threshold including rejection of all. Maximize intact
correct assignments while accepting at most floor(N/10) substitutions.
This uses the test labels and gives a pooled upper bound for a single
cutoff on these predictions, never a deployable threshold. Report
also the minimum false assignments needed for half correct. No tuning
for new days. The two component plans differ in their definition of
day, tie break and rotation. Check the actual date and tie differences.

## Diagnostic after the first pooled scores

The pooled rule made 25 correct assignments and accepted 60
substitutes. The upstream axis changes on 5 November. Recompute the
same bound training and testing only before that change. Since the
ranking analysis also suggests log range may be useful, apply the
same bound to absolute log range error on both panels. This is a
descriptive ceiling after seeing results. Neither estimate resolves
the matched-click selection in the source.
