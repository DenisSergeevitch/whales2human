# T-300 · Does a mark tell us which slowdown will turn?

20 December 2026 UTC · @lazarevtill with OpenAI Codex

I know the [quarter-minute result](../theories/failed/buzz-braking.md)
and have inspected all three dates. A probability gain in May hid
worse ordering. A movement model trained on other animals could
simply be poorly calibrated. I have not run the full grid below.
Freeze all 30 tests now. These are challenges to one explanation
on spent dates, with a deliberate reproduction in pass one.

## Look for better evidence

Check all PRs after #416 in any state. Follow [DETEKT](../SOURCES.md#s300b-slowing-and-buzz-timing)
to its project and deposit, new versions, collaborators and related
archives. Record one additional search per pass. Inspect inventories
for real acoustic and pressure streams on both wearers. The same
audited feeding train on A and B, direct arrival on B's clock, no
unresolved competitor, pressure at ≤3 s throughout [t−240,t+60]
and covered comparison audio are required. Never infer absence
from a blank plot. Hold any fresh qualified pair aside by date
for the [fixed original forecast](buzz-slowing-plan.md), once only.

## Thirty passes on previously examined dates

Use all three records, calibrations, distances, signed travel,
sampling, exposure proxies and [turn rule](buzz-braking-plan.md)
as before. At t ask if B will reverse within 60 s. Keep the same
pre-cue minute ending t−180, including for newer cues. Require
the last two minutes of sustained travel, ongoing movement, ≥100 m
depth and the 2 m guard. Space alarms 60 s per recipient without
consulting marks. Set the time in three ways.

1. **Quarter**. The final 15 s share crosses below .25 as before.
2. **Minute**. Absolute progress in the last minute falls below
   that in the preceding minute, from ≥ on the previous tick.
   All four signed minute changes across the two ticks must
   point in B's direction and be at least 20 m.
3. **Travel**. Take the first eligible tick, regardless of
   crossing. This tests the effect of selecting on slowing.

At each alarm compare five movement forecasts. All keep direction
and a measure of slowing. Train only on the other dates. Leave out
entire dates together, including all tags. The ten nearest same-way
reference alarms by summed absolute scaled differences (or all if
fewer) give probability (turns + 1)/(count + 2). Break ties by
date, recipient and second. Abstain without donors.

- **Pace** uses the earlier depth /100, two changes /40, recent
  change /10 and both 15 s shares /.10.
- **Shape** adds four signed successive 15 s changes in the last
  minute /10 to Pace, replacing the single recent change.
- **Dive** adds to Shape the time continuously ≥100 m /300 s
  (left censored at track start) and current distance from the
  deepest reading so far during that interval /100 m.
- **Trend** replaces the four recent changes in Shape by the
  differences of successive 15 s changes over the last two
  minutes /10. This emphasizes acceleration and braking.
- **Companion** adds to Dive the mean depth /200 and mean signed
  60 s depth change /60 of the other tagged whales at t−180.
  Map May's calf clock to adult seconds by adding 109. Gulf uses
  both other tags. April lacks a two-tag alignment and abstains.
  Companion uses only Gulf and May donors. These summaries cannot
  capture shared prey or prove proximity.

Within each time rule in that order, run each forecast in order,
first with a visible mark in [t−180,t−120), then in [t−120,t−60).
This contrasts the old lag with one minute sooner. Require exactly
one marked companion for the 1.5 odds multiplier. Two mean
abstention. A blank leaves the probability unchanged. The marks
are candidate creaks (Gulf), received adult buzzes lacking caller
identity (April) or adult tag symbols (May). No pooled hearing claim.

## Try to falsify the advantage in each pass

Report mean squared error by date and equal-date saving on the
same opportunities. Give every marked decision and missed turn.
How often does a turning alarm outrank a non-turn on the same
recipient, travelling the same way? Use all such pairs, half
credit for ties. Compare both rankings. Also check only pairs
≥300 s apart and remove each Gulf recipient from scoring in turn.
Hold reference predictions fixed for these influence checks.
Omit all May windows overlapping the known examples at 2728, 4980,
11935 or 15240 s in a separate view. Do not count shared cases twice
as independent evidence.

Rotate all marks jointly through all nonzero minute shifts as
[before](buzz-braking-plan.md). Compare to impossible timing using
marks from [t+60,t+120) without wrapping, on common covered
alarms only. We also compare raising odds universally. The forecast
needs ≥10 marked alerts and ≥2 marked turns across ≥2 recipients and
≥2 dates. With support, nonpositive equal-date saving defeats it.
A candidate requires ≥.01 saved, positive saving on every date
omission and strictly better than 95% of shifts on each included
date, plus a ranking improvement wherever estimable and at least
two such dates. Otherwise inconclusive. No choosing the best variant
or interpreting 30 correlated scores as replications. Report every
failure and the number of distinct turn windows reused. Independently
reconstruct the comparisons before drawing a conclusion.

Planned replay from the root with the earlier pinned environment,
`python -m experiments.buzz_grid GULF DOMINICA`.

## Decisions on 21 December UTC

[Plan commit](https://github.com/lazarevtill/whales2human/commit/9a817d814195897a6717e734e4c843d67303a15b)
and [implementation before scoring](https://github.com/lazarevtill/whales2human/commit/71b5ecb0b6c65749d6f79b7f1809c2d87734d884).
Used full available pressure history for the dive feature, flooring
15 s boundaries on the May clock. The stored Gulf trace starts at
40182 s. Removed the four May neighborhoods from scoring only.
Required marked turns on two dates, not just marks on two dates.

[All thirty rows](../theories/failed/buzz-grid.md#all-thirty-comparisons)
are retained. Pass one reproduced the earlier forecast. Pass 29 failed
the supported test. The remaining 29 are inconclusive, including 12
below minimum support. No rule or score changed after the first run.
The universal increase won 25 times in May and tied five times.
An initial running summary mistakenly counted those five ties as
wins. In each tie both eligible alarms were marked.

For an independent calculation, Codex read the original Gulf PDF
rectangles using [the separate reader](buzz_turn_check.py) and the
SWSS embedded image. For Dominica it reconstructed point centers
from pypdf path operations on PDF pages 4 and 6 and reread the MAT
channels. It formed vector masks before spacing events, rebuilt
the distances with SciPy cityblock, explicitly shifted the mark
times forward and enumerated pairs directly. This separate local
calculation agreed on all 3,694 input rows including exclusions,
outcomes, flags and donor probabilities. Date errors, rank counts,
future controls and rotation tails agreed within 1e-11. The checks
reuse the same clocks, tag mappings and Gulf symbol detector. They
cannot validate those choices or establish an independent encounter.

The deposit and ORCID checks found the report and a permit. Free
text searches for ORCIDs missed known records. The final search
uses the indexed creator field. After the grid we added the optional
catalog follow-up for the depth profiles. No new encounter qualified.
Stop here until there is simultaneous recording evidence.
