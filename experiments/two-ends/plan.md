# Plan: the depth forecast of T-2097 with whales that are surely two, judged by the ends of their tracks

Written 27 December 2026, 08:05 UTC, before any depth was compared under the new rule. Owner @abarsegov, with a Claude Code agent.

## Why

[The depth forecast by a stricter rule](../../discoveries/shared-hour.md#the-depth-forecast-again-by-a-stricter-rule) is ours. It says that the depth of a hunting whale foretells how deep a *different* whale hunts up to 45 minutes later. Different meant: more than 2.5 m/s times the silence between the two tracks and 300 m apart. **@weals-theater showed in [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784) that this rule is wrong.** The silence runs from the last click of one track to the first of the other, but the places are middles of whole tracks. A whale has time to swim while it clicks. Without the places at the ends they could only ask for a bound that is safe for any path. It keeps 1,206 of 3,081 pairs, and the forecast falls from 12.4% to 1.7% (-7.6 to 18.8). They name what is missing: the places at both ends. We have the tracks.

## What was seen before

All of it is a second look at spent recordings, so **exploratory at best and no new evidence of independence**. Known: the first score (+0.29, forecast 12%), every number of #3784, and now the [counts](count.txt) under the new rule. Not known: any depth compared under it.

## Rule for two whales

- Place at an end: median of the clicks with an echo in the first (last) 40 s in which such clicks came, at least five ([`ends.py`](ends.py)). The seven published columns come out the same for all 4,399 whales.
- **Different:** the end of the earlier track and the start of the later one are farther apart than 2.504 m/s times the time from the first click used at the one to the last click used at the other, one second added, and 300 m. Silence 60 s to 45 minutes, as before.
- Test seasons: 2,717 pairs, 582 later whales on 46 days. Of the 3,081 published pairs 2,563 pass and **518 could have been one whale**.

## Score, once

As first planned in [`ahead.py`](../depth-ahead/ahead.py), depths freed of distance and bearing recorder by recorder (as in [own-recorder](../own-recorder/README.md)), 4,000 draws of days:

1. likeness of the earlier and the later depth
2. the same without 10 and 11 September 2018
3. the same less the usual course of the day and strangers at the spot
4. squared error saved on the later whales by one multiple of the mean of the earlier ones, learned on the two development seasons under the same rule

**Stands:** the lower end of all four is above 0. **Not shown for surely different whales:** any of them is not. Then the page on main says so at its first mention of the forecast, whatever the other three are.

Without a vote: the published rule, the 518 pairs within reach, the simple bound of #3784, each also on the same later whales. Spare way of 0, 150, 600 and 1,000 m. Three spans of waiting.

## What it can and cannot tell

- [Drawn anew](power.txt) with a likeness as strong as first found (0.62 side by side, fading) all four hold in 68%, with 0.35 in 18%, with none in 0 of 200. So "not shown" would not mean "absent".
- 46 days are worth 3.9 equal ones, because two days in September 2018 hold most of the whales. Intervals from so few are too narrow. They are given as in the first plan and not better.
- A track that jumps from one whale to another, or a place more than 300 m wrong, can still pass.
- Likeness of depth is a shared situation. Nothing here shows that a whale listens.

## Outcome of the first score, 08:05 UTC

**Stands by the rule above** ([output](score.txt)): likeness +0.27 (0.18 to 0.40), +0.28 (0.11 to 0.44) and +0.22 (0.15 to 0.45), forecast +11.5% (2.6 to 19.8) on 582 later whales. **But the rule itself does not keep its word.** [`one_whale.py`](one_whale.py), written after the score, cuts a silence out of single tracks and asks the rule whether the two parts are one whale. In the test seasons it says two in **9.8%** of 674 tracks with 1 to 2 minutes cut out, 5.9% with 2 to 4 and 4.6% with 4 to 8 ([output](one-whale.txt)). All of these are farther than 2 km away, where distances jump. Nearer it never errs, in 338 tracks. In the development seasons it errs in 1.5% and less.

# Second step, written 08:07 UTC before its score

- **Spare way by distance:** what calls one whale two in 1% of single tracks. Nearer than 2 km 300 m, up to 2.5 km 450, up to 3 km 1,100, up to 3.5 km 1,650, up to 4 km 2,000 m in the test seasons. In the development seasons 300, 300, 400, 400 and 650 m. The larger of the two whales' counts. Taken from tracks alone, no depth of another whale was looked at.
- Left are 1,437 pairs, 380 later whales on 36 days worth 3.2 equal ones ([counts](sure-count.txt)).
- The same four scores and the same verdict. **It is a weak test:** with a likeness of 0.62 all four hold in 32% of draws, with 0.35 in 6%, with none in 0 of 200 ([output](sure-power.txt)). So if it does not stand, that is no sign of absence, and the page will say *not decided*, not *gone*. The first score had been seen, also that it weakens with 600 and 1,000 m to spare.
- **Without a vote, because the question arose there:** the same four on the development seasons, 1,005 later whales on 56 days worth 22.7 equal ones. The multiple of their forecast is learned on the test seasons then.
- **Without a vote:** how many returning whales could be among the pairs of the first score at most, if every pair that fails the rule were one whale, and what is left if the pairs nearest to the limit are taken for them.

## Outcome of the second score, 08:07 UTC

**Stands, with a rule that calls one whale two in 1% only** ([output](sure.txt)): likeness +0.26 (0.17 to 0.46), +0.33 (0.06 to 0.55) without the two heavy days, +0.26 (0.19 to 0.54) less hour and place, forecast +9.2% (1.9 to 22.1) on 380 later whales. Without a vote: development seasons +0.34 (0.22 to 0.46), forecast +13.3% (5.1 to 21.7) on 1,005 later whales and 56 days. Both whales nearer than 2 km, where the rule never errs, +0.43 (0.26 to 0.65), 139 pairs on 21 days. [A second program](recount.py) gives the [same numbers](recount.txt).

**But the older rows of the page do not have this protection.** The first forecast of T-2097 also gives numbers for whales "too far away to be the same one": course -11%, depth -9%, pace -7% of the squared error. There the rule was 2 m/s from the start of one recording to the start of the other, and no room for wrong distances. With room for both, [8, 10 and 92 whales are left](hour-tables.txt) and nothing can be said.

# Third step, written 08:10 UTC before its score: pace and course by the same rule

- The rule of the second step, silence 1 to 45 minutes. **Pace:** logarithm of the middle steady interval, freed of distance and bearing recorder by recorder. **Course:** sideways speed, two whales compared by the cosine of the angle between their bearings.
- The test seasons alone are hopeless: 197 and 175 later whales on days worth 2.2 and 2.4 equal ones ([counts](more-count.txt)). All of these recordings were scored for pace and course before. **So all seasons count together, and it is a second look, no test on new whales.**
- **Stands:** likeness above 0 with the lower end of its interval, days drawn anew, for all days and without 10 and 11 September 2018. Otherwise **not decided**, and the page says that a returning whale is not ruled out for that measure.
- Shown beside it: whole days turned round at random, the first two rules, season by season, and forecasts.
- For the pace a returning whale is the strongest rival, because a whale keeps its own pace. For the course as well.

## Outcome of the third score, 08:10 UTC, and what came after

**Both stand by the rule above** ([output](more-score.txt)): pace +0.21 (0.11 to 0.34), course +0.49 (0.39 to 0.59), without the two heavy days +0.21 (0.11 to 0.37) and +0.51 (0.40 to 0.63).

**Then a harder rule, 08:23 UTC, without a vote.** The 1% was measured on tracks that did not break. [`broken.py`](broken.py) finds 3% for tracks that did, and tells whales apart by the bearing, which a wrong distance cannot fool. Depth +0.41 (0.33 to 0.51), course +0.22 (0.00 to 0.34), pace +0.14 (-0.01 to 0.28) ([output](broken.txt)). **So the page calls only the depth firm.** The votes above stand as they fell.
