# Second plan: does a learner find in the other whales what a straight line misses?

Written on 2026-12-23, 19:26 UTC, before any learner saw the test seasons. Owner @abarsegov, with a Claude Code agent.

## Why

[The first score](test.txt) found that another whale's clicks help to forecast only the depth, and add 0.1% to the whale's own past. It tried straight lines only. A whale could react only to a close companion, only to a faster one, or only when it is deep itself. A straight line may miss that.

## Learner

[`learn.py`](learn.py), in this commit. A straight line in the whale's own past, then 10 times 80 small decision trees on what is left, each time on recordings drawn anew.

- **Own past:** last minute, the one before, the mean of the recording so far, the slope of four minutes, of depth, vertical speed and sideways speed together (of the click pace alone for the pace).
- **Companions:** the same numbers of the whale nearest in bearing, the mean of all, the difference to the own, the angle between them, and how many there are.
- **Fair comparison:** a second learner gets whales of another day in the place of the companions. It has as many numbers to get lost in. What the true companions are worth is the difference between the two, as part of the squared error of naming the usual.
- **A third** gets whales heard 20 to 90 minutes earlier, to tell the moment from the hour.

What is foretold, the minutes and the weights are those of [plan.md](plan.md). One row per whale and minute here, not per pair.

## Test

Every set of the test is foretold by a learner of all other sets, so the learners have more to learn from than the development seasons alone. For depth, vertical and sideways speed: 2017-2018 and 2019-2020. For the pace: escarpment-2017, adeon-other, northeast-2023, northeast-2024 and gulf.

**All of these were scored before with straight lines.** So this is a second look at used seasons with a new question, no independent proof.

## Development ([output](learn-development.txt))

| | Companions against strangers | Lowest of three planted reactions |
| --- | ---: | ---: |
| Depth | 0.0% (-0.3 to +0.3) | 2.5% |
| Sideways speed | +6.6% (+1.5 to +12.5) | 12.0% |
| Speed up or down | +1.2% (-3.7 to +7.0) | 4.1% |
| Click pace | +0.7% (-0.7 to +1.9) | 9.2% |

The planted whales close 20% of the gap to the nearest companion always, or 40% of it only when the companion is within 40 degrees, or 40% only when the companion's number is the higher one.

## Rules, for each behaviour

1. **Companions add:** the 99% interval of companions against strangers lies above 0. Four behaviours are asked, so 95% would be too easy.
2. **Such reactions are excluded:** the upper end of the 95% interval lies below the lowest of the three planted ones in the table.
3. Otherwise **open**.
4. If 1 holds: only if companions also beat whales of the hour with a 95% interval above 0 do we speak of the moment. Else it is shared by the hour.

**We expect** 2 for depth and pace, and cannot say for the two speeds. If 1 holds anywhere, we expect it for the sideways speed, and by the hour.

**Without a vote:** each set alone, companions against nobody.

## Added on 2026-12-23, after the score

This program takes one bearing for each whale from its whole track, as [`forecast.py`](forecast.py) did. With the bearings and distances of the last two minutes only ([`strict.py learn`](strict.py), [output](strict-learn.txt)) the sideways speed comes to +3.7% (-3.2 to 11.3) against 12.0% for a planted reaction, too close for a verdict. **That exclusion is taken back.** Those for depth and pace stand.
