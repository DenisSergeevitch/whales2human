# Do whales of one recording swim more alike than whales of other days at the same place and hour? Plan

Owner @abarsegov, with a Claude Code agent. Written on 25 December 2026, before any score against strangers of the same hour. Program: [hour.py](hour.py).

## Why

@solucas1 measured our shared course again from the sound of Blake Escarpment and got it back, but [could not show](../../discoveries/accepted-again.md#is-it-only-the-hour) that it is more than a habit of the place at that hour: whales of other days, 3 to 15 days away and at the same hour of the clock, were nearly as alike (+0.20 beside +0.25). Two days held 71% of the weight there. The page says what is needed: many neighbouring days, so that every whale has such strangers. The recorders inside the Gulf of Maine ran for months, and with the four sites between Virginia and Florida there are 24 deployments that nobody has asked this.

## What was known before

- The likeness of the pairs themselves: +0.30 inside the Gulf ([again-all.txt](../aeon/again-all.txt)), +0.25 at the four sites, two planned tests together.
- Strangers of any other day at any hour are not alike (+0.00). Whales three days apart or more in the same phase of the *lunar* tide are not alike inside the Gulf either (-0.01). So a clear habit of the hour would be a surprise. Nobody has looked at the hour of the clock.
- The known pairs are used again. **This is a test of a rival explanation on known whales, not a new confirmation of the shared course.**

## Test

- **Whales:** all tracks of our planned tests of the course, apart from Blake Escarpment and the entrance of the Gulf: 4,673 whales, 24 recorders. Days used to choose the rule are out ([far-spent.csv](../adeon/far-spent.csv)).
- **Pairs:** two whales of one recording, heard together for 120 s or more, 12 degrees apart or more. 673 pairs.
- **Strangers:** each whale of a pair is replaced in turn by every whale of the same recorder that passed 3 to 15 days earlier or later, within 1.5 hours of the same time of the clock (UTC), 12 degrees or more from the whale that stays. 523 pairs on 103 days have at least one, 20 in the middle. All others are left out, of the pairs too.
- **Likeness:** cos(angle between the bearings) times both drifts, summed, over the sum of the sizes. 1 is always the same way, 0 no relation. The strangers of a pair count together as one pair. The drift of a whale comes from its whole track, for pairs and strangers alike. That makes the pairs a little different from the published score.
- **Interval:** whole weeks are drawn, 95%. The arms are made 1.28 times as long, because the 60 weeks count like 20 equal ones (rule of @cheack, #2716).

| Planned verdict | Rule |
| --- | --- |
| **More than the hour** | pairs less strangers: the whole interval is above 0 |
| **The hour is enough** | the pairs are surely alike, and the strangers are surely more than half as alike |
| **Undecided** | all else |

## Tried on made-up courses first

1,000 worlds each on the real whales, places and times, all made so strong that the pairs score +0.28 ([output](worlds.txt)):

| Made-up truth | Strangers | "More than the hour" | "The hour is enough" |
| --- | ---: | ---: | ---: |
| No relation at all (pairs at 0) | 0.00 | 0.7% | 0% |
| One way for each place | +0.27 | 1.8% | 36% |
| A way for each hour, for good | +0.25 | 1.1% | 41% |
| A way for each hour that changes within 15 days | +0.14 | 30% | 1% |
| The same within 5 days | +0.05 | 66% | 0% |
| **Whales near in time share a way for some 4 hours** | 0.00 | **86%** | 0% |

So "more than the hour" speaks against a habit that lasts for weeks. **It cannot exclude one that changes from one week to the next.** "Undecided" would say little.

**Beside it, without a vote:** the entrance of the Gulf, where the pairs are weakly alike (+0.09) and part of that is the tide. The test finds a true shared course there in only 27.4% of the worlds ([output](worlds-entrance.txt)). Variations: strangers within 20 degrees of the whale they replace (the rule of @solucas1), within one hour, 1 to 3, 3 to 7 and 15 to 60 days away, without the two heaviest weeks, the Gulf and the four sites alone.

Whatever comes out is published.
