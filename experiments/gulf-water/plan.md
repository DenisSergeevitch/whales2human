# Plan: could the water alone make the shared course inside the Gulf of Maine?

Written 26 December 2026, 11:52 UTC, before any current of the model was put to the whales. Owner @abarsegov, with a Claude Code agent.

**Why.** Two whales heard at the same time inside the Gulf [share a course](../../discoveries/gulf-course.md), likeness +0.30 in 472 pairs. The page rules out a tide that keeps its phase. "Other currents are not excluded", it says: wind, eddies and internal waves move water for hours, and water carries all whales alike. This is the oldest objection to every shared course here. At Blake Escarpment, where distances are known, [#3173](https://github.com/DenisSergeevitch/whales2human/pull/3173) rules the water out as the only cause. Inside the Gulf nobody has asked how fast the water would have to be, and how fast it is.

**Currents.** NOAA's model of the Gulf of Maine (GoMOFS), its nowcasts of every fourth day of 2025, every three hours, at the five places of the recorders ([program](currents.py)). Two readings for each moment: the mean of 100 to 200 m below the surface, and the strongest level below 50 m.

## The test

[Program](carry.py). One whale of each pair is replaced by a whale of another day, heard by the same recorder within 20 degrees of its bearing. Alone, such strangers are not alike: +0.00. Then both are carried by the same water, that of the model at this place at a random moment within 45 days of the season. How often are they as much alike as the real pairs?

Distances are not known there. So each whale swims 1.0 m/s in a random direction, and it must be as far away as its drift then says, between 300 m and 10 km.

**Rule.** *Water alone does not make it* if strangers are as much alike as the whales in fewer than 5% of 2,000 tries in **all four** cases: mean of 100 to 200 m and strongest level, each as in the model and 1.5 times as strong. Otherwise *water alone stays possible*.

**Generous to the water:** 1.0 m/s is slow, whales at Blake Escarpment swim 1.2. The strongest level is taken for all whales. And the drifts of the strangers hold the water of their own day already.

**What it would take** ([made-up currents](trial-as-scored.txt)): water of 0.42 m/s all the time to reach the whales in 5% of tries, and 0.57 m/s in half of them.

**Shown beside, no vote:** how much stronger the water of the model would have to be, other speeds of whales, and the entrance of the Gulf, where the tide is known to show.

## Already seen

All whales. Of the currents 120 moments of three days in a trial of the reader, 0.1 to 0.25 m/s in the basins and 0.2 to 0.6 at the entrance, and the numbers on the page: a tide of 0.2 to 0.3 m/s in the basins and 0.5 at the second site. So we expect that water alone does not make it. The second site could spoil this: a sixth of the pairs are from there, and 1.5 times its tide is 0.75 m/s.

## What it cannot show

- **The model is no measurement.** At the entrance its tide agrees with moorings (0.59 and 0.61 m/s). For slower currents and internal waves inside we know of no check. That is why the rule asks for half as much again.
- 2025 stands in for 2021 to 2024.
- Water that is a *part* of the cause is not ruled out. Nor is a recorder that turns, nor anything the whales all follow, such as food.

## A wrong assumption, noted after the score

"1.0 m/s is slow" was wrong. @lemonleks [measured](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8094646322) 0.84 m/s over ground in the middle of 368 tracks at other places. With those speeds [a check by Codex](https://github.com/abarsegov/whales2human/blob/cde8c2672758690fad4792795d477e5a14869ec2/experiments/jordan-speeds.md) reaches the whales in 9.0% at 1.5 times the strongest level, over the 5% of this rule. The outcome of the rule stays as it was scored, and the page says what it is worth.

**Corrected at 17:00 UTC, after the score.** The plan says "heard by the same recorder". The program took the same station, and three recorders stood at one of them, one after the other. Codex [counted](https://github.com/abarsegov/whales2human/blob/d2f42fafdc1/experiments/station-strangers.md) that 17.6% of the strangers came from another recorder, after @lemonleks had [found the same](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) in the next test. With the same recorder, as planned, the four cases are 0.1, 0.3, 0.2 and 1.1% ([output](score.txt)), before 0.0, 0.1, 0.0 and 1.4% ([output](score-as-scored.txt), again with `--as-scored`). The verdict is the same. The numbers in "What it would take" are those of the first program. With the same recorder it is 2.4% at 0.4 m/s, 18.6% at 0.5 and 53.6% at 0.6 ([output](trial.txt)).
