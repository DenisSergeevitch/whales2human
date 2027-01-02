# Is there still a lull after a series of slow clicks has ended?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory measurement on reused records.** I expect a smaller
share of active hunting directions in the first clean 30 s after a
marked series than at a paired time in the same file. I expect the
test below to detect suppression of one direction in ten at least
80% of the time. Either prediction can fail. No new encounters.

I have seen the results of [T-2038](../../discoveries/slow-click-listeners.md),
[T-3274](../../theories/current/slow-click-summary.md),
[T-3946](../../theories/current/quiet-baseline.md),
[T-4217](../../tools/onset-bench.md) and [T-4582](../../tools/onset-state.md).
T-4582 matches the minute before onset in comparison G. Matching
that total can fail if the *last 15 s* matter. T-2038 and
[#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105)
also examined prompt changes. [T-2874](../../theories/failed/slow-cue-forecast.md),
[T-3105](../../theories/failed/slow-click-activity-clustering.md)
and [T-3806](../../theories/current/slow-angular-paired-response.md)
used late windows to forecast activity from cadence or rank two
directions. Here compare an actual ending with a hypothetical ending
of the same duration, allowing selection by both earlier windows.
This asks about persistence **past** the last listed slow click.

## Seen before scoring

The nine [T-2038 tables](../slow-listeners/) by @abarsegov at
[5de692c](https://github.com/DenisSergeevitch/whales2human/tree/5de692c7a38cd3bc88d0163753409a0d8117b2a2/experiments/slow-listeners)
come from [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks),
Northeast Channel, University of New Hampshire and JASCO Applied
Sciences, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12).
Take `recordings`, `bouts` and `listeners` for each season.
Use 2022 (AMAR511) with the 2024 table (AMAR370 through 2025)
as the main set. Keep 2023 (AMAR700) separate as a diagnostic.
These labels refer to tables, no dates here are fresh confirmation.

I inspected the file lengths, bout times, presence and number of
listener rows, dates and nearby file times. No listener click-count
or pace series was decoded for this study before the plan. I tried
time between blocks of 0, 30 and 60 seconds. The main set allows
248, 234 and 213 paired files respectively. Take **60 s** to put
the later history at least 95 s beyond the earlier marked ending.
Earliest paired file per UTC date leaves 130 dates, 47 weeks and
318 directions, all in 533 s files. On 67 dates the comparison
comes first. Shifts span 200–260 s. On 2023 there are 54 dates,
23 weeks and 131 directions. Geometry and eligibility have therefore
influenced design. Neither an earlier-only comparison nor a failed
power check will be used to rescue the primary rule.

## Which starts can trade places

1. Take recordings with exactly **one** listed bout and at least
   one row with `who=listener`. Use the listed directions as a
   single vector per file, without picking likely responders.
   [The detector](../slow-listeners/slow.py) separates usual clicks
   from the slow caller by bearing and requires at least 30 clicks
   and 20 qualifying intervals over the file. The labels, series
   duration, and even the fact of an ending depend on later sound.
   This is a retrospective contrast, conditional on that selection.
   No real-time forecast, distance, identity or audibility is known.
2. Use full 5 s bins from file start, numbered from zero. Let
   L = floor(seconds/5), i = floor(begin/5) and
   q = floor(end/5) − i + 2 from exact printed times. A candidate
   at index k shifts **both** ends by 5(k−i) s, preserving duration
   and sub-bin phase. Within its block use half-open ranges.
   The history is [k−13,k−1), the protected interval [k−1,k+q),
   the outcome [k+q,k+q+6). The last history bin ends at least 5 s
   before onset. The outcome starts over 5 and at most 10 s after
   the listed ending. No rounded onset step is read as history.
3. Candidate indices run from 13 through L−q−6. If i is outside,
   abstain. For M = L−q−18 candidates set
   h = max(ceil(M/2), q+31). Pair i with i+h if possible, otherwise
   i−h if possible, otherwise abstain. This pairs back in one step.
   It leaves at least twelve unused bins between the two entire
   blocks. Short files, long bouts and middle starts can lack a pair.
   Do not shorten a bout or move a boundary to get one. A response
   lasting longer than the protected horizon can still spill into
   the later history.
4. Use the earliest paired file on each UTC date by start timestamp
   in the recording name. The pair and date choice are unchanged on
   exchanging the two slots with the roster and duration fixed.
   All earlier/later files and all directions of that date stay
   together. Never join files. Among the main selected files the
   nearest recorded neighbour is at least 667 s away from the file
   edge. At 38 of 130 there is another marked file within 45 minutes
   by start timestamp, and 43 have entries at all of ±20 and ±40
   minutes. Gaps or unmarked files do not certify silence.

## Quantity, timing rivals and decision

Read each character of `clicks_in_5s` as a base-36 count.
Active means at least two detections. For each slot count the active
direction-bins in its six outcome bins. Use the actual count minus
the paired count, summed over dates, divided by six times the total
number of directions. A negative value favours a lull. **One
assignment per date** swaps the whole vector. Report the equal-date
average as well. Use UTC weeks floor(unix start seconds / 604800).
Give the primary contrast by season and leaving out each week.
Show the 2.5th and 97.5th percentiles of 9,999 whole-week resamples
with replacement, NumPy default_rng(4910), linear interpolation,
recomputing the ratio. This interval describes sampling variation.

**What would make a swap fair?** Conditional on the selected files,
the unordered pairs and the direction activity under no effect, the
probability that the *lower-count* slot is marked need not be 1/2.
For slot k define m and s as the fractions active over all its
directions in the 12 history bins and in the last 3 of those bins.
Let R = 0.60 |m₁−m₂| + 0.41 |s₁−s₂|. Bound the conditional odds of
either slot being marked versus the other by exp(R), **even given
earlier dates' assignments**. This includes log odds linear in these
two variables with absolute coefficients at most 0.60 and 0.41.
Those are scales from the separate T-4582 fits on the main seasons.
They are assumptions here. The time alignment and roster differ.
Unseen changes of state, call detectability, length selection,
within-file trends or persistent coordination between dates can
violate the bound. Pair symmetry alone gives no randomization.

For a date with absolute count difference d, award d if the marked
slot has fewer active bins, zero otherwise. The upper tail of the
sum at the observed value under independent awards with probabilities
p = exp(R)/(1+exp(R)) bounds the chance under the stated null.
Sequentially couple each award to a fresh uniform at its conditional
probability and at p. The latter dominates on every date. Include ties
in the tail and ignore d = 0. Use exact integer convolution with p
rounded **up** to millionths. For exp(x) use terms 0 through 12 of
the series plus term 13 divided by (1−x/14), an upper bound here.
Also show R = 0 and twice R. Verify signs, supports and tails
independently. This does not cover arbitrary common states.

**Primary rule.** Require ≥300 directions and ≥12 weeks as in
T-2038, one-sided bounded p ≤ .025, a negative contrast in both
main seasons, after every single week deletion and on dates with
an earlier comparison. As a lead control repeat the tail for the
change from first three to last three history bins, actual minus
paired. A lead drop at bounded p ≤ .025 defeats the prediction.
Otherwise any unmet condition leaves the prediction unsupported.
The earlier comparison alone cannot be permuted because the real
slot then always comes last. No response or absence claim follows.

## Masking and what could this study detect?

[T-2827](../../theories/current/slow-click-beat.md) measured loss
near slow clicks. [T-4442](../../theories/current/slow-inserts.md)
showed a later sound hiding an earlier detection. Erase every
active bin of the actual protected interval, then instead set
them all active. Require both histories and both outcomes unchanged.
For comparison show what those edits do to bins [i+1,i+4), the
prompt 15 s, against the corresponding paired bins. This is a
counterexample to using the prompt comparison uncritically.
It bounds neither detector drift nor full-file selection.

Report contrasts separately for duration ≤60 versus >60 s,
excluding files with another marked file within 45 minutes, and
for directions with ≥30 clicks in full bins and ≥7 nonzero full
10 s pace bins before the earlier protected interval. Each positive
pace bin guarantees at least three distinct qualifying intervals
([T-4394](../pace-certificates/README.md)). This last check protects
the count thresholds at a fixed bearing only. Give counts even
if support collapses. No subgroup can substitute for the main set.

With all unedited paired outcomes fixed as backgrounds, reassign
the marked slot once per date, either uniformly or with log odds
0.60(m₁−m₂)+0.41(s₁−s₂) for the earlier versus later slot. Also
try the negative of those log odds. In the assigned slot suppress
all six outcome bins independently for 0%, 10% or 20% of directions.
No changes elsewhere and no re-detection. Use 2,000 trials per
scenario on the main set. For seed 0 through 1999 use NumPy
default_rng(seed), draw one uniform per date in time order, then
one per direction in date and table order. Reuse those uniforms
across scenarios. Recompute differences and bounded tail for every
trial. Floating convolution is sufficient here, checking close
decisions against integer results. Report the tail rule alone and
the full primary rule. More than 4% alarms at zero suppression in
any scenario fails calibration. Fewer than 80% full detections at
10% suppression in any scenario fails the sensitivity prediction.
These are changes in detected activity on selected directions.
Even high power here cannot establish that a whale heard a signal.
