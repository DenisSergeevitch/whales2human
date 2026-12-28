# Does an intervening start bring an overdue role back sooner?

2026-12-27 · @dKosarevsky with Codex · exploratory audit.
[#3682](https://github.com/DenisSergeevitch/whales2human/pull/3682)
saw ten B starts between A's projected and actual starts on these
same dates. Saw all ten waits (all under a second), but that
sample required A to return before half a period past its beat.
Issue at B instead. Does the [one-second joining pattern](../../theories/current/joining-summary.md)
help beyond elapsed time and comparable moments without B, once
the outcome gate is removed? This can distinguish a selection
effect from a useful timing forecast on reused marks. It cannot
establish a listener response. Unlike [#3020](../../theories/current/overdue-entry.md)
and [#1534](https://github.com/DenisSergeevitch/whales2human/pull/1534)
use starts of series, not individual clicks. Also saw #3672,
#3679, #1336 and [entry exposure](../../theories/failed/entry-exposure.md).

## Observations

Use [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
All excerpts, one tag per date in [register](../../tools/encounters.csv)
order. 2014 Apr 16/24/29 = 106a/114b/119b. 2015 Mar 2/19/26/31
= 061b/078a/085a/090b, Apr 1/7/10 = 091b/097a/100b. 2016 Apr
12/24 = 103a/115b and May 12/13 = 133a/134a. Combine Mar 31
and Apr 1, also May 12 and 13 as two adjacent-day groups.
No pooling of other tags, S01 or movement views. No split by
raw date spelling. Avoid the known clock gaps on 091a/078c
and 133b's missing focal flag. Use local Whale numbers only
within Tag, REC and Bout. No Focal, wearer identity, IPI or
cross-tag clock inference. All groups reused, no fitting.

Sort by TsTo in seconds then CSV line (header one). Keep every
mark in sequence. For quality control flag both rows of any
different-role pair in that group with any reconstructed clicks
less than 1 ms apart (TsTo plus cumulative positive ICI1–40).
Also flag ties in onset, [#2524's echo pairs](../../theories/current/second-voice.md)
at zero-based data indices 899–902, 3783–3786, 3798–3799.
Treat zero or missing ICI as padding. The screen uses full marks
retrospectively, never to skip to another onset. Repeat without
the click and echo screen, still dropping ties. Missing clicks,
echoes, resets and contradictory wearer labels remain possible.

These are #3672's screens and history rules. In view of the
[known faults](../../tools/known-faults.md), also omit the
whole of 061b (possible pooled label and incomplete clicks)
and separately omit 119b, 090b and 091b together (conflicting
wearer credits). No waveform, direct path, attachment, clock
error or independent caller guarantee. A and B denote marks
on one recording clock. Do not equate missing marks with silence.

At each A mark, estimate its period p from the median of up to
five most recent successive A start intervals through this mark,
stopping before a gap >30 s. Require at least two intervals and
median in [1.5,8] s, also for B below. Project d = A mark + p.
Abandon if A starts again strictly before d. Immediately before d
choose the most recent non-A role within 10 s as B, no fallback.
Use only B starts strictly before d. Allow intervening roles.
Exclude if either history including endpoints contains a flag.
Steady subset as in #3679 requires every used A gap within 0.5 s
of p. Report both steady if B meets its equivalent test.

## Forecast at the first intervening B

Take the first B at or after d. Require offset x = B minus d
in [0,p/2), regardless of A's eventual delay. Require A has
not started again through B. Abort on flagged B. Keep histories
frozen at d. Count earlier returns, unavailable B, flags and
unresolved A separately. Outcome is the first subsequent A
start, even with other intervening marks. Score waits in (0,10]
seconds only. Never skip a flagged or out-of-window endpoint.
The clock and case selection through B must survive changing
all later starts with quality flags kept fixed. Show the subset
where x > .5 s separately: only there is A already late by the
old threshold. Also report the ten selected by #3682 (A more
than .5 s past d but less than p/2 past d, interval <=12 s),
their complement, and the subset still before that upper bound
including near-beat A. The old gate implies a cap p/2−x on
the wait. Count caps <=1 s and compute expected within-one
counts conditional on the old gate under the own clock below.

Use #3682's lognormal interval clock for A (median p, log SD
.35), conditional on elapsed u=p+x and a mark by u+10.
Own wait forecast is the inverse CDF at the midpoint of the
endpoint CDFs minus u. Use the same with median (p+q)/2
where q is B's period, and 4.2865875 s (#3670, reused data).
For the old ten compute within-one probabilities by restricting
that same own density to waits from max(0,.5−x) to p/2−x
(p<=8 implies 1.5p<=12). No fitting or independent-trial test.

Predict that B pulls A closer. Double the own conditional
density over the first second then renormalize, inspired by
the joining guide (a simple weight, no estimate of hazard).
Use its median. Compare a mirror weighting of one half and
always predicting .5 s. Apply doubling also to fixed and
shared. Primary measure is mean absolute error in seconds
on the full scored set. Show the number within one second,
signed wins, group losses and each group omission range.

## Same delay without the entry

For each scored B, transplant x to each other eligible projected
beat of the same block and ordered roles (before B and A outcome
checks). Require x < that beat's p/2 and neither A nor B starts
from its beat through the transplanted instant inclusive.
Allow other roles. Pick the nearest beat in time (tie by lower
anchor line), reuse allowed, before checking its A outcome.
Keep the pair only if the control's first A passes the same
ten-second and flag rules. Allow later B. Compare within-one
fractions and own-minus-doubled gains at real and control times.
A gain at both may just reflect miscalibration of the clock.

Average within date group then equally over groups, also give
raw counts. Repeat excluding A within 150 ms of B (sensitivity,
not an acoustic guarantee), on steady histories, on the tag
omissions above, and retaining earliest B per block then B
strictly after the previous retained A endpoint (tie by anchor
line). Repeat with ties as the only flags. Require >=5 groups
with >=5 scores each, improvement >=.050 s over own, positive
under every omission and for x>.5, beating shared, fixed,
mirror and constant, plus greater gain and more within-one at
real than control times on >=5 matched groups. Otherwise no
candidate. Do not interpret missing observations. Reconstruct
from the CSV by a separate scan with numerical integration or
CDF bisection. Run python3 -I experiments/pending-beat/run.py
../metronome19.csv from the repository root.

## 2026-12-27 · After the primary scores

Observed 25/38 within one second, 5/13 when already late, and
13/20 vs 7/20 on matched rows. Removing waits <=150 ms cost
three date groups and reversed the small overall gain.

- Separate waits (0,.15], (.15,1] and (1,10] without changing
  denominators. Compare the same 20 pairs, including directions
  of disagreement, distinct control anchors, already-late pairs
  and omissions. Report the other 25 cases with x<=.5.
- Distinguish date mix from deleting cases by comparing all
  scores on the groups left after each timing screen with that
  screen. Also show paired gains for the already-late cases.
- A timing score can miss a change in the chance of a quick
  return. Compare squared error of the within-one probability
  (own conditional mass r, doubled 2r/(1+r)) for the main and
  late rows and controls. No change to decision thresholds.
- Bound raw within-one counts if every unresolved A were
  recoverable as a wait within ten seconds, at either extreme.
  No assumption of silence. Validate that censoring starts after
  each B leaves projections and forecasts intact (quality flags
  held fixed).
