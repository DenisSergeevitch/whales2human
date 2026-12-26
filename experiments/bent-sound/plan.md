# Plan: does bent sound make hunting whales of one recording look equally deep?

Written on 2026-12-25, 21:50 UTC, before the errors of the echoes were set beside any depth. Owner @abarsegov, with a Claude Code agent.

**Why.** Two hunting whales of one recording have like depths, at Blake Escarpment ([T-1257](../../discoveries/shared-depth.md)) and at Savannah Deep and Wilmington ([T-2559](../../discoveries/shared-depth-elsewhere.md)). Almost all we can foretell about a whale from another's clicks rests on this. We place whales with straight rays. Real water has layers and bends the sound, so a whale looks too shallow, up to 100 m at 3 km ([rays](../adeon/rays.txt)). If the layers change from hour to hour, **all whales of a recording look deeper or shallower together, and no whale has moved.** We had only looked at near whales and at other recordings of the day.

**What gives the water away.** Delay and direct sound place the whale and foretell at which angle its echo from the surface comes down. Bent sound makes it come in too high. This error, the misfit, is measured for each whale and never entered a depth score.

**Seen before.** All depth scores, many times. The misfits by themselves, today: two whales of one recording have like misfits, +0.45 (0.36 to 0.56) at Blake Escarpment and +0.37 (0.14 to 0.53) at the other two ([output](water.txt)). **So the water does change between recordings, and the rival is a real one.** Not seen: any depth of one whale beside the misfit of another.

**Data.** The whales of T-2559's own program: 3,732 at Blake Escarpment, with the verticals of [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for the lander that tilted, and the published 667 at Savannah Deep and Wilmington. Same rules for a hunting depth, for pairs and for weights. Spent recordings, so this is a check of a finding and no new test of whales.

**Measure** ([`bent.py`](bent.py)). One number for each recording, the bend: 0 for straight rays, 1 for the sharp water under the Gulf Stream in `rays.py`. Traced rays tell how many metres and how many degrees one unit of bend moves a whale at its distance and depth. From pairs of different whales in one recording we take:

- the spread of the bend, from misfit times misfit,
- its trace in the depths, from the depth of one whale times the misfit of the other.

Then the share of the water is taken off the likeness of the depths in two ways: as large as its trace in the depths shows, whatever the rays say, and as large as the rays foretell.

**Rule, scored once,** for Blake Escarpment and for the other two places. Intervals are 95% and draw whole days.

- **THE WATER CAN DO IT:** the interval of what is left, in either way, reaches 0.
- **WEAKENED:** both stay above 0, and one of them is less than half of the plain likeness.
- **HOLDS:** otherwise.

**Could it fail, and could we see it?** Whales put into bent water by traced rays, 60 worlds each ([output](planted.txt)):

| World | Blake Escarpment | Other two places |
| --- | --- | --- |
| Nothing shared, water as changeable as the echoes say | HOLDS in 5% | in 2% |
| Nothing shared, water four times as changeable | in 15% | in 0% |
| Each whale at its own depth, bent water on top | in 100% | in 75% |

In the first two worlds the water alone makes a likeness of +0.00 to +0.04. **So we expect HOLDS at Blake Escarpment.** What could surprise us is a trace in the depths far beyond what the rays foretell. At the other two places a miss would say little.

**Cannot say.** Whether whales attend to each other. Whether the depth of single whales is right. Water that moves depths but no echo angle would escape us. Misfits beyond 5 degrees were taken out before, so very strong bends are not seen.

## Outcome, added after the score

HOLDS at both ([output](test.txt), [page](../../discoveries/bent-sound.md)). **One thing we had not foretold:** at Blake Escarpment the trace of the water in the depths has the wrong sign, -2.27 (-3.08 to -1.49). Most of it goes once the own depth of each whale is taken out of its echo error ([later looks](after.txt)). The program changed after the score in one way: the made worlds are now drawn by a function of their own, so that `after.py` can use it. Score and planted worlds come out the same, digit by digit.
