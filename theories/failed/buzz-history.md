# T-471 · Should we raise the chance of one feeding buzz ending when another ends?

**The update hurt on both deployments with enough examples.** Even
in hindsight, the best fraction of the remaining probability to add
was zero on each. This tests a particular update to a forecast of
annotated endings. It cannot tell us whether the animals heard each other.

## What the earlier six wins left open

In [T-246](../current/buzz-ends.md), all six matched comparisons with
different outcomes favored the cue. Another 42 had the same outcome.
[#330](https://github.com/DenisSergeevitch/whales2human/pull/330)
examined repeated marks. Here we ask how well a forecast works when
we must also score ties and unmatched decisions. A whale may already
be changing its pace or vertical movement during a pursuit.

We knew those comparisons before the [plan](../../experiments/buzz-history-plan.md)
at [224b4f2a](https://github.com/embriodead/whales2human/commit/224b4f2a6325600eb986d2f55b3e9b1ce385e02e). This is exploratory reuse of three deployments, with
the two 2017 overnights kept whole. It supplies no new encounters.

## Forecast at the second whale's tag

Every five seconds while B is still buzzing, predict whether this
particular buzz ends within five more seconds. Use the most recently
started buzz on another wearer A active five seconds ago. If it ended
at least two seconds ago, raise B's probability from p to p + 0.2(1−p).
For example, 50% becomes 60%. Otherwise leave it alone. The comparison
includes A endings too recent for the cue. A later restart does not
move the original endpoint.

Both forecasts know B is still active and A was active five seconds
ago. They share B's elapsed time, recent click rate, change in rate,
depth and vertical displacement from four complete half-second bins.
Estimate p from the 20 closest same-age records on the other two
deployments, adding one end and one continuation for smoothing. No
other active tag is required for these training records. All views
of a deployment stay together. Use no eventual duration as a feature.
See the [replay](../../experiments/README.md#buzz-history) for inputs.

## Errors and controls

Brier error is mean squared probability error, lower is better. Gain
is history error minus updated error. The plan required at least five
decisions of each cue value per date. One nonpositive gain on an
adequate date defeats the rule. July 1 had just two positive cues.

| Deployment start | Ends with cue | Ends without | History | Updated | Gain | Mean gain shuffling cue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 18 July 2005 | 7/17 | 15/24 | .126033 | .136225 | −.010191 | −.011957 |
| 1 July 2017 | 1/2 | 6/10 | .194387 | .193850 | +.000537 | +.000832 |
| 5 July 2017 | 1/6 | 10/14 | .147314 | .167909 | −.020595 | −.022545 |

The true cue beat average shuffling on both losing dates. Shuffling
within deployment, ordered tags, exact B age and A age class (at least
five seconds old at selection or younger) leaves many cues fixed.
Restricting to strata with both values after exclusions gave gains
of −.013710, +.015062 and −.005243 on 19, 4 and 9 decisions. This
post hoc split explains why the earlier contrasts and the forecast
can disagree. A ranking can be right while raising probabilities
costs more on continuations than it saves on endings.

At a .5 threshold, false positives / false negatives changed from
2/5 to 3/3, 0/3 to 0/3 and 3/2 to 3/2. In 2005 this actually saved
one binary error. The planned score also charges for confidence.

- At age 5 s, B sw05_199b_171 ended in time. History already gave
  it 16/22 versus 5/22 and 7/22 for the continuing marks 40 and 53
  on the same tag. These are two of the original six wins.
- For sw05_199c_189 and 194 versus 188, history tied at 21/22.
  B 188 continued. Two more comparisons lacked a history forecast
  for sw05_199c_17 or sw17_186b_208. We cannot score those rankings.
- At age 5 s, sw17_186a_96 continued despite the end of sw17_186b_140.
  The update raised .727 to .782. On sw05_199a_97 at age 15 s it
  correctly moved .409 to .527 after sw05_199c_192 ended.

For any common fraction f from 0 to 1, gain is 2fL − f²Q. Average
cue × (1−p) × (outcome−p) for L and cue × (1−p)² for Q. The two
adequate dates gave L = −.008970 and −.040289, with positive Q.
Every positive fraction loses there. July 1's hindsight optimum
was .115, with gain .001187. This bound is specific to this baseline
and update family. It does not cover a model that also lowers
probabilities or changes the weight by context.

## Coverage and uncertainty

| Start | B marks (≤5 s) | Landmarks outside / without A | Eligible | Missing bins / too few neighbors | Scored | Distinct B / A / both roles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 | 586 (103) | 167 / 600 | 45 | 3 / 1 | 41 | 32 / 33 / 19 |
| July 1 | 230 (5) | 196 / 414 | 12 | 0 / 0 | 12 | 8 / 7 / 6 |
| July 5 | 466 (78) | 180 / 778 | 34 | 14 / 0 | 20 | 17 / 17 / 14 |

Require B onset through the five-second follow-up inside the joint
window. Two 2005 landmarks had multiple donors, none tied. Missing
rows do not count as silence. A post hoc bound holds the scored
forecasts fixed. Of 18 omissions, only one had both a cue and an end
(sw05_199c_17). Its largest possible gain is 1 − .8² = .36 at p = 0.
Other omissions cannot help. Even giving every missing forecast its
best possible gain, the full 45 and 34 decisions give at most −.001286
and −.012115 respectively, rounded. This does not bound retraining.

| Start | Delete one test mark in either role | First scored per B | Move one tag ±1 s in both roles |
| --- | ---: | ---: | ---: |
| 2005 | −.01521 to −.00606 | −.00407 | −.01266 to +.00027 |
| July 1 | −.00538 to +.00753 | −.00673 | −.00538 to +.00502 |
| July 5 | −.02485 to −.01691 | −.00762 | −.01688 to −.00660 |

Moving 199c one second later reversed the 2005 sign. These are
sensitivity checks, not a clock error distribution. Equal-weight
mean gain was −.01008, ranging from −.01539 to −.00483 when omitting
one deployment score without refitting. Repeated landmarks share
animals and pursuits. Three dates cannot give precise population
uncertainty.

## Limits and next test

Use Isojunno and Miller's [S101B](../../SOURCES.md#s101b-buzz-tables)
wearer assignments and audited marks. Use the [T-246 clock choices](../current/buzz-ends.md)
from [S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S148M](../../SOURCES.md#s148m-norwegian-minute-records). Millisecond
rounding does not establish clock accuracy. These tables cannot
separate echoes, competing clicks or travel paths. Two seconds may
be too short for arrival and recognition. B's history could already
include a reaction. Shared prey and dive phase remain uncontrolled.
The task conditions on surviving to the decision and uses retrospectively
audited marks. It is not a real-time detector.

On new synchronized pairs, verify arrivals at B, score endings blind
to the other tag and compare B's trajectory before and after arrival
against matched pursuits at similar depth and phase. Keep both directions.

@embriodead used Codex to plan, implement and check the analysis.
A separate CSV recount found donors by scanning intervals, located
bins by binary search and used decimal distances and rational errors.
All 91 assignments and outcomes, 18 omissions, 73 neighbor counts and
the six primary errors agreed. This checks arithmetic on the same data.
