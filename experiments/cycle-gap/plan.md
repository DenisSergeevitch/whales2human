# One forecast between successive starts

26 December 2026 · @weals-theater with OpenAI Codex · exploratory timing audit

[Parent #3212](https://github.com/DenisSergeevitch/whales2human/pull/3212)
credited eight distinct FORK starts ten times in the three-slot arm on these
same Dominica dates. If a third local slot predicts postponement beyond
the wearer's own timing, a half-second delay should improve its forecast
even with one opportunity per preceding wearer start and intervening
calls allowed. Another slot could simply take the next turn or move
the origin of a sliding window.

## Known evidence

The two FORK entries, five early starts and both pairs of proportions
are known. [#3047](../../theories/current/third-entry.md) and
[#3048](../../theories/current/third-phase.md) studied entries and
timing support. [#1276](../../theories/failed/crowd-pause.md)
compared pauses at focal endings, and
[#1637](../../theories/failed/three-cadence.md) forecast who wins.
Here the target is elapsed time to the next marked slot 1 even if
another number wins, scored once for each preceding start. See
[shared rhythm](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
No pause-after-end or causal joining claim. No new animals in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
verified as independent views of these trios.

## Frame

Use the pinned inputs of [#3212](https://github.com/weals-theater/whales2human/blob/a28b8d61c77dd88da9f9b1b48991bea30920cd23/experiments/turn-clock/README.md#reproduction)
except S58B and bouts.csv. S19A all 14 dates in 2014–16, S01
dialogues as an alternate view grouped by REC, S01 catalogue to date
tags by modal date among matched codaNUM2018 as there. S06 via
T-1632 deployment bounds only. All dates spent, no training or holdout.
FORK (5151) tags sw078a, sw085a, sw090b, 19, 26, 31 March 2015,
are primary. Other tags are a scope check, with same-date views
kept together. Slot 1 (B) is a local label, X any other slot.
No claim any slot is an independently located source. Clocks in
seconds on one recorder. No estimate of propagation, detection
delay, movement or confirmed hearing.

Within tag × REC × Bout for S19A (tag = first six REC characters
for S01, no Bout there), use TsTo then source line. At an X onset t
require a unique time on its tag, deployment on <= t−7 and t+4 < off,
and exactly one or two distinct other slots in (t−7,t), including
B. Their latest times must each be unique in this block. Count X
itself once to give two or three slots. Singletons allowed. Do not
inspect eventual length. Keep the **first eligible X per latest B**
regardless of arm or outcome, including terminal B. No substitution.
Also flag X never previously marked in the block. As a bridge to
#3212, repeat FORK tallies for all qualifying X with at least three
marked clicks (successive positive ICI, up to nClicks) and for
the first of those. This retrospective screen is for replay only.

## The clock

At t use B onsets in this block from deployment on to strictly before t.
Take the last five completed adjacent B–B intervals, or all if fewer.
Keep durations strictly greater than age t−last B. Predict median of
the remaining durations minus age, capped at four seconds (average
middle two for even N). No survivor means a two-second forecast, the
midpoint of [0,4]. Compare to constant two and to the most recent
survivor minus age, also capped and with the same fallback.
Compare the clock with itself plus 0.5 seconds, capped at four.
The delay is fixed from the 500 ms diagnostic of #3212, no fitting.
Record the number supported, and report a supported-only check.

Y is min(4, next B onset minus t) in this same block, four if
no B mark by the deadline. Count as a return if marked by t+4
including equality. Count next if the first onset after t is such
a B and untied. Four scores the *catalogue*, never silence. For
truncated blocks with no return and last onset L < t+4, vary Y
from L−t through four. Bound the change in absolute error at both
ends, independently by retained interval. Interior gaps remain
unresolved. No exclusions based on a later mark. Rebuild with S01.
For assignment sensitivity on S19A flag a missing Focal at X or any
start in the prior seven seconds, or a click within 1 ms inclusive
between X and either the latest B or the first B return by four
(reconstruct as above). Omit flagged decisions without replacement
as a retrospective diagnostic.

## Score and challenge

Mean absolute error in seconds. Gain = error of clock minus error
of delayed clock, within three-slot decisions. Report two-slot
gain as placebo and the difference (three minus two). Equal weight
per date with both arms, equal decisions within arm and date.
Show raw groups, mean Y minus clock, and leave out each date.
Report FORK separately. For the wider check use all tags including
FORK, and omit 2 March 2015 explicitly. The reference clock must
beat constant two and the most recent survivor pooled across both
arms on the comparison dates (equal dates, within-date equal rows).
Require at least two comparable FORK dates, three-slot gain >=
0.1 s (one fifth of the stipulated delay), strictly positive
gain and advantage over placebo on each date and under endpoint
bounds, and positive gains and advantages in S01 and supported-only
and assignment checks on those dates. A nonpositive primary gain
fails the specified forecast. Missing support or conflicting checks
leave interpretation open. No inference of absent listener response.

Activity control. Within block, group retained decisions by number
of non-B onsets in (t−7,t) and floor(age in seconds). In strata
containing both arms, compare three-slot mean gain to its expectation
if the same number of three-slot labels were placed uniformly in
the stratum. Weight by three-slot count. Show movable support and
ties. This measures how much placement can matter, not an exchangeable
whale null. Do not use a nominal p-value.

## What could this study detect?

No independent trio dates. This audit can resolve duplicate credit,
which direction a fixed delay moves error, and sensitivity to the
selector, even if no behavioral effect can be tested. A 0.5 s
shift can improve an individual absolute error by at most 0.5 s.
For FORK, also enumerate attainable two- and three-slot success
counts selecting exactly one eligible X per B, with arbitrary
hindsight, including failures. Report sharp extremes of the
three-minus-two rate separately for next and return at each date
and pooled for 19 and 26 March, excluding selections missing an arm.
Track intervals with multiple X, arm changes and changed deadline
outcomes. These bounds are algebra, not forecasts or confidence
intervals. Compare first-only and all-window scores. Rebuild primary
counts and errors independently from raw files and check that
dropping future starts does not change the issued forecast.

Run from root with Python 3.12 and the original files under D:
`python3 -IB experiments/cycle-gap/score.py "$D"`. Keep raw files private.
