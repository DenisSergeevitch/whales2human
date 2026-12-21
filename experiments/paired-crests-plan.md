# Paired peaks at the next marked onset

@Oyshoboy · exploratory extension of [T02](../theories/current/shared-rhythm.md).
Read prior reports including #119, #234, #555 (pitch), #150 (position),
#280 (opening pace), #440 (recovery), #127 and #148 (origins),
archive header and existing code before scoring. The same Norway dates
and some peak labels are public. No peak-to-peak scores seen.
Use [S101B](../SOURCES.md#s101b-buzz-tables) pinned in buzz_peaks.py,
its seven tags and corrected UTC origins. Run
`python3 -I experiments/paired_crests.py "$D/buzz.zip"` for all
exclusions, event predictions, misses and scores. Fit only July 18
2005 (trio). Hold July 1 and 5 2017 separately, overnight and reciprocal
directions intact. No claim of fresh encounters.

At each marked B start before the paired cutoff in buzz_peaks.py, use
the immediately preceding same-tag mark P completed within 600 s.
Take the latest other-tag onset A before B. Require A ended 30–600 s
ago and after P ended (B's first subsequent mark). Block ties, overlaps
of A with P and substitutes for invalid latest marks. One use per A per
recipient, retain just first globally in trio. The margin allows travel
and clock error without proving arrival. Check ±10 s shifts of A,
and omit cases spanning scheduled runs from P start to B onset.
Treat marks as wearer assignments, flag competing near-simultaneous
starts (within 2 s on different tags) in a sensitivity exclusion.
No silence, verified reception or complete inter-mark coverage assumed.

Use #234 contiguous unique bin checks (duration plus 10 ms, tolerate
1 microsecond). Drop partial initial bin. Require eight full 0.5 s bins
all flagged good with finite nonnegative rates in each opening.
Count interior maxima after collapsing equal adjacent levels. Two or
more predicts higher probability of two or more in B. Score only
measurable B openings, reporting short and poor follow-up separately.
Never input B duration or quality. Equal opportunity costs coverage.
Repeat with strict maxima without collapsing ties and with six bins.
Require finite earlier pitch variation, effort, vertical speed and depth.

Compare B alone (P movement above, depth, log duration, log age at
decision, opening mean and max rate and multiple indicator) and
context (add analogous A features except indicator, absolute depth
gap and scheduled exposure started by onset). Shared prey and dive
phase could align both openings. For each use mean outcome of ten
nearest training cases by squared Euclidean distance after training
standardization (constant scale one, break ties by B ID). Add a fixed
0.10 times A indicator minus its local ten-neighbor mean to context,
clip to [0,1]. Compare mean Brier loss within date and average dates
equally. Swap indicators cyclically one forward within caller and
date ordered by start, then separately within caller and A depth
bands of 300 m and duration bands split at 10 s. Keep singleton
labels. These are retrospective controls. Also compare opposite
indicators matched without replacement within recipient/date by
nearest context, processing exposed cases chronologically.

Need 20 training, 12 scored per test date with ≥3 in each cue and
outcome class per date, ≥3 matches per date, else inconclusive.
Require ≥2% lower loss than both baselines each date, beat both
rotations and positive matched outcome contrast each date. Otherwise
retire this forecast if supported. Require positive context gains on
both dates under sensitivity checks to advance. Show date deletion
range and recipient results. Two dates cannot establish transfer.

## Diagnostic after scoring

The frozen eight-bin rule produced zero positive cues and outcomes in
12 training and 8 + 1 test cases. Keep the gate and verdict. To locate
the bottleneck, count repeated peaks among all usable individual
openings before pairing and across entire good records (at least
eight full bins, all good). Inspect the same paired cases for later
peaks. Longer records give more chances. This is a descriptive check
only. No new forecast or independent test.
