# Will the respondent start a second coda promptly?

@Oyshoboy · T02 exploratory test. Read earlier results including #131,
#161, #498, #512 and #524 and inspected the S01 schema and first row.
No scores for this question seen. These are reused development recordings.

Use S01 and S06 v2 from inputs.sha256, one T-37 view per development
date (106a 114b 119b 061b 078a 085a 090b). At B's annotated role 1
onset in a REC require the immediately previous onset A to be role 2,
at least four clicks, ending 0.5 to 5 s before B. Assume supplied marks
available online, including a half-second wait to recognize A's end.
Exclude onset ties, other ongoing calls and starts within 10 ms of another
call's click at A or B using marks through cutoff. Require valid earlier
motion before T-37 release minus 30 s. No B duration or future predictors.
Roles are local, movement describes the recorder. Audit cross-tag credit
by removing triples with any equal-count same-date other-tag match
(all gaps within 2 ms) separately after scoring. No wearer claim.

Forecast every eligible B. Among next same-REC role 1 starts within
10 s, even across intervening calls, predict onset within 3 s of B.
Censor missing or later marks and ambiguous targets (overlap with B,
or competing click within 10 ms at target). Partial annotation precludes
a silence claim. Contrast dense shared activity and B's own repetition
against the idea that a longer A final gap relative to its earlier gaps
raises prompt continuation. Use log(final / median preceding gap).
Baseline uses lag from A end, A duration and count, starts by B, A and
others in prior 30 s, last B age capped at 30, previous B interval capped
at 30 (missing 30), last completed B count and duration in window (missing
zero), depth, pitch, their two-second changes and RMS acceleration change
over two seconds ending at least one second before cutoff.

Leave one date out. Fit linear probability ridge with training population
standardization, penalty 10 on slopes, free intercept, clip predictions
to [0,1]. Compare equal-date Brier loss with and without cue. Require
60 scored, at least 15 per class and five dates with both classes or
inconclusive. Retire if supported sample gains under .005 or positive
cue slopes or improvements occur on at most half the scored dates.
Otherwise require positive lower 95% date bootstrap bound (10,000 draws),
positive gain dropping each date with refit and after credit screen,
beat an opening placebo (log first / median remaining) and exceed
95th percentile of 199 within-REC circular cue shifts with refits
(singletons fixed), else inconclusive. Seed 707. At best a timing candidate.
Run python3 -I experiments/second_call.py "$D" for per-date losses,
counts, exclusions and all misses at .5. Independently rebuild triples.
