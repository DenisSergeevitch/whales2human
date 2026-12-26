# Plan: the water that was measured, hour by hour, against whales in Jordan Basin

Written 26 December 2026, public at 18:48 UTC in 1e85d477672, before this current or these distances were put to the movement of any whale. Owner @abarsegov, with a Claude Code agent.

**The question.** Whales heard together inside the Gulf of Maine swim alike. Does the water that carries them all make it? [Three tests](../../discoveries/gulf-water.md) left that open. Each had a weak point: a current from a model, for days of another year, and distances that may have been too large. Now both are measured. [@lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8099338120) worked out how far away the whales are from the echoes of each click, and put beside it what buoy M01 in Jordan Basin measured in every hour of 2022 and 2023.

## What goes in

| | |
| --- | --- |
| Whales | Jordan Basin, recorders AMAR504 (2022) and AMAR929 (2023), our [tracks](../aeon/built-inside.csv.gz), with north and sense of rotation by @lemonleks in [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158): 1,045 whales with a distance |
| Pairs | whales of one recording, two minutes together or more, 12 degrees apart or more, as before, **both with a distance of their own**: 252 on 29 days in 22 runs of dates |
| Distances | [ranges.csv](measured/ranges.csv), as sent, from commit `bda6f01a73` of @lemonleks. We change none and fill none in |
| Current | [buoy M01](measured/M01-currents.csv.gz), NERACOOS and the University of Maine, hourly, from the same commit. Mean of 100 to 200 m, and the strongest level below 50 m |

**The buoy is 38 km from the recorder.** What holds over that way we took from the model, at the same 735 moments of 2025 for both places ([output](buoy-model.txt)): the tide does (alike to 0.99, at the recorder 1.27 times as strong and turned by 18 degrees), the rest of the current does not (alike to 0.30). So the water at the recorder is

- the **measured tide of that very hour**, brought over with these two numbers. It comes to 0.92 times the tide of the model there, turned by 7 degrees ([output](hour-water.txt))
- and the rest of the current as the buoy had it **at the same hour of some other day** within 45 days of the season. In the model the rest is weaker at the recorder than at the buoy, so this is kind to the water.

## Two questions, two rules

**1. How much of the tide do whales go along with?** The change of a whale's bearing times its distance is its speed across the line of sight. We fit it to the tide across the line of sight. 1 means carried in full. Weeks are drawn again, with each day as the first of the week, and the widest interval counts.

- **With the tide:** the interval lies above 0. We expect this, since these whales already [answered the tide of the model](plan-yardstick.md)
- **Less than in full:** it also lies below 1

**2. Is water alone enough for pairs?** If two whales share a movement, their speeds across the line of sight agree with the angle between them. That gives the common speed in m/s. Then both whales of each pair are replaced by whales of the same recorder, at least 3 days away and within 20 degrees, and both are carried by the water of that hour. 4,000 times.

- **Water alone falls short:** it is as strong as the real pairs in at most 5% of tries, for both currents, with all runs of dates and without the heaviest one
- **Water alone stays possible:** anything else

Water 1.5 times as strong is shown beside it and has no vote now, because the current is measured.

## Can it work?

Made-up whales, real strangers with a movement added ([output](hour-power.txt)):

- **Question 1, yes.** Carried by none, half or all of the tide, they give 0.01, 0.50 and 0.98. The interval holds the truth in 96 to 97%. It is about 0.35 wide on each side. Half the tide is told from 0 in 82% and from 1 in 89%
- **Question 2, only for strong common movement.** Water by itself gives pairs a common speed of 0.22 m/s, with the strongest level 0.33. Whales that also share a way of their own of 0.45 m/s in each run of dates are told from water in 3%, of 0.6 m/s in 35%, of 0.8 m/s in 79%. Without a way of their own, in none of 100. **So "stays possible" would say little, "falls short" would say much**

## What we have seen

- All results of the three tests before, the likeness of pairs over all places inside (+0.35), and that whales of Jordan Basin answer the tide of the model by +0.144 per km (0.010 to 0.256) with an unknown distance
- That the likeness of pairs in Jordan Basin comes from 2022, +0.35 (0.13 to 0.52), and not from 2023, +0.01 (-0.45 to 0.48) ([page](../../discoveries/gulf-second-look.md))
- From @lemonleks: whales at the *entrance* go along with 0.51 of the tide of the model (0.28 to 0.72), 0.40 (0.10 to 0.77) for sure distances. They had not looked inside
- How many whales and pairs there are, and how far apart. Not: any speed in m/s inside, any relation to the measured current

## Attacks, after the score

`python3 hour_by_hour.py attacks`: distances 1.3 times as far and 1.3 times nearer, the nearest and the farthest that fit, only sure distances, each recorder alone, the tide moved by 1, 2, 3 and 6.2 hours, other weights and cuts for fast whales.

## What it cannot show

- Whales that swim with the tide look like whales that are carried by it
- The current at the whale's own depth is not known, nor the rest of the current at the recorder
- "Falls short" would still leave prey, slopes and each other as causes

## Outcome

Scored once at 18:49 UTC ([output](hour-score.txt)). **Question 1: not shown to go with the tide,** 0.43 (-0.10 to 1.02) of it. **Question 2: water alone stays possible,** 10.6 and 24.2% of tries, 18.6 and 32.0% without the heaviest run of dates. Changed after the score: the line of the program that said "not with the tide" now says "not shown to go with the tide", since the rule never had a verdict "against", and `water` also prints the model at the buoy. The [attacks](hour-attacks.txt) turn nothing.
