# Could a regular recorder interruption hide a required coda start?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

An exploratory falsification on reused data. [T-4557](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary/README.md)
requires a missing start in each of 16 windows on 2 March 2015
at its 239-insertion minimum. Window 9 lasts 1.4731 s. It has no
complete clip and no listed search click on 061b. These facts,
the other coverage checks and [T-4932](https://github.com/DenisSergeevitch/whales2human/pull/4932)
are known. No new periodic counts have been computed.

[Johnson's D3 guide, p. 5](https://soundtags.wp.st-andrews.ac.uk/files/2013/01/d3xmlfiles.pdf#page=5)
describes bypassing all hydrophones to check self-noise. Its example
lasts ten seconds and the text mentions roughly hourly checks. It
also describes a file change expected to preserve samples.
[Jacobs et al.](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=5)
and [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z)
identify DTAG3 in the Dominica campaign. We found no per-file
configuration establishing this setting, duration or schedule on
these six tags. Test a concrete alternative to interpreting gaps in
the list as pauses in hunting. This cannot establish what the tag
did, or exclude an isolated outage, another period or lost time.

## Primary test before scoring

**Prediction.** No schedule below could interrupt even one point of
window 9 on sw15_061b while fitting the listed search clicks in
other hours of this deployment. One admissible example defeats this
prediction. A surviving outer interval without an example leaves it
unresolved. Never infer silence or the existence of a missing start.

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [S19A](../../SOURCES.md#s19a-retagged-deployment) with the
[versions, window numbers and 16 required ranks of T-4932](https://github.com/weals-theater/whales2human/blob/372951cd8e3af4ad3c32a49ee0026662495c63f9/experiments/window-clocks/plan.md#inputs-and-units).
Recreate all 32 windows. Analyze distinct *sss* on each tag. No z,
no TagOnTime, no depth fitting. S19A is a separate check with distinct
listed starts of codas with at least four clicks and all intervals
present and positive. Both lists can use the same sound. Use nominal
elapsed seconds on one tag. Allow a constant difference up to 5 s
between the tables, with no clock jumps. Do not join across tags.

1. Let c be the nominal center of one **ten-second** interruption
   in search-list seconds. All other centers are c + kP with integer
   k. Allow P anywhere in [3599.82,3600.18] s, a 50 ppm stress,
   and a separate displacement within ±1 s on every occurrence,
   including k=0. To touch W=[l,u] on the coda clock, c must lie in
   [l−11.001,u+11.001], allowing half-width 5, jitter 1, table offset
   5 and mark error 0.001 s. Endpoints touching count as possible.
2. Freeze the support before excluding marks or planting gaps. Let
   [a,b] be the **full** proposed c range and [L,H] the full period
   range. Use occurrence k only if the entire closed interval
   [a+min(kL,kH)−6, b+max(kL,kH)+6] lies in [first listed time+0.001,
   last listed time−0.001] of that list and is disjoint from the
   closed guard [l−1800,u+1800]. Touching the support edge qualifies.
   Touching the guard disqualifies. Ignore all marks in the guard.
   This choice applies to every subcell of this test. Require two
   other occurrences for a verdict. Allow **one** spurious search
   mark per interruption and 1 ms error per mark. A mark exactly on
   an interruption boundary can escape. For the coda list alone use
   its own span and [a,b]=[l−6.001,u+6.001], no table offset and
   no spurious starts. Do not pool votes.
3. Partition the whole period range into 36 closed intervals of width
   0.01 s. In one cell centered on p, any mark strictly inside
   c + kp ± (5−1−0.001−0.005|k|) falls inside the interruption
   regardless of allowable shifts. For radius r given by this
   expression, two consecutive marks x ≤ y forbid the **open** range
   (y−kp−r, x−kp+r) of c. For codas use x=y. Ignore nonpositive
   widths. Cover the full candidate range by the union, retaining
   singletons. Exclude only if every period cell is covered. Use
   exact decimal or integer arithmetic. Check by an independent
   interval or sweep implementation.
4. For any survivor try cell centers and ends and surviving phase
   endpoints and midpoints. Test the actual periods by direct
   intersection with the allowed jitter range on each occurrence
   and the required contact with W at k=0. If necessary split cells
   further without changing tolerances. Report one explicit
   schedule where found, in seconds relative to W, and whether it
   also clears the ignored hour. A passing witness for the primary
   screen need only satisfy its stated constraints.

## Challenges and controls

* Tabulate all required and other windows separately. Repeat the
  search allowing one **whole** other occurrence to fail. Repeat
  with just the inner marks of runs of at least nine consecutive
  detections with all gaps in (0.2,3) s, dropping the first and
  last mark of each run. This reduces reliance on isolated marks.
  Compare periods centered on 3540 and 3660 s with the same
  ±0.18 s range. Shift control windows by ±3600 s as well as
  ±60 s. Moving by one period retains almost the same phase but
  changes which hour is hidden. It gives no independent replication.
* As a separate check on two other dates, 29 April 2014 (119a/b)
  and 31 March 2015 (090a/b), put the phase origin t₀ at the first
  listed search time on that tag plus 12 s. Search the closed range
  [t₀,t₀+3600.18], covering every phase for every allowed P. Include
  k=0 and all later cycles passing the full-range support test in
  step 2, with no guard. Require at least two cycles. This origin
  uses neither a chosen gap nor another tag. Also test 061b/c this
  way. A schedule absent on one tag cannot disprove
  it on a different tag. Report per tag and date. Remove either
  comparison date in turn. These dates overlap the [T-4599
  movement comparisons](../gap-order-depth/transfer.md).
* Test for a **positive predictive pattern** separately. On each
  search list take the first three complete cycles on this last
  grid (k=0,1,2). At exact P=3600 use only those three to propose
  a phase in [t₀,t₀+3600]. Apply step 3 with zero period half-width.
  From the widest surviving connected interval choose its midpoint,
  earliest on ties. Abstain if fewer than three cycles, no survivor
  or width over 30 s. Freeze the phase. At later complete cycles
  require at least eight marks in each closed flank 6–21 s from the
  center to call a trial active. Compare at ±60 s on common active
  cycles with all three pairs of flanks in support. Require at least two active trials, at most one mark
  in the inner ±3.999 s on every trial, and strictly fewer passes
  at both shifts. Demand this on 061b and on at least one other
  date before calling it a recurring pattern. Report every
  contradiction even outside active trials. No biological p-value.
* Check any such pattern against S19A using one constant offset
  in [−5,5] s and allowable jitter. No S19A list for 061c. Report
  whether any predicted times have independently synchronized
  waveforms. [S07 clips](../../SOURCES.md#s07-wham-clips) on 061b
  use an inferred S19A alignment. Treat any overlap as a lead only.
  Without file boundaries and device logs, file changes, annotation
  schedules, recurring dive phase and self-noise checks remain
  confounded. [D3 cue metadata](https://github.com/animaltags/tagtools_matlab/blob/19c4f38abd376cd2e16b1928091e874e30863a55/tagiofuns/get_d3_cuetab.m)
  and XML AUDIO MUTE events would distinguish a file switch, zero
  fill, missing samples and a hydrophone bypass.
* Plant missing intervals by deleting marks in copies of each
  search list, preserving original endpoints for support. Center
  on W9's midpoint on 061b and 900 s after the first search mark
  on each tag. Use 3600 s without jitter and both extreme periods
  with +1 s jitter at even k and −1 s at odd k. Within each open
  ten-second interval keep only the earliest original mark if
  present. Keep exact boundary hits. Apply also to negative k
  within the record. No planted schedule may be excluded. Report recovery
  by the predictive rule, failures and inactive windows. Test
  exact endpoints, one versus two interior marks and an
  incompatible dense list. Never change the rule after a miss.

Local copies only. Publish no source rows, original event times
or audio. Report clock uncertainty, reused encounters, absent
coverage and all failed controls.
