# Implementation decisions before scoring

[T-1028 plan](plan.md) · S19A · no outcome comparisons yet.

- Use the T-189 local Whale role. A format check found that Focal is
  missing throughout sw133b, which has no role 1. Keep the date in
  the accounting. Omit marks with missing Focal or unavailable or
  nonpositive gaps as endpoints or cues. In particular line 396 has
  54 clicks but the table stops at ICI40. Screen other starts against
  the entire span of incomplete marks. Count all annotated activity
  in histories and when requiring exactly one A. Screen for collisions
  on the tag clock across REC boundaries. Round to integer ns for
  comparison only, with no claim of ns accuracy.
- Require previous, current and next B to pass. Use [t,t+1) for the
  outcome, so a mark exactly at t is still at risk. Histories use
  strictly earlier marks. At each eligible tick, fit raw previous
  interval in seconds, number of B starts in [b−10,b), elapsed k
  indicators, number of clicks already marked in b, and seconds since
  the last one. Add counts of other starts in the five seconds
  preceding the cue second and the 200 ms buffer. Standardize by
  training population SD, using divisor 1 for constant columns.
  Train per tick, score per date. No fitting of the timing update.
- Report percentile bounds across 20,000 date resamples of the fixed
  fold gains. Also delete each scored date, repeating development fits.
  Rotate labels in anchor and tick order with independent offsets per
  REC including zero. Count strict wins with tolerance 1e-12 bits.
  Apply the stricter subset to the same forecasts without refitting.
  These checks describe sensitivity within previously studied records.

## After both scores

The primary result beat 837/999 rotations. Keep that failure of the
95% guard and all original scores. The detailed table also shows that
113/146 early cues and 43/110 late cues came at the first tick. Only
3/156 first ticks had a return. A whole-recording shift can break this
relation to B's elapsed time. As a *post hoc* diagnostic, count records
with both labels, then count cells with both labels and both outcomes
when requiring the **same REC and k**. Compute the mean gain over all
reassignments preserving each such cell's late count, leaving pure
cells fixed and using the saved forecasts. Report how much of the
original gain survives in expectation. No new forecast or threshold.

**Count correction after [review](https://github.com/DenisSergeevitch/whales2human/pull/1028#pullrequestreview-6453533511), 22 December 2026.**
The first tick had 1/113 starts after early cues and 2/43 after late cues.
Later ticks had 11/33 and 30/67. This corrects the descriptive counts
42/110, 3/155 and 30/68 to 43/110, 3/156 and 30/67 respectively.
All 256 decisions, forecasts, controls and the verdict are unchanged.
