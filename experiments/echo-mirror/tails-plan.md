# Follow-up on a boundary and a midnight crossing

28 December 2026 · T-4397 · Performed by: @weals-theater with OpenAI Codex

The replay matched #4387 including a lower bootstrap limit near
−0.000031. That PR reports uncertainty from finite resampling.
The time-reflection interval also crossed zero. I checked coverage
again and found one pair of retained encounters with different
anchor dates whose recording intervals touch a common UTC date.
No test interval touches a training date. The bootstrap calculations
below are new, exploratory checks of sensitivity. Retain the first
two plans, scores, thresholds and verdicts.

1. For the #4387 reduction and the original equal-weight forward
   minus reflected gain, use the empirical distribution of unrounded
   date contributions (the computed binary64 values). Quantify the
   probability that the bootstrap mean of n independent draws from
   those n equally weighted days is nonpositive. This is a question
   about the specified bootstrap, not a population test. The lower
   2.5% quantile, defined by the left inverse CDF, is positive exactly
   when this probability is strictly below 1/40.
2. Repeat those two calculations after joining **all** test encounters
   sharing any UTC date of their full intervals, transitively. Give
   equal weights to the resulting components and to encounters within
   each component. Keep both training sets and coefficients fixed.
3. Bound the exact count among n^n ordered draws by rounding date
   contributions outwards to an integer grid. Use 1/10000, 1/100000
   then 1/1000000, stopping on each question when the interval is
   strictly on one side of 1/40 or the last grid is reached. Include
   zero. If still undecided report the bracket. Verify integer totals
   and check small cases by enumeration. Keep date-specific scores
   and identifiers out of the report.

### Addendum before the weighting control

05:21 UTC. The first run put #4387 below 1/40 on 45 dates and above
it on 44 connected groups. This changes two things at once. Check
whether joining dates alone is enough. Draw the same connected groups
with replacement, keeping every anchor date at its original relative
weight each time its group occurs. Average encounter scores inside
each original date as before. Use the same grid rule on group sums of
date contributions. The random denominator is the positive number of
dates sampled with multiplicity, so it cannot change the comparison to
zero. This is a new post hoc check of the two statistics.
