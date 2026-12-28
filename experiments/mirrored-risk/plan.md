# Does the earlier onset still win if every sequence runs both ways?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· exploratory calibration on spent annotations, before scoring

[T-865](../../theories/current/lead-placebo.md) by @YevgeniyMovsesov
compares the conditional rate of a tag wearer starting a coda after
another voice started one with the rate when the other voice starts
later. Reuse those Dominica dates. If the score measures an arrow
of time in **marked onset sequences**, fitting a panel containing
each sequence and its exact time reverse should erase the distinction.
I predict an earlier-onset advantage remains even with *exactly
balanced exposures at the observed starts* because comparison moments
approach the next start and follow the previous end differently.

Known before scoring: the 1.57 ratio and 959 starts of T-865, the
[uncertainty audit](../../theories/current/lead-placebo-interval.md),
the changed controls of [#740](../../theories/current/onset-direction.md),
[#909](../../theories/current/lead-window-bounds.md) and
[#1715](https://github.com/DenisSergeevitch/whales2human/pull/1715),
and [#2369](https://github.com/DenisSergeevitch/whales2human/pull/2369)
on reversing other timing scores. I checked the [joining guide](../../theories/current/joining-summary.md),
faults, logs, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
I have used a subset of paired marks in a link audit. This tests a
different property of the risk comparisons. No new direction scores seen.

## Inputs and clocks

Use the 3,933 rows of [S19A](../../SOURCES.md#s19a-retagged-deployment)
(DSWP recordings, Assayag, Gero, Paradise and Diamant 2026,
`aab40e2`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
No other input. Group tags by the numeric day in their name. The 14
distinct days of year here map to 106,114,119 in 2014,
061,078,085,090,091,097,100 in 2015 and 103,115,133,134 in 2016,
matching the project panels without the S01 date join. Keep all views
together. All dates and overlapping S01 annotations spent, recurrent
whales possible, no training split or replication.

Build two separate copies of each tag. In the second negate every
`TsTo`, keeping the marks describing each coda, including its
within-row intervals, unchanged. This reverses **onset times**. It
does not reverse the sound. Rebuild everything below on each copy
with no join between clocks.

### Reconstruct [#737](../wearer-join-plan.md) and [#865](../lead-placebo-plan.md)

* On each tag B means Focal 1, A pools 0. Blank roles on sw133b supply
  only duplicate checks. Sort by onset then source line from 2.
  Use exact decimals. From the onset add the first nClicks−1 ICIs
  in order up to 40 gaps, stopping before missing or nonpositive
  values. Reach is the last known click. It is the end if all clicks
  are known and nClicks ≤40. Flag both rows of each cross-tag pair
  on a date with at least one B, equal click count, equal usable gap
  count and all corresponding gaps within 2 ms.
* Cluster a tag's rows, starting anew when the next start exceeds the
  running maximum reach by more than 30 s. An A without an end blocks
  the closed seven seconds from its reach. From each complete B's end
  E, exclude flagged B or any flagged span [start,reach] touching
  [E−60,E], next B at or before E, or E blocked. Follow up to the
  earliest of E+60, cluster maximum reach, next block start and next
  flagged start. A next B in this cluster at or before the limit ends
  follow-up and counts as an event if unflagged. Drop nonpositive
  follow-up. Times in seconds.
* At each event elapsed time e, include every interval on that tag
  and copy with follow-up ≥e, evaluated at its own t=E+e. In the
  original fit use indicators of A starts in (t−1,t] and (t,t+1],
  an A end in (t−2,t], then log(1+count) for A ends in (t−60,t−2],
  A starts in (t−60,t−1] and complete unflagged B ends in (t−60,t].
  Use all A rows for starts and all complete A for ends. Maximize
  sum of event linear score minus log sum exp over its comparison
  set, minus half the squared coefficient norm, Breslow ties. Newton
  from zero, maximum absolute step <1e−10 within 100 iterations.
  Before new scores require 1,002 intervals, 959 events, 262/272
  exposed and the earlier/later hazard ratio rounded to 1.57.

## Paired test and interpretation

For primary and paired checks, keep only events whose target B source
line occurs as an event in **both** orientations. Keep all original
risk-set members at each retained event's elapsed time, without
requiring that those other intervals end in a paired event. Compare
strictly open windows (t−1,t) and (t,t+1), excluding ties to make
event reversal exact. Fit both orientations together, half weight
per copy, same penalty. Primary model uses just those **two**
indicators so only comparison sets can distinguish direction.
Report R=exp(earlier coefficient minus later). The design prediction
needs R ≥ sqrt(1.57), half the earlier study's log contrast, R>1
after every single-date omission and ≥100 paired starts on ≥6 dates.
Less support is inconclusive, otherwise failure of any condition
refutes that target. A smaller positive asymmetry is descriptive.
This is a deterministic property of the table, with no exclusion of
an animal response. No power or progress claim.

Report exposures at events and expected totals with equal weights
within each risk set. Evaluate the earlier-minus-later score at the
optimum constrained to equal coefficients. Verify pooled fit using
an independent calculation and check that adding each risk set's
exact cue-column swap at half weight yields R=1. Also fit separately
by orientation, restore all six columns in the paired model, use
open 0.2–1 s windows, omit both clock-gap days (078 and 091), and
remove A rows sharing any click within 1 ms of any B on the tag
from both cue lists alone. Keep the primary risk sets for these
sensitivity fits, except dropped dates.

A recorder may miss, split or duplicate sources. Strong echoes,
loudness-based Focal credits, clock gaps, incomplete coverage and
onset ties can all affect eligibility. No absent annotation proves
silence. The later cue is deliberately unavailable at t. This tests
the timing comparison, without claims of verified animals, perception
or movement. Reproduce from root with
`python3 -I experiments/mirrored-risk/score.py S19A.csv` and
`python3 -I experiments/mirrored-risk/check.py S19A.csv`.
