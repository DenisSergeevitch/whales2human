# T-798 · Do three evenly spaced clicks predict following an earlier depth?

**Retire the forecast.** Pulling the second whale's predicted depth
toward the first whale's earlier depth increased average error from
0.351 to 0.516 m across three dates. On a separate, previously studied
date every one of the 12 adjustments made the forecast worse.

@SergeyRolich with OpenAI Codex · [#798](https://github.com/DenisSergeevitch/whales2human/pull/798)
· [T01](../current/dive-intention.md)
· [plan before scoring](https://github.com/SergeyRolich/whales2human/blob/eea57f17/experiments/depth-trail-plan.md)
· [diagnostics and corrections](../../experiments/depth-trail-audit.md)
· [replay](../../experiments/README.md#t-798--earlier-depth)

## The prediction and a counterexample

A whale could mark a route for a companion. We asked whether two
nearly equal gaps between clicks make a particular depth along that
route useful for forecasting the companion's next move. An alternative
is that both animals are already diving together. During a shared
descent the first animal's earlier depth could be far too shallow.

At [S01](../../SOURCES.md#s01-dominica-dialogues) lines 2645 and
2736, A's earlier depth was 65.319 m. At decision time B was
68.720 m deep. Five seconds later B reached 73.746 m. History
predicted 73.219 m. The cue moved that forecast up to 72.429 m,
raising the miss from 0.527 to 1.317 m. On all 12 April adjustments
A had deepened in the preceding five seconds, B went deeper after
the decision and the adjustment pointed shallower. That observation
is post hoc. These samples may capture one sustained movement.

## What qualifies

Exploratory reanalysis of the [#210 events](../current/recipient-sex.md)
also used in [#618](https://github.com/DenisSergeevitch/whales2human/pull/618).
Use the same eight named deployments from [Tønnesen et al.](../../SOURCES.md#s196t-tag-inventory)
checked against [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment).
A is credited as the caller on its tag and B is the opposite wearer.
Each event must have agreeing focal flags across annotation sources.
A male caller is excluded as in #210, limiting generalization.

Use the unique most populated one-second offset bin of matching
five-click openings per date (70, 11, 182, 57 anchors). Match the
first two intervals within 1 ms each in that bin. Keep both tag
views together. Offset mixes travel and clocks. This calibration
uses the whole deployment. Times below refer to each tag's local
annotation. The test is retrospective.

| Date and tags | Series / clicks across views | Paired / summed over 20 shifted bins | Both / neither credited | Label / competitor / male caller | Within 6 s | Kept / even |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 29 2014 · 119a/b | 189 / 954 | 76 / 1 | 37 / 13 | 0 / 0 / 0 | 13 | 13 / 12 |
| Mar 19 2015 · 078a/c | 244 / 1419 | 13 / 0 | 0 / 4 | 0 / 5 / 3 | 0 | 1 / 0 |
| Mar 31 · 090a/b | 631 / 3598 | 203 / 4 | 8 / 109 | 1 / 5 / 0 | 32 | 48 / 37 |
| Apr 1 · 091a/b | 249 / 1468 | 60 / 1 | 6 / 2 | 0 / 2 / 0 | 28 | 22 / 12 |

No additional ambiguity or coverage exclusions. Require finite
[Jacobs et al. pressure and pitch](../../SOURCES.md#s06-depth-and-posture)
from 200 seconds before through eight seconds after onset, with
#210 release cuts. No absence inferred from missing calls. The
pulse interval check supported A only on lines 1350/1501, where
the cue did not trigger. All other cases were unclear. No new
recording with verified direct arrivals and independent source
localizations was established. These matches could include echoes
or third parties. No hearing, travel direction or causal inference.

## Scoring

At two seconds after the first mark on B, predict depth five seconds
later. Use trailing one-second medians at 10 Hz with depth floored
at zero. The history forecast adds the median depth change over
five earlier matched intervals to current depth. Reuse #210's
nearest neighbors from 10 to 180 seconds back at five-second steps,
matching depth, recent vertical changes, pitch, annotated activity
and depth separation. Use A up to its first mark and B up to
decision. For received gaps differing by at most 10% of their mean
move the forecast 10% toward A's depth five seconds before its
first mark. Compare updating every time, aiming at A's onset depth
instead, and rotating cue flags through all nonzero offsets within
each date. Day 078 stays unchanged for rotations by convention.

| Mean absolute error, m | History | Even | Every time | Onset | Rotated | Hold B | Continue B's pace |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 119 | .433 | .564 | .600 | .566 | .590 | .644 | .221 |
| 078 | .027 | .027 | .342 | .027 | .027 | .010 | .498 |
| 090 | .593 | .956 | 1.122 | .724 | 1.002 | 3.582 | .352 |
| Equal development dates | .351 | .516 | .688 | .439 | .539 | 1.412 | .357 |
| Separate 091 | 1.004 | 1.649 | 1.982 | 1.338 | 1.532 | 5.940 | .460 |

Of 62 development forecasts, 19 improved, 30 worsened and 13 tied.
The planned 0.020 m gain failed. Omitting any one date increased
error versus history by 0.066–0.247 m, the low end after dropping
090. Excluding the singleton gives 0.760 vs 0.796 m rotated.
The 22 separate forecasts had ten ties. Dates include repeated
individuals and trials within dates are dependent. The omission
range measures sensitivity, without a population confidence claim.

## Could the prediction be rescued?

- Require agreement through click five. History to cue errors
  were .454 to .617 m (11 trials), unchanged (one), .544 to
  .938 (43) and 1.018 to 1.653 (20).
- B was already closer to the fixed target at onset than five
  seconds earlier in 11, 0, 13 and 1 cases. Removing those cases
  still left losses on each date where the rule fired.
- Swap both roles throughout. Error rose on 119, 090 and 091.
  Even choosing the assignment with the smaller added error for
  every event leaves a 0.094 m equal-date development loss and
  0.536 m April loss. This bound covers swaps only.
- After development scoring, fit the best smaller weight on the
  three development dates by checking every absolute-error bend.
  A 0.552% weight saved 0.000329 m. Removing 119 gave zero weight.
  [Frozen before the April replay](https://github.com/SergeyRolich/whales2human/commit/b32d5a5eddb49233e70487b451b7853857438847),
  the smaller weight raised April error to 1.030 m. Absolute error
  is convex and April's right slope at zero was +0.468 m per
  planned step. No positive weight helps that mean.

A second calculation from the selected line numbers and sensor
files reproduced the cue, target, history and outcome for all 84.
It shares selection. A decisive follow-up needs new synchronized
tags with independently localized callers, direct first arrivals
separated from reflections at B and measured movement on both
tags before the call. Include situations where the target is deeper
as well as shallower than the forecast.

## Could a different click pattern pick better moments?

Even perfect selection would have failed at the observed update
counts. In this [post hoc check](../../experiments/depth-trail-audit.md),
keep the same 10% step and credited roles. For each trial subtract
the history error from the error after taking the step. For exactly
k updates, the smallest possible total error equals the history
total plus the k smallest differences. Any other choice replaces
at least one of those differences with one no smaller.

| Date | Updates / trials | History MAE, m | Best at same count | Best at any count | Most updates that could beat history |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119 | 12 / 13 | .433 | .545 | .418 | 8 |
| 078 | 0 / 1 | .027 | .027 | .027 | none |
| 090 | 37 / 48 | .593 | .771 | .506 | 28 |
| Separate 091 | 12 / 22 | 1.004 | 1.286 | .896 | 6 |

With equal development dates the best same-count error was .448 m
against .351 m from history. Dropping one date left .056–.145 m
of added error. A second calculation kept the lowest total for
each count as each source pair was added, comparing taking the
step with skipping it. Both methods agreed on every date.

Allowing fewer updates lowered the best achievable development
error to .317 m. This requires knowing the outcomes. On April 1
even six well-chosen updates could beat history, but seven or more
could never do so here. These limits apply only to this sample,
forecast and step size. A future test should record how often its
cue fires during shared descents before interpreting a miss as
evidence against the acoustic distinction.
