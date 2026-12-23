# Plan. Do sperm whales hunt side by side at depth?

Written on 2026-12-21, before any whale track of the test deployments existed. Owner @abarsegov, with a Claude Code agent.
Track ID to follow the pull request number. Uses the recordings and the entry rule of the [heading plan](heading-plan.md) and the same tracks.

## Question

At the surface, foraging sperm whales were seen spread in ranks across their direction of travel (Whitehead 1989, *Can. J. Zool.* 67, known to me
from later citations). **Is the group still abreast while the whales click at depth, or does it break into independent hunters?**
It matters for every test of a listener's response. In a rank, a neighbour is heard from the side, and a whale can hold its place by ear.

## Score

For each pair in each minute, the angle between the line joining the two whales and the course of the group.
The course comes from the sideways speeds of all whales in the recording. The score is the mean of cos 2(angle) weighted by the squared
group speed. +1 is one behind the other, 0 is no relation, -1 is abreast. Both whales within 2,500 m of the lander.

One lander places whales poorly along the line of sight and sees movement only across it. That could imitate a rank. The null therefore keeps
every position and time window and gives each recording a random course with the same noise (500 draws). In development it centred on -0.009, sd 0.086.

## Decision, all entering 2019-2020 deployments pooled

- **Abreast** if the 95% interval over station-days lies below 0 and fewer than 2.5% of random courses score as low.
- **No verdict** if the interval includes 0. **In line** if it lies above 0.
- Also reported, without a vote: three distance classes, each site, without the heaviest station-day, without the 15 files scored in
  [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060).
- The course must exist first. If part 1 of the heading plan fails, this test is void.

## Already seen (exploratory)

Development 2018-2019 (BLE, SAV, WIL): 1,636 pair-minutes in 141 recordings on 39 station-days, median horizontal distance 895 m.
Score -0.284 (-0.443 to -0.079). Closer than 600 m -0.244, 600 to 1,500 m -0.271, beyond -0.347. One date holds 25% of the weight, without it -0.254.
**The weighting was chosen after looking.** Without weights the score is -0.100 (-0.27 to 0.06), and it falls steadily as slow, poorly defined courses
lose weight. The test uses the squared speed only.

## Limits known in advance

Distances carry a range error of 10 to 20%. The course is one average per recording of 5 or 9 minutes. A single lander cannot see a rank wider than about 5 km.
A rank says nothing about whether calls maintain it.

## Changes after the freeze

- 2026-12-21, before any test score. `detect()` in [`lander.py`](lander.py) crashed on 11 of 1,784 files of BLE AMAR705 whose last click lay within 4.5 ms of the
  end of the file. The bound is now correct. Other files give the same clicks as before.
- 2026-12-21, **after I had seen the result of BLE AMAR705 alone**, before pooling and before any other test deployment was scored. The old and the
  new lander of a site recorded side by side for days: until 2019-11-16 at BLE, 10-26 at SAV, 10-24 at WIL, 10-23 at HAT. Those test dates hold whales already in the
  development data, so they are not independent. They are now dropped (`START` in [`neighbours.py`](neighbours.py)). The heaviest date of BLE AMAR705,
  2019-10-31, was one of them. The earlier result, with these dates, is kept in the report.

## Outcome, 2026-12-22

BLE AMAR705, SAV AMAR679, WIL AMAR532 and CHB AMAR706 entered, VAC, HAT and JAX did not ([table](heading-plan.md#outcome-2026-12-22)). Score -0.496 (-0.602 to -0.281), random courses -0.026, sd 0.131, none of 500 as low.
**Abreast** by the decision above. [Results and weak points](../../discoveries/side-by-side.md).

**Read it as exploratory.** The second change above was made after the main site had been scored and moved its -0.371 to a pooled -0.496. The condition "the course must exist first" was met by the pooled test of the heading plan, not day by day.
[`others.py`](others.py) was added on 2026-12-22 for that reason.
