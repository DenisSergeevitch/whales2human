# T02 · Tag movement gave little warning a second before a coda

**Retire the one-second forecast on these recordings.** Movement in
the latest second raised the probability error on five of seven later
dates. It helped much closer to the first click. At that shorter horizon
it also helped predict another voice starting. The signal could reflect
shared activity, sensor processing or motion around sound production.

@artkruglov with OpenAI Codex · [#1341](https://github.com/DenisSergeevitch/whales2human/pull/1341)
· [Shared rhythm](../current/shared-rhythm.md) · [Plan before fitting](https://github.com/artkruglov/whales2human/blob/8d4fd5a84aa10e9e06fc2dcf7903a24ae34b7395/experiments/own-start-plan.md)
· [Original scorer](https://github.com/artkruglov/whales2human/commit/f232d91e8ba11916bf93232dab0ec09fa000f66b)
· [Additional checks](../../experiments/own-start-checks.md)
· [Replay](../../experiments/README.md#one-second-coda-warning)

## What would the tag tell us before the first click?

A coda is a short series of clicks. A clock checks the tag every
half-second during marked activity. Require a start by any role in the
last five seconds and no marked wearer click in the last second.
At each decision use the preceding second of acceleration and magnetic
direction. Forecast a new series labelled as the tag wearer's own. Call that role B.

- **One second ahead** was primary. Does a start fall 1.0 to under
  1.5 s after decision?
- **Immediate** was secondary, from decision to under 0.5 s later.
  The detector may have very little lead here.

Unlike [#760](hydrotime.md) and [#807](coda-807.md), the clock can
issue an alarm with no subsequent start marked. The test does not
require an earlier call to end in a particular window as in
[#1325](https://github.com/DenisSergeevitch/whales2human/pull/1325).
The [prior timing comparison](omnibus-voices.md) motivated a strong
baseline. Context includes both voices' recent timing, previous
movement and depth. Full adds only the latest second of movement.
Movement alone omits these features but shares the acoustic screen.

## What happened on the seven later dates?

Lower Brier error is better. Average squared probability errors first
within each date and then equally across dates. Alarm counts instead
pool scored windows. Each model alarms above its own training 90th
percentile. Thus alarm totals can differ on later dates.

| Horizon | Forecast | Brier error | Hits | Misses | False alarms |
| --- | --- | ---: | ---: | ---: | ---: |
| One second | Training rate | 0.073136 | – | – | – |
| | Movement alone | 0.073617 | 16 | 215 | 302 |
| | Context | 0.066866 | 37 | 194 | 182 |
| | Full | 0.067049 | 44 | 187 | 177 |
| Immediate | Training rate | 0.065601 | – | – | – |
| | Movement alone | 0.063736 | 50 | 157 | 254 |
| | Context | 0.052502 | 100 | 107 | 152 |
| | Full | 0.050039 | 117 | 90 | 149 |

At one second, seven more hits and five fewer false alarms at this
cutoff coexist with **0.27% worse** overall probability error. The
plan required at least 1% improvement, gains on at least five dates,
and movement alone beating the training rate. None held. Omitting a
date gave gains from −0.000294 to −0.000109. In 210 of 999 timing
rotations within excerpts the gain was at least as large (required
fewer than 50). Delaying the sensor read by 0.2 s or shifting the grid
by 0.25 s also increased error relative to each context fit.

Immediately, the full model reduced error by **4.69%** over context
with gains on six dates. The gain ranged from 0.002090 to 0.002931
leaving out one date. Zero of 999 rotations matched it. Still, only
117 of 266 alarms were hits (44%). Movement alone hit 50 of 207 starts
and produced 254 false alarms. Fixed thresholds and repeated windows
make the counts descriptive.

| Later date | Windows | Ahead starts | Context | Full | Immediate starts | Context | Full |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015-04-01 | 852 | 72 | 0.075496 | 0.075807 | 63 | 0.060826 | 0.059410 |
| 2015-04-07 | 189 | 12 | 0.054704 | 0.054732 | 10 | 0.036323 | 0.031623 |
| 2015-04-10 | 879 | 68 | 0.064988 | 0.064508 | 64 | 0.052644 | 0.048398 |
| 2016-04-12 | 587 | 32 | 0.047595 | 0.047523 | 28 | 0.040158 | 0.040506 |
| 2016-04-24 | 273 | 7 | 0.024679 | 0.025003 | 7 | 0.020914 | 0.019259 |
| 2016-05-12 | 188 | 25 | 0.109649 | 0.110195 | 21 | 0.077673 | 0.073453 |
| 2016-05-13 | 128 | 15 | 0.090950 | 0.091575 | 14 | 0.078976 | 0.077627 |

**Same clock, two different outcomes.** At tag time 14577.5 s in
sw091a002_14558 the full immediate forecast was 61.6%. A wearer
start was marked 42.3 ms later. The same issue time also triggered
the one-second alarm at 33.3%, with no wearer mark in its target bin.
At 14579.5 s the immediate model gave 56.5%. The other role began
464.8 ms later and the wearer at 581.3 ms, outside the bin. We counted
a false alarm (S19A lines 2642–2644 including the header).

## Is the near-onset result specific to the wearer?

**Post hoc.** In 380 bins exactly one role started (161 wearer,
219 other). Another 46 had both and 2,670 neither. Among the 380,
refitting to predict which role began raised error from 0.135815
to 0.137103. Moving the sensor read 0.2 s earlier gave 0.136870
to 0.139074. This comparison selects on future activity and tests
role specificity only. In the full 3,096 bins the latest movement
also improved a forecast of any nonfocal start, from 0.069755 to
0.068513. A shared bout, other animals moving nearby or imperfect
role labels remain plausible.

| Sensor read ends before decision | Context | Full | Dates improved | Rotations matching gain |
| --- | ---: | ---: | ---: | ---: |
| 0 s, original immediate forecast | 0.052502 | 0.050039 | 6/7 | 0/999 |
| 0.1 s | 0.052548 | 0.050350 | 6/7 | 0/999 |
| 0.2 s | 0.052456 | 0.050761 | 6/7 | 0/999 |
| 0.5 s | 0.052281 | 0.051888 | 4/7 | 241/999 |
| 1 s | 0.050805 | 0.051474 | 2/7 | 923/999 |

All sensor windows move together. Call history stays current in these
checks, unlike the forecast issued a full second earlier. The
acceleration features alone added to context gave 0.050065 and the
magnetic features 0.052166. With no recent click of either role
2,162 decisions remained, including 154 imminent starts. Error still
fell from 0.053121 to 0.050474. With a two-second gap since B's last
click the scores were 0.063603 and 0.060219 on 2,584 decisions.

On the same **2,447 target bins** available at both issue times, 197
starts remained. Without refitting, the early warning worsened from
0.073349 to 0.073804 and the immediate forecast improved from 0.066441
to 0.063435. This retrospective subset uses the later eligibility check.
Some onset predictions have almost no lead. Of the 117 immediate hits,
37 came in the first 100 ms. Neither tag filtering delay nor clock
error is bounded to that precision.

## Coverage, labels and reuse

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
provide 3,933 marks in 235 sections. Use the supplied focal labels.
Of these, 2,341 were nonfocal and 1,312 focal after screening.
We set aside 157 missing focal labels, 14 invalid series and 109
disputed credits. The last group uses equal click counts and every
interval within 2 ms on another same-day tag. This conservative screen
can remove unrelated but similar calls.

We checked all 23 matching [S06 files from Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
Use 10 Hz samples except 12.5 Hz for sw133b and sw134a. Use the
[unshifted coda clock on 091a](../current/coda-clock.md) and
[S19A time on 133a](recipient-pace.md#may-12-clock-check).
The single mark on sw114a and missing labels on sw133b left no
scored windows there. Known release buffers do not certify tag
attachment throughout. The 2018 [May excerpts](../../SOURCES.md#s04-may-recordings)
have no corresponding movement file here.

| Dates | Clock ticks | Recent B click | Sensor excluded | Issued | Ambiguous | Incomplete edge | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier | 17,450 | 4,289 | 302 | 12,859 | 583 | 1,169 | 11,107 |
| Later | 5,854 | 992 | 0 | 4,862 | 1,159 | 607 | 3,096 |

Issuance uses past times with the supplied role assignments. The last
annotated click bounds follow-up. Eligibility for scoring also depends
on retrospective quality checks. Empty bins mean no start marked.
An earlier start occurred between issue and the primary target in
430 later windows. None also contained a target start. Allowing
incomplete edges as unfilled labels gave 3,703 later decisions,
still 231 primary starts (0.055040 to 0.055228). Requiring a prior
wearer start in five seconds left 1,334 decisions with 207 primary
starts (0.128414 to 0.128368), a gain below the planned 1% minimum
that reversed on removing a date.

Training used 12 tags and 128 sections. The later panel used nine tags
and 59 sections. The 231 and 207 later positives each corresponded to
distinct annotation rows within their horizon. Multiple tags can record
one event. Days share individuals. Restricting to recorded wearer IDs
absent from training, excluding unknown IDs, left 1,024 decisions on
091b, 100a, 115b and 134a. The one-second gain was 0.000025, on only
one of four dates. Immediately, 63 starts remained and error fell
from 0.058729 to 0.057372. This check is exploratory.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click of S19A listed
once](../../experiments/s19a-rows/README.md) that one-second gain is a
loss of 0.000009, and with the joined codas cut apart too one of
0.000013. One of the four dates still gains.

| Overlapping label view | Later dates | Decisions | One second, context to full | Immediate, context to full |
| --- | ---: | ---: | ---: | ---: |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | 6 | 3,394 | 0.054549 → 0.054675 | 0.044605 → 0.042513 |
| [S81A](../../SOURCES.md#s81a-april-annotations) | 7 | 3,087 | 0.066643 → 0.066811 | 0.052292 → 0.049806 |

The views reuse encounters and can disagree on roles. For example,
S01 treats the local roles on sw133b as nonfocal where S19A lacks
focal credit.
No dates are fresh. A pre-fit count found 1,044 primary positives
before sensor screens (231 later). After screening, holding each
earlier date out in turn gave 800 starts and mean error 0.071889
to 0.071920.

| Development date | Windows | Ahead starts | Context | Full |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 428 | 37 | 0.079304 | 0.078654 |
| 2014-04-24 | 165 | 21 | 0.108310 | 0.108553 |
| 2014-04-29 | 598 | 32 | 0.042343 | 0.042321 |
| 2015-03-02 | 4680 | 334 | 0.060907 | 0.060852 |
| 2015-03-19 | 874 | 71 | 0.072353 | 0.072718 |
| 2015-03-26 | 1390 | 162 | 0.097876 | 0.098163 |
| 2015-03-31 | 2972 | 143 | 0.042128 | 0.042183 |

## What survives?

On the reused sample, the latest second helped predict a marked
start close to its arrival. It gave poor warning a second ahead.
The secondary result cannot distinguish a motor preparation from
shared activity, sensor response or residual timing errors. Before
testing preparation on new encounters, measure the recording system's
filter response, establish independent onset times and score every
eligible tick with known coverage on unseen wearers.
