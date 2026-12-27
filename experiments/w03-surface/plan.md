# Could several surface returns hide the cue before B started?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory W03 timing audit

Closest result [#1355](../../theories/current/w03-delayed-pick.md) could not
rescue waiting for A's second click by advancing one A mark at 1917/1918.
We share both March 26, 2015 examples. A required delay greater than even
the local surface return ceiling with **all ten** marks allowed to be late
would exclude that explanation even where a single bad pick is inadequate.

[W03](../../discoveries/paired-starts.md) and [shared rhythm](../../theories/current/shared-rhythm.md)
ask whether a second caller B starts a split five after hearing the first
long interval of A. At the first possible decision (A2 reaching B), B1
must still be pending. Otherwise B could be continuing an existing rhythm,
using A1 or following a common event. With direct propagation at one speed,
a signal via B and its reaction cannot beat the direct A2 wavefront at
the recorder. Even zero reaction requires direct recorder times A2 ≤ B1.
Equality merely removes the strict veto. We expect 1917/1918 to fail that
necessary condition even allowing surface paths. A feasible fit within
the ceiling defeats the veto for that model. It cannot prove a feasible
geometry, reception or prediction. Compare 1784/1785, where #1355 already
found a reversal by reassignment. [#57](https://github.com/DenisSergeevitch/whales2human/pull/57)
uses fixed margins. [#3360](https://github.com/DenisSergeevitch/whales2human/pull/3360)
uses receiver depth in a different two-tag test on March 31.

## Fixed sample

Read [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al., Gero,
DSWP and Project CETI, sperm-whale-dialogues.csv
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`
and [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2
sw15_085aprh10.mat
`4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc`.
Stop on SHA-256 mismatch. One development group dm085, all views including
S19A together. No fit, reservation or fresh test. Known W03 outcomes,
#1355 margins and a published approximate depth for retagged row 1884
in [this report](../overlap-suite/iter08/report.md) were visible before
the plan. Exclude May as in #1355 because the peaks remain uncertain.

Use [#1355's reader](../w03_delayed_pick.py). Header 1, rows 1784/1785
(sw085a002_9376) and 1917/1918 (sw085a003_20590). Two different local
Whale labels, five clicks each, TsTo plus cumulative ICI1–4 in seconds,
first row earliest, all ten marks separated by >4 ms. In that REC take
each role's latest strictly earlier start, require its final mark before
the pair and start within 16 s of its own next start, first four positive
gaps spanning 360–600 ms with longest ≤1.5 times shortest. Report any
failed screen as abstention. Prior context stays fixed at marked times.
No assumption of complete annotation or independently verified identities.

## Score per pair

Keep all ten marks. For each marked time m in ms allow a direct arrival
in [m − 2 − D, m + 2], with an independent late pick of 0 to D ms and
the ±2 ms sensitivity of [#233](../../theories/failed/inside-opening.md).
Minimize D ≥ 0 requiring A2 ≤ B1 and two split fives in direct times.
In each five require gaps 1,2 in [200,320] ms, gaps 3,4 in [100,200] ms
and 5 times the first two gaps' sum ≥ 7 times the last two gaps' sum.
Compare fixed published membership (first row A) and arbitrary membership
in two fives, including changes in order. With a common D, sorting direct
times against sorted marks within any group loses no solutions because
both interval endpoints increase with m. For free membership enumerate
all 252 choices of five marks for A. Check both at D=0 too. Report minima,
an attaining fit and whether each clears the pressure ceiling. As a stress
test drop the split shape except for strictly ordered trains (gaps ≥1 ms
to avoid ties within a train) and A2 − A1 ≥200 ms, the cue itself.

Use p in metres on [the tag clock](../dive.py), sample i at i/10 s,
fs=10, zero offset. Take the maximum finite raw depth from floor(10 times
(first mark in seconds − 1.002)) through ceil(10 times (last + 1.002))
inclusive, requiring all samples finite, after 5 s and before 34153 s
([attachment](../behaviour-labels/deployments.csv)). Otherwise abstain.
The pad allows ±1 s combined clock, drift and filter uncertainty plus
mark error. Add 2 m for depth uncertainty and 1 m for motion between
samples at ≤10 m/s. Repeat with ±5 s and 10 m instead of 2 m. These
are assumed budgets. Under a flat surface and homogeneous 1450 m/s
(the low end of #57), mirror the receiver at the late arrival. At that
instant the excess distance is at most twice its depth h. During delay d
seconds the receiver can move at most 10d m. Thus D allowed in ms is
2000h/(1450−10). Use one common ceiling even for shallow marks. This
deliberately relaxes any geometry linking successive delays.

## What could this study detect?

One contradiction suffices for one specified sequence. One reused encounter,
zero after deleting it, gives no power to interpret an absent listener
response. Report both excerpts separately and omit each. No listener
score, population test or claim of gain over B's history. Complete trains
and retrospective depth can only falsify cue availability. No new outcomes
opened. Recheck linear programming minima to 0.000001 ms by exact rational
feasibility on both sides using independent mark assignment constraints.
Abstain on disagreement or an unresolved boundary. Replay from the root
with Python, SciPy and z3-solver using
`python -I experiments/w03-surface/score.py DIR --check` with both files
in DIR under S01/ and S06/ respectively.
