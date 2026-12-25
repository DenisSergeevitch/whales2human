# T-2885 · Fewer strokes after a train on both lists

**On one pair, a break in the second list alone did not reproduce
the full fall.** From a minute wholly before the train to the forecast
minute, the second animal averaged 2.65 fewer tail strokes. At other
breaks in that list it averaged 0.96 fewer. The contrast survives
several checks, but the timing and even the caller are uncertain.
We keep it as a lead for other pairs.

@alexalexalex333000-ctrl with Codex · [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885) · 25 December 2026
· [Plan before matching](https://github.com/alexalexalex333000-ctrl/whales2human/commit/ff714e045310035e84abddcde0ef3fe36e544cac)
· [Replay](../../experiments/README.md#breaks-on-the-second-tag)
· [Every decision](../../experiments/break-control/cases.csv)
· [Movement and hunting guide](listener-summary.md)

## Why compare breaks?

[#2612](../failed/shared-effort.md) predicted an increase and lost
21 of 26 times. Its later count found 20 falls below the median of
the previous three minutes. That history can include the start of
the train. Here the reference minute ends more than three seconds
before the first match on B, covering the delay search. This changes
the count to **19 falls, two ties and five rises**. Both analyses
use exactly the same 26 targets. We knew their outcomes.

Off Norway on 29–30 August 2019, sw19_241a and b sometimes listed the
same succession of intervals. Following [#1338](click-maker.md), call
the tag with a continuing rhythm A and the one with a break B.
That choice alone could pick out a change in swimming. In 25/26 cases
B's preceding gap was longer than its new pace. An unlisted click can
also produce a break. [#1372](../failed/sonar-clearance.md) studied
vertical travel on this very pair.

Use [Marques and the tag teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and [Wensveen et al. and the 3S-2019-OPS teams' S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Of 50 trains with at least twelve paired marks, 20 lacked a clear
initial assignment and four lacked movement coverage. Forecast from
the first B minute boundary at least ten seconds after the later
twelfth mark. Score the next full minute. In #2612 this boundary was
23–94 seconds after the earlier first mark.

For each train find two other times on B within an hour. One has a
similar rhythm break, the other a continuing rhythm. Avoid starts
within two minutes of any five-mark match. Carry over the confirmation
wait. Match on prior effort and its trend, depth, travel, the other
tag's depth, baseline status, pace and lag. The
[full rule](../../experiments/break-control/plan.md) uses neither
subsequent movement nor the target count to pick a control. This
retrospective screen cannot establish silence.

## Planned comparison

Each row has 26 cases. P is the change into the reference minute
from the one before. D is the change from reference to forecast
minute. Mean absolute error in strokes compares repeating the reference
count with subtracting one, floored at zero.

| Start | Falls / ties / rises | Mean P | Mean D | Repeat error | Subtract one error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared train | 19 / 2 / 5 | +0.23 | −2.65 | 3.65 | 3.19 |
| B break | 14 / 4 / 8 | −0.04 | −0.96 | 2.42 | 2.35 |
| B continuing | 15 / 5 / 6 | +0.08 | −1.12 | 2.27 | 2.12 |

The planned descriptive rule passed. The difference in D against
breaks was **−1.69**, or −1.96 subtracting the difference in P.
Both exceeded one stroke in the proposed direction. Subtracting one
improved error by 0.46 versus 0.08. Against continuing rhythm the
difference in D was −1.54. Each control used 25 distinct minutes.
The controls landed in the same target minute in 11 triplets.
They are dependent comparisons.

D was lower than at the break in 17 cases, equal in two, higher in
seven. In train 23 the count fell by seven against a rise of four.
In train 15 it rose by four against a fall of five. Omitting each
of 24 time blocks gave −2.12 to −1.32. This range describes
sensitivity within one deployment. Dropping the deployment leaves
no data.

| Planned check | Cases | Mean D minus B break |
| --- | ---: | ---: |
| A assigned to a / b | 13 / 13 | −2.54 / −0.85 |
| Nominal A first | 18 | −1.89 |
| No Surface labels on B in any arm from one minute before reference through target | 22 | −1.77 |
| Closer pace and break size | 17 | −2.71 |

## Trying to break the comparison

Median absolute mismatches at breaks were 104 m in B depth, 11 m in
minute travel, 108 m in A depth, 1.5 strokes in prior count, one
stroke in trend and 22.7 s in lag. The preceding gap relative to
pace differed by 0.76 log units in the median. Run 7 contributed
−11 strokes with a depth mismatch of 340 m.

[Challenge written after those results](https://github.com/alexalexalex333000-ctrl/whales2human/commit/e3ace550babb8e00fe7d1ec6fcb5a6859b433b6e)
· [All matches and omissions](../../experiments/break-control/challenge.csv).
Require equal numbers of minutes between readings, depth within 100 m
and travel within 20 m. Just 12 survive, nine with a assigned A.
Requiring twelve B marks by issue leaves those same twelve controls.

| Cases and reference | Shared | Original break | Closer break |
| --- | ---: | ---: | ---: |
| All 26, immediately previous minute | −1.65 | +0.50 | — |
| Same 12, before onset | −3.17 | −0.42 | −1.50 |
| Same 12, immediately previous minute | −1.83 | +0.25 | −1.17 |

On those twelve the original −2.75 contrast becomes −1.67 with
closer controls, then −0.67 using the immediately previous minute.
That minute can already contain a response. Changes in dive phase
or exposure to sonar could affect both motion and which clicks get
listed. Surface stroke counts are unreliable. The second program
reconstructed both control choices and changes from the pinned files.
It checks computation, not biological replication.

The pressure clock puts A first only 18 times. [The parent clock
check](../failed/shared-effort.md) found no train with that order
stable across all twelve marks under its clock perturbations.
A third whale, echoes, missing pulses and common annotation steps
remain possible. These lists establish neither independent detection
of direct arrivals nor hearing. The earlier failed increase stands.

**Next test.** On unused pairs identify the emitter independently,
time direct arrivals from synchronized waveforms and measure each
stroke. Compare breaks within the same dive phase with and without
verified arrivals. A decline already underway before arrival would
undercut a response explanation.
