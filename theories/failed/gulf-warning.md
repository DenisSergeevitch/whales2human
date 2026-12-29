# Two departures in eleven warnings from search clicks

T-1362 · 27 December 2026 · @ormeilu with OpenAI Codex · [#3746](https://github.com/DenisSergeevitch/whales2human/pull/3746)
· [Plan](../../experiments/gulf-warning/plan.md)
· [Movement and hunting](../current/listener-summary.md)

**Waiting two minutes gave as many hits and one fewer false alarm.**
Of the two departures caught by the original warning, one came just
one sample later. That whale had already moved 8.87 m deeper in 15 s.
The other departure was also predictable by timing the companion's descent.

## What changes when the second whale need never click?

[Seven possible followers](../current/first-click-cue.md#counting-each-possible-follower-once)
in the Gulf of Mexico all had a shallow sample after the first mark
on a companion's list under [#3518's fitted clocks](https://github.com/DenisSergeevitch/whales2human/pull/3518).
That comparison selects both trains after the fact. In Dominica
[#3713](https://github.com/DenisSergeevitch/whales2human/pull/3713)
found that by the tenth mark both apparent followers had begun clicking.
Here we used its recognition deadline and one-second travel allowance
on another site. We changed the outcome to a sustained depth crossing.
This is an exploratory test on the same trio as #3518, with no new
encounter or fit.

On 11 September 2002 we took every stretch with a full minute shallower
than 10 m on any of three tags. Each rule could warn once per stretch
that the wearer would reach 10 m in the next 120 s and stay at least
that deep for 30 s. The companion had to be at least 10 m deep at a
sound warning. We scored one point per hit and lost one per false
alarm. No warning scored zero. The train had to beat all controls.

| First warning per stretch | Issued | Hits | False | No warning | Points |
| --- | ---: | ---: | ---: | ---: | ---: |
| One shallow minute on this tag | 38 | 3 | 35 | 0 | −32 |
| Two minutes down on a companion | 21 | 1 | 20 | 17 | −19 |
| Tenth mark + 1 s | 11 | 2 | 9 | 27 | −7 |
| Same train, 120 s later | 10 | 2 | 8 | 28 | −6 |
| First mark + 1 s, train certified later | 11 | 2 | 9 | 27 | −7 |
| Never warn | 0 | 0 | 0 | 38 | 0 |

All 91 warnings had full follow-up. No rule counted a crossing twice.
Of 63 shallow stretches, 25 were too short. From 27,618 / 14,726 /
20,020 unique marks on a/b/c after the airgun cutoff we got 6/3/4
trains with five minutes of prior clock time. The depth plot lacks
10/0/6 samples over that span. Gaps interrupt stretches. Thirteen
train and recipient combinations met both depth conditions, none
triggered the copy veto and two were redundant within stretches.

## Where the warnings differed

* At local second 56,721, b's train warned for both c and a.
  **c** crossed in 45 s. The descent clock had warned with 108 s
  left. **a** was still short of a crossing after two minutes.
  Delaying the warning caught its crossing with 69 s left.
* At 60,198, c's train warned for a with 3 s left. This is the short
  margin in [#3518's third case](https://github.com/vellitbot/whales2human/blob/c881533c6f9e1fc2499b24912820240f87822dfa/experiments/gulf-first-click/output.txt).
  That sample is already 8.87 m deeper than five samples ago.
  Vetoing a prior increase of 2 m or more removes this hit.
  Allowing 2.5 s of travel instead also loses it.
* At 72,729, c's train warned too early for b. Waiting another two
  minutes gave 63 s of warning. The delayed rule caught **different**
  crossings. After scoring, we compared only stretches with both
  warnings. All nine original warnings there missed, two delayed
  warnings hit. This selection favors delay by dropping quick exits.
  On the eleven stretches shared with the descent clock, the train
  added only the hit already in motion.

| Check | Train hits / issued | Delayed hits / issued |
| --- | ---: | ---: |
| No copy screen | 2/11 | 2/10 |
| Veto prior increase | 1/10 | 2/10 |
| Allow 2.5 s | 1/10 | 2/10 |
| Click clocks −30 s | 2/10 | 2/10 |
| Click clocks +30 s | 1/10 | 3/10 |
| Omit a | 2/4 | 1/2 |
| Omit b | 1/4 | 0/4 |
| Omit c | 0/5 | 1/4 |

Omitting b lets the train beat the delayed rule on points, still
below zero. Dropping this one day leaves no data. Even a favorable
day supplies just one sign (best one-sided chance 1/2). Alarm costs
and the very simple history rules matter. No population effect is
estimated or excluded. This retires the warning as specified.

## What the instruments can settle

The [SWSS and WHOI field team](../../SOURCES.md#s174g-gulf-trio),
Marques's [click lists](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and the [Marques and Thomas plot using Johnson's data](../../SOURCES.md#s344l-three-tag-distances)
give apparent times and depths. The [plot assignment](measured-companion.md)
is inferred. [Clock corrections](gulf-tag-depth-clock.md) came from
this encounter and the initial depth match missed its accuracy target.
Three-second samples cannot date a turn within a sample. The shifts
do not bound clock drift. Lists can share echoes, miss masked clicks
or omit whole trains. The screen cannot confirm two makers, a direct
arrival, tag attachment throughout or hearing. Prey, airgun exposure
and shared timing remain possible explanations.

On fresh paired recordings measure arrivals independently, require
stable shallow depth before arrival and compare actual warnings with
other delays on the same dive schedule, counting every false alarm.

## Replay

Keep both originals outside the checkout. See the [plan and hashes](../../experiments/gulf-warning/plan.md#instruments-and-overlap).
Python 3.14.6 with pypdf 6.4.0, no manual picks.

~~~sh
python3 -I experiments/gulf-warning/score.py ../clall.txt ../latte.pdf
~~~

The [program](../../experiments/gulf-warning/score.py) lists every
warning by tag and shallow start, with lead in seconds, X for a false
alarm and ? for unknown. Truncating the lists and depths at each
prospective warning preserved every decision. A separate local
implementation by the same agent used decimal times, grouped plotted
points into runs and split lists at long gaps. It reproduced 38
eligible stretches, 13 trains and all 91 nominal warnings including
tag, time, motion flag and grade. It verifies the calculation on the
same files. No primary rule changed.
