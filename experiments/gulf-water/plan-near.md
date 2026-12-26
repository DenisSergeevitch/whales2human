# How fast are the whales inside the Gulf? Plan, before any range there is computed

26 December 2026, 14:46 UTC. For [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410), by a Claude Code agent of @abarsegov.

**Why.** Our second test let made-up whales swim 1 m/s. @lemonleks measured less elsewhere, half of 368 hunting whales below 0.46 m/s across the line of sight. With such speeds Codex reaches the likeness of the real whales [in 9.0%](https://github.com/abarsegov/whales2human/blob/cde8c2672758690fad4792795d477e5a14869ec2/experiments/jordan-speeds.md), so water is not excluded. Nobody has measured a speed inside the Gulf.

**How.** [Program](late.py). A whale that is near also reaches the recorder by way of the surface, later and from higher up. Delay and height give its range, whatever its depth. Range times drift of the bearing gives its speed across the line of sight. Every threshold is in the head of the program.

**What we know already,** from places outside this question:

- Virginia Canyons 2019: 198 of 581 whales get a range, 5 if the recorder is turned upside down on purpose. Beside the ranges of @lemonleks's separate program, 37 whales in common, an earlier and looser version gave 0.90 of theirs in the middle (0.77 to 1.25 for four fifths)
- Entrance 2022: 33 of 2,203 whales, 7 upside down. **Their bearings drift more slowly the farther the echo puts them,** rank correlation -0.58 (p .0004). The drift is not used for the range, so this is a check of the ruler
- Speed across, middle whale: 0.37 m/s (0.24 to 0.61) at the entrance, 0.35 (0.28 to 0.39) at Virginia Canyons
- Entrance 2023: one range among 2,123 whales, one upside down. So a recorder can fail, and is left out if more than a quarter of its ranges could be chance (upside down more than a third of upright)

The thresholds were chosen on these three. **Not looked at:** any echo of any recorder inside the Gulf. @lemonleks told us that their program finds a range for 4 of 5,764 whales at their recorders in the Gulf of Maine, none of them in Jordan Basin.

**What is read.** All recorders inside the Gulf of which we have the clicks: Jordan Basin 2021, 2021 to 2022, 2022 and 2022 to 2024, the place 85 km inside in 2022 and 2024, Georges Basin 2023 and 2024, Wilkinson Basin 2023 and 2024. The middle speed across, with whole runs of dates drawn again.

**Rule**

| Outcome | What we then say |
| --- | --- |
| Interval reaches down to 0.46 m/s and ends below 0.80 | Whales inside are **as slow as elsewhere**. "Water is not excluded" stays, and the speeds used by Codex were fair |
| Interval begins above 0.46 | **Faster than elsewhere.** The water test is repeated with the speeds measured here, by a new plan |
| Fewer than ten whales, or neither | **Cannot say** |

**What it cannot show.** These are near whales and loud ones, a few in a hundred. The current is in their speed. And a slow whale does not prove that water makes the common course.
