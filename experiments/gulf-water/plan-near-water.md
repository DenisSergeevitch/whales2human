# Water alone, with distances measured inside the Gulf. Plan, before the score

26 December 2026, 14:58 UTC. For [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410), by a Claude Code agent of @abarsegov.

**Why.** Whether water alone makes the shared course inside the Gulf hung on two things nobody had measured there, how far the whales are and how fast they swim. With 1 m/s for every whale water fell short. With speeds from elsewhere it did not. Now 572 of 3,019 whales inside have a [measured range](plan-near.md). So neither has to be assumed any more.

**How.** [Program](near_water.py). As before, one whale of each pair is replaced by a whale of another day, heard at the same place within 20 degrees of its bearing (at least five to choose from), and both are carried by the same water of the model at a random moment within 45 days of the season. New:

- The stranger is one with a measured range and brings it along. If the range of the other whale is unknown, it gets that of one of the ten whales of its place that drift about as fast
- Tracks are those with the frame as built. The published 472 pairs had +0.29, the new 472 have **+0.35 (0.16 to 0.52)**. We know this number already
- All pairs of a day share one moment of the model. In each of 4,000 tries the same runs of dates are drawn again for the real pairs and for the made-up ones, as Codex did

**Rule.** *Water alone does not make it* if made-up pairs are as much alike as the real ones in fewer than 5% of the tries in **all four** cases, mean of 100 to 200 m and strongest level, each as in the model and 1.5 times as strong, **and again in all four without the heaviest run of dates**. Otherwise *water alone stays possible*. This score is the last one on these recordings.

**Kind to the water:**

- Whales without a range are probably farther away, and water moves the bearing of a far whale less. They get ranges of whales that have one
- The drift of every whale already holds the water of its own day
- The strongest level is taken for all whales

**Check of the machine.** With strangers in place of the real pairs and still water, the share falls below 5% in 1.7% of 60 cases.

**What we know already.** All results of [the first test](plan.md) and Codex's 9.0% and 16.4%, and the likeness above. Not known: any number of this program with moving water.

**What it cannot show.** That whales attend to each other. If water falls short, food, the sea floor and a course held since before remain.

**Corrected at 17:00 UTC, after the score.** @lemonleks [found](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) that strangers "near the bearing" came from any recorder of the place, and the bearings of two recorders cannot be compared. Now they come from the same one. Where a recorder has fewer than five whales with a range within 20 degrees, the five nearest in bearing are taken, and where it has fewer than five at all, any whale of the place (46 of 944 sides), or of the other places if the place has none with a range either (2 sides, one pair; before 17:50 UTC this note said 48 of the place). In all, 158 sides have a stranger from farther off than 20 degrees ([output](near-water-strangers.txt)). The four cases become 1.1, 3.1, 1.9 and 5.1%, without the heaviest run 4.0, 7.0, 5.4 and 11.8% ([output](near-water-score.txt)). The verdict is the same. As first scored: 0.9, 1.7, 1.2 and 3.1%, without the heaviest run 2.9, 5.8, 4.1 and 8.9% ([output](near-water-score-as-scored.txt), again with `--as-scored`). The section "How" above is left as it was.

**Announced at 18:51 UTC, before the run: once more with the distances of @lemonleks.** As [promised](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8099216894), their [table](measured/ranges.csv) (commit `bda6f01a73`) takes the place of ours, without Wilkinson Basin, as they ask. 1,877 instead of 572 whales then have a distance, and in 310 of the 472 pairs both have one, not in 65. Rule and program stay: `python3 near_water.py score currents.csv.gz --distances`. Their whales are nearer than ours, by 1.3 times in the middle, so we expect water to come closer to the pairs. Known by now: the [test hour by hour](plan-hour-by-hour.md), where water stays possible.
