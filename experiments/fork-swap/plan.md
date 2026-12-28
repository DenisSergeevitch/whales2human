# Does a fast opening predict extra descent by Fork on a different day?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method test for
[T01](../../theories/current/dive-intention.md), [listener guide](../../theories/current/listener-summary.md).

[#14](../../theories/current/paired-descent.md) found the descent already
under way on 31 March, and [#26](../../theories/failed/listener-tempo.md)
studied Fork's reply delays on 19, 26 and 31 March 2015. On these same
encounters a signal specific to this moment should forecast Fork's next
depth better than both continuing her speed and substituting an earlier
day's opening at the same dive stage. [#3492](../../theories/failed/paired-residual.md)
shifted timings within tag, potentially changing stage. Here keep the actual
recipient, decision, ongoing movement and today's context fixed. Only exchange
the pace flag. Shared dive routine could make another day's flag just as good.

## Identity before movement

Use Fork, adult 5151, the three-date listener in #26. [Tønnesen et al.,
S196T](../../SOURCES.md#s196t-tag-inventory) identified adults by fluke
markings and list Fork on each date in Table 1 (PDF SHA-256
01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf).
For the file join require the independently recomputed two-camera
[photo/dive matches, section 2](../tag-names/second.txt) to name 5151
with three of three lifts on each file, outside the coda assignments.
This reuses [#2858](../../theories/current/tag-names.md), not a new photo
fit. One camera alone leaves 085a open. Repeat without it. TBB's 119b was
unresolved. No identity by role, pulse or synchrony. No precise camera
clock needed. Shared descents can fool the file join.

| Date in March | B and estimated worn seconds from zero | Keep together |
| --- | --- | --- |
| 19 | 078a 35538 | 078a,b,c |
| 26 | 085a 34153 | 085a |
| 31 | 090b 32423 | 090a,b,c |

Group all S01, S19A, S06 and photographic views of each date. Only S01
dialogues and S06 v2 pressure for B enter forecasts. [Versions](../inputs.sha256),
[wear bounds](../behaviour-labels/deployments.csv), [faults](../../tools/known-faults.csv).
Use the first MAT array p only, checking the release catalogue hash against
the complete-file pin and recording the exact range and its own hash. I read
the reports above, #1456, #169, F05 and data headers, including the first
faulty pressure samples, before this plan. No new scores or reserved dates.

## Forecast and comparison

* On each B file use every S01 REC with that tag prefix. A is provisionally
  a numeric role >1 on B, never a personal ID. Use the first five listed
  clicks from TsTo plus four successive gaps, each at least 15 ms. Reject
  any other row's listed click on B within 2 ms inclusive of these clicks
  up through click five only. Use all rows across segments for that check,
  through nClicks or the available 28 gaps. Use decimal seconds.
* At arrival five, fast means span <0.5 s as in #14. No completion or reply
  information. Sensor sample zero at zero, no inter-tag clock adjustment.
  Floor times to 10 Hz. Depth is median of ten samples ending there.
  Require the whole interval from 16 s before first through 5 s after fifth
  inside [30, worn end minus 30) seconds, finite, excluding tick 39991
  on 078a. These buffers skip initial pressure faults. No angles. Exclude
  missing coverage separately by pace. Thin greedily by fifth time then
  CSV line (header 1), accepting at least 10 s since last accepted decision.
* Project the preceding 5 s change for another 5 s from decision depth,
  clipping forecast depth at zero. For fast add 1 m before clipping, else
  leave unchanged. This tests an extra 0.2 m/s, the size of the movement
  warning in [#2](../../theories/current/one-minute-departure.md). Score
  absolute error in metres against the median at +5 s. Also report holding
  current depth. The cue must improve on all alternatives.
* For each target in chronological order take one unused donor from any
  earlier date only. No donor reuse across targets, though a target can
  later donate. Match stage at the tick strictly before click one. Use
  depth ≤10 vs >10 m crossed with trailing five-second speed below −0.2,
  within [−0.2,0.2] or above 0.2 m/s. Require depth difference ≤3 m and
  speed difference ≤0.4 m/s (#14), and equal presence of listed wearer
  starts in [first−10 s, first). Among matches minimize absolute depth
  difference / 3 plus absolute speed difference / 0.4 then source line.
  No match means abstain. Substitute just the donor flag. No matching on
  pace or outcomes. Report all matches, differing flags, misses, and
  whether even one opposite flag was available before removing used donors.
* Average within target date then equally across represented target dates.
  Require lower error on each of 26 and 31 March than all three comparisons,
  also after moving the forecast, history and outcome together 10 s earlier
  as a placebo the actual gain over sham must exceed the placebo gain on
  each date. Keep the same pairs and flags for this placebo. A tie or loss
  fails the forecast, no discordant flags means no test of substitution.
  Show excluding each date with matching redone, and redo moving pressure
  by ±2 ticks throughout as sensitivity, not a bound on clock error.
* As a separate retrospective attribution check redo thinning and matching
  restricted to unambiguous duplicate views in the dialogues section of
  [#3074](../../tools/coda-pairs.md). Require exactly one counterpart
  on both ends, role 1 there, same first four gaps within 2 ms each,
  same fast flag. Use the same competitor screen on both tags. Report
  row IDs and observed onset offsets. Links use later information and
  are never live features. No inference of direct paths, hearing or
  source identity from the catalogue. Unknown delay, echoes, masking,
  shared environment and attachment remain alternatives.

## What this can detect

Two target dates share one animal and possibly a donor day. Even treating
date signs as independent gives a best one-sided probability of 1/4.
This tests whether the control changes predictions and defeats the fixed
rule on these records only. No absence claim or progress check. Verify
the score and pair IDs with a second implementation and test that later
clicks cannot change the primary prefix. Run python3 -I experiments/fork-swap/check.py
with the directory of inputs as its sole argument.
