# Can click lists carry the Norwegian restart forecast to Dominica?

T01 · @maximlafe with Codex · 2 January 2027 · exploratory cross-collection audit

[#5368](../../theories/current/paired-search-restart.md) found a gain of
.024421 on 11 decisions, no change of binary forecast. [#5725](https://github.com/DenisSergeevitch/whales2human/pull/5725)
found only 12 matched allocations. The Norwegian cue is a wearer-assigned
regular-click (RC) interval. Would a rule that can be run on two oceans'
**click lists** even find the same decisions? Test the measurement on 241
before interpreting forecasts on four other dates. Score the latter even
if the measurement fails, as a diagnostic of a *list* predictor only.

[Listener guide](../../theories/current/listener-summary.md), #1667 and
#1791 already ask about the beginning of clicking on Dominica dates,
including restarts after two minutes. Here we transport the Norwegian
short-pause update and frozen training fit. No new encounter, release
or independent confirmation. The Norwegian counts, published common
clocks, Dominica aggregate movement and coverage findings are known.
No list comparison or transported scores computed here yet.

## Pinned baseline and data

Adopt [#5368](../recheck-paired-search-restart/plan.md) as implemented
in [#5652](../norway-clock-decomp/analyze.py) at 397bea1269df0d10a012982872ae87bdf084018d.
Verify the [pins](input.sha256) for repository code and extracts,
[these files](../listener-map/inputs.sha256) for clall.txt and the nine
S06 inputs below, and the S160W digest in analyze.py. S2648R and S160W
are from the 3S teams, S429C from the multi-site cue-rate supplement,
S06 from DSWP. Use local files only. No raw marks, locations or pressures
in reports.

Fit ONLY on unshifted annotated RC issues on 182, 186 and 259 (36 rows).
Keep all previous coverage, common-start and sonar censors including
20 s guard. Reproduce the original 241 result first. For B's native
minute t, predict a strictly deeper reading at t+60 s. Calibration uses
completed full-minute minima, target uses point depths. q=t−80 s. Use
B history ending t, A history at its last available sample ≤q and less
than 60 s old. Each needs ≥3 consecutive readings at ≥100 m after the
first 180 s of common coverage. Deep history capped at ten. Ignore future
activity. Require continuous clocks within 1 ms of 60 s over the history
and outcome as in #5652. Keep the 12 features of C in order (depth, last
two steps and run length for B, B activity at q and age since last start
capped at 120 s or 120 when absent, four A movement fields, time since
A ended, A minus B depth). Standardized ridge slopes penalty 10, unpenalized
intercept, clip probability to .05–.95. At a restart F doubles odds for
positive latest A step, halves for negative, identity for flat. Compare
C, the same step update on every row U, reversed update on restarts,
B-only H (first six features) and B persistence .75/.25/.5 by last sign.
No tuning or refitting on either target.

## Replace RC only

Use tag and sss from S429C clall.txt. Round elapsed seconds to nearest
ms (ties even), sort and deduplicate within tag, discard negative times.
Treat every maximal run of **at least four consecutive gaps of 200–2000 ms
inclusive** as a span from first through last click. This operational
definition selects sustained regular trains and can break at a buzz.
No bridging, manual attribution or velocity correction. At t use only
marks through t. Four gaps take at most 8 s, less than the 20 s guard.
For A take the last span beginning strictly before q. Its end must be
in [q−60 s,q]. If the first next start is before t−20 s require gap
20–120 s inclusive for a restart. Exclude other returns in that window.
No start there means continuation of a listed pause. Calculate B activity
with the same spans, active for start ≤ q < end. These classifications
are available at t. Check against scans truncated at t.

Exclude a decision if A and B have five consecutive clicks on both lists
with all four gaps regular as above, corresponding gaps differing by
<2 ms and first times within 3000 ms inclusive. All ten marks must fall
in [t−180 s,t]. This adapts the [#1667 detector](../listener-map/data.py)
to a finite prefix. Report removals and repeat without this veto. This
cannot exclude third animals, missed detections, echoes or common dive
phase. Lack of listed clicks does not establish silence.

## Measurement test

On 241 use [#505 pressure time](../../theories/current/pressure-time.md)
as in [the paired dive plan](../paired-dive-plan.md): 29 August 2019 UTC
midnight plus 30765.4 and 34995.4 s for a/b. Compare the scored set on
native B boundary keys (B, row) with the original annotated scored set.
Tabulate restarts, continuations and unmatched rows both ways. Require
at least 80% recall and 80% precision **within each class** (diagonal
divided by all corresponding reference or list rows, zero denominator
fails), plus positive C−F on list issues. Otherwise reject interchangeability
under this definition. Report ±1 s common changes to the two list origins
only as sensitivities. The reference itself is an annotation.

## Four other dates

Use S06 v2 10 Hz pressure p with first sample at 0. Stop at record end
or the earlier exclusive limits in seconds below (tag-off from tools/s06.py,
also stop 078c before its skip). Ignore posture and all invalid pressure
samples in tools/s06.py FAULTS (mark sample missing). Use S429C clocks
with the same offsets as pressure per the listener map. Truncate lists
to that coverage. No known sonar censor on these dates. No assumptions
about received level. Times in seconds, offset / end:

* sw14_119a 0/33440, b 1870.17/31580
* sw15_061b 0/26800, c 3833.84/21860
* sw15_078a 0/35570, b 1224.22/file end, c 2466.84/16346
* sw15_090a 0/36851, b 1449.72/32480

All ordered pairs within each date. Exclude 091 (previous timing work
#5730 and clock skip) and 133 (missing second click list). 119b and
078c have suspect missing dives. Report a separate stress omitting both
tags including as recipients. For each tag sample p at local 0,60,… s
through coverage, applying the #5652 issue rules as on 241 with no
exposure censor. Repeat at local 15,30,45 s phases on both tags (including
the change in first available sample), and independently shift only
the alphabetically later tag's depth and clicks ±1 s at phase zero.
No pooling of phases. Average loss equally by issue within ordered
direction, then direction within date, then date over nonempty dates.
Include direction counts, class counts, disagreement at .5 (ties deeper),
date deletions and each sensitivity. Print missing outcome counts.

A list forecast worth repeating needs ≥10 restarts, ≥10 continuations,
≥5 disagreements, support on ≥3 dates, C−F ≥.005, F better than H, U,
mirror and persistence and positive C−F in every supported date deletion,
phase and clock stress and after removing suspect tags. Missing support
in a stress cannot qualify. Otherwise retire this transfer as a candidate.
Even success cannot establish reception. Without measurement agreement
seek independently audited spans before interpreting a population change.
