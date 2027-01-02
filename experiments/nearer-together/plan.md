# Plan: do whales come nearer and go away together, and with the tide?

Written on 26 December 2026, 19:23 UTC, before any speed towards the recorder was compared with a tide, a current or another whale. Owner @abarsegov, with a Claude Code agent.

## Question

Our recorders on the sea floor tell from which side a click comes. So all we knew of the whales in the Gulf of Maine was how their *bearing* changes. Two findings rest on that: whales at the entrance [go with the tide](https://github.com/DenisSergeevitch/whales2human/pull/3356), and whales inside [tend to swim the same way](../../discoveries/gulf-course.md). **A recorder that leans with the tide or turns a little changes all bearings and could make both.** Ships [did not rule it out](../../discoveries/gulf-course.md#could-the-recorders-turn).

It cannot change *distance*. When a whale goes away its echoes draw closer to the click, whichever way the recorder looks. @lemonleks published the [echoes of 3,577 whales](https://github.com/lemonleks/whales2human/tree/data/whale-distances/experiments/whale-distances). From these we get a speed away from the recorder for each whale (`radial.py`), and ask both questions again.

## What was known before

- Known: bearings, drifts and the common course from them, the tide in the bearings (@lemonleks, share 0.51 at the entrance, 0.28 to 0.72), our 0.43 (-0.10 to 1.02) for Jordan Basin and the common speed of pairs there from bearings, 0.43 m/s.
- Looked at now: how precise the new speeds are, how well odd and even minutes agree (correlation 0.46 in Jordan Basin), numbers of pairs and days. Nothing about tide, current or two whales.
- @lemonleks's own program works out such a speed too. Their table does not have it, and we know of no use of it. Our program is our own, with the same physics.

## Data

- Whales with a distance in `table/distances.csv`. Entrance: recorders 2022, 2023, 2024. Inside: AE22023-705, AEON2-507, AEON2ECS-507, 85 km in, and AEON4-504, AEON4JOB-929 in Jordan Basin. **Wilkinson Basin is left out:** the distances of ships failed there.
- r: speed away, from `radial.py`, for whales with three minutes of echoes and more. t: speed across, change of bearing times distance, cut at 1.5 m/s. Every whale weighs by its own error. A whale whose echoes say nothing about r still counts by t.
- Pairs: two whales of one recording, heard together for a minute or more, 12 degrees apart or more, so that one whale is not counted as two.

## Tests

**First, two tests with p < .025 each:**

- **A. Entrance: do whales come nearer and go away with the tide?** Share of the tide (NOAA's model, five tides, axes put right) in r alone. A steady current of each recorder is taken out. Weeks are drawn again, the widest of seven week starts counts. **WITH THE TIDE** if the lower end is above 0. A recorder that leans cannot make this. Expected 0.5.
- **B. Inside: do two whales share a way?** The square of the common speed, from the products r r and r t of the two whales. **The product t t is left out: it is the only one that a turning recorder can make.** p: each run of dates could as well have had the opposite sign. **A COMMON WAY, NO TURN** if p < .025, and without the heaviest run still p < .05. If only the second fails: HANGS ON ONE RUN OF DATES. Else NOT SHOWN.

**Then two that repeat test 6 of [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410) with r beside t.** They share its data and are no independent check:

- **C. Jordan Basin: is water alone enough?** Whales of other days in the place of both, carried by the measured water of buoy M01. **WATER ALONE FALLS SHORT** if it is as strong as the real pairs in 5% or less, with the mean of 100 to 200 m and with the strongest level, with all runs of dates and without the heaviest. Here t t counts.
- **D. Jordan Basin: do whales go along with the measured tide,** r and t together? **WITH THE TIDE** if the lower end is above 0.

## What we would see

Made-up movement for the real whales, with their errors ([output](power.txt)):

| | Truth | Rule met in |
| --- | --- | ---: |
| A | no tide in whales, half of the tide, three quarters | 1%, 76%, 98% |
| B | no common way, recorder still or turning by 0.9 degrees a minute | 3%, 2% |
| B | common way of 0.43, 0.6, 0.8 m/s | 44%, 90%, 100% |
| B | 0.43 m/s and a turning recorder | 12% |
| C | carried by the water, with a common way of their own of 0, 0.43, 0.6, 0.8 m/s | 0%, 0%, 66%, 100% |

**So "not shown" in B would not say that whales do not share a way.** At the speed known from bearings the test sees it in fewer than half of all cases. C can only succeed for a fast common way.

- **Few encounters:** the 382 pairs are on 61 days in 45 runs of dates, worth 7.9 equal ones. Widened intervals are given beside p.
- **The program:** on made-up whales with as few echoes as real ones it finds the speed within 0.14 to 0.23 m/s in the middle ([output](radial-made-up.txt)). They live in the same ray model as the program, over a level floor. Real errors are larger. A is the check on real whales.

## After the score, no vote

Only distances called sure. Only r r in B. Pairs 20 and 30 degrees apart or more. Each place alone. Other tables of the tide. Hours shifted. Whales of other days in place of one of the pair.

## What it cannot show

Water that carries all whales gives r as well as t. So B rules out the recorder and not the water. Nothing here shows that whales listen to each other.
