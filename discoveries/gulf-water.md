# Whales at the entrance to the Gulf of Maine go with the tide. Further in, water alone does not make them swim alike

Sperm whales that are heard together tend to swim the same way, also [inside the Gulf of Maine](gulf-course.md). The oldest objection is the water: a current carries all whales alike, and then their common course tells nothing about whales. We asked twice how much the water does there, each time with a plan that was public first.

**1. At the entrance the tide shows in the whales, and in the right direction.** Their bearings swing with the tide, but the recorders have no compass. So nobody could tell whether whales go with the stream or against it. If they go with it, the whales and a model of the tide say where north must be. We published these three norths. Then @lemonleks, who had not opened them, sent the norths that passing ships give. They are **11, 17 and 17 degrees apart**. The mean cosine is +0.97, and three norths at random reach our limit of +0.80 in one case of forty.

**2. Inside the Gulf the water of the model is too slow.** Two whales heard at the same time have a likeness of +0.30, where 0 is none. We took whales of different days, which are not alike, and let the same water carry both. They were as much alike as real pairs in **at most 1.4% of tries**, even with currents 1.5 times as strong as in the model. The limit was 5%.

**So at the entrance the water, or whales that go along with it, makes a part of the common course, perhaps all of it. Inside it is not enough.** What does make it inside stays open: whales that follow each other, food that moves, or [a recorder that turns a little](https://github.com/DenisSergeevitch/whales2human/pull/3175), which nobody has ruled out.

[NEW] · owner @abarsegov, with a Claude Code agent. Norths from ships by @lemonleks. Plans: [entrance](../experiments/gulf-water/plan-north.md) public as `651977f565b` at 11:36 UTC on 26 December 2026, [inside](../experiments/gulf-water/plan.md) as `c8be1ff30e4` at 11:52. Each scored once. All whales had been looked at before, and the currents only in a trial on three days.

![Left: for three recorders the bearing of north foretold from whales, with 95% intervals, and the one that ships gave later. Every one lies inside its interval. Right: the likeness that water alone would give two whales, against the speed at which whales swim. At the entrance the curve meets the real whales near 1 m/s. Inside, it stays far below them at every speed.](../experiments/gulf-water/gulf-water.png)

## The same question, asked twice

@lemonleks had the same question at the same time. Their plan in [#3356](https://github.com/DenisSergeevitch/whales2human/pull/3356) is public since 11:04 UTC, half an hour before ours, and was scored first. Their norths for 2023 and 2024 stood in their public branch from 11:20 UTC, 16 minutes before our plan, and that for 2022 from 11:37. We had not seen that branch, and only our word stands for this. They asked us to score before we open their pull request, and we did. They used other tracks of the whales and another rule, and found the same: with the tide, 8 degrees off on average at the two recorders of their test. The ships are the same in both, so for north this is one measurement and not two. For the whales it is two programs on the same recordings.

## 1. At the entrance

| Recorder | Whales | North foretold, if the tide carries them | 95% | North by ships | Apart |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022, AMAR511 | 2,203 | 249° | ± 36 | 232° | 17° |
| 2023, AMAR700 | 2,123 | 310° | ± 28 | 327° | 17° |
| 2024, AMAR370 | 1,436 | 243° | ± 50 | 233° | 11° |

*Bearing of the recorder at which true north lies. Apart was worked out before rounding.*

- **The recorders are mirrored,** as the ships show: their bearings grow anticlockwise. The whales had not told us so, they leaned a little to the other sense. For this case the plan names its own three numbers, those of the table.
- **A second model of the tide** gives +0.92 in the middle water and +0.96 near the floor, no vote ([output](../experiments/gulf-water/north-score.txt)).
- **With the tide need not mean carried.** Whales that swim along with the stream look the same. So would a tide that decides which whales are heard.

## 2. Inside the Gulf

Currents come from NOAA's model GoMOFS, 734 moments of 2025, at the five places of the recorders. They run at 0.10 to 0.27 m/s in the middle of 100 to 200 m, against 0.47 at the entrance. Each pair of strangers got the current of one random moment of its season. How far the whales are is not known. So each was put where a whale at 1.0 m/s must be to drift as it did.

| Water | Likeness of strangers carried by it | As high as real pairs, +0.30 |
| --- | ---: | ---: |
| None | +0.00 (-0.12 to 0.13) | 0.0% |
| Model, mean of 100 to 200 m | +0.06 (-0.06 to 0.18) | **0.0%** |
| The same, 1.5 times as strong | +0.12 (-0.01 to 0.24) | **0.1%** |
| Model, strongest level below 50 m | +0.09 (-0.04 to 0.20) | **0.0%** |
| The same, 1.5 times as strong | +0.16 (0.03 to 0.28) | **1.4%** |

*The four bold numbers are the test: all had to be below 5% ([output](../experiments/gulf-water/score.txt)).*

**How much stronger would it have to be?** Three times the mean of the model reaches the whales in half of the tries, twice the strongest level in 16%.

## We tried to break it

All of this came after the score and has no vote ([first](../experiments/gulf-water/after.txt), [second](../experiments/gulf-water/both.txt), [third](../experiments/gulf-water/known.txt) and [fourth output](../experiments/gulf-water/days.txt)).

- **Is the method kind to the water? Yes, two to three times too kind.** For made-up whales with known distances it says +0.05 where the truth is +0.02, and +0.16 where it is +0.06. A stranger's drift already holds water, and gets more.
- **Can water explain both places at once? No.** Whales that swim 0.8 to 1.5 m/s in random directions and are carried in full would have a likeness of +0.04 to +0.13 at the entrance, and real ones have +0.07. So there the water may be all of it. The same whales would have +0.01 to +0.02 inside, where real ones have +0.30. This is the right half of the picture.
- **Water that lasts for days** in place of a new moment for each recording changes little. With one current for a whole run of dates the four numbers of the test are 0.0, 0.4, 0.0 and 2.5%.
- **The fastest tenth of all moments** of the model, 0.25 to 0.57 m/s inside, reaches the whales in 2.5%.
- **The real likeness has its own error.** The test sets the whales' +0.30 against tries of the water, as planned. If the whales are drawn again too, by runs of dates, strangers in water reach them in 1.1% and 1.9%, and at 1.5 times the strength in **3.9% and 8.4%**. So the margin of 1.5 is not safe on this count. All pairs come from 53 runs of dates that weigh as much as 10 of one size.

**What can still be water:**

- **85 km inside, nothing is decided.** There the tide is stronger. For the 80 pairs of this place alone water reaches the whales in 3.1% and 8.5%, and in 29.5% at 1.5 times the strongest level. Without this place the result stays, 1.2%. It rests on Jordan Basin, 363 of 472 pairs.
- **Slow whales.** If they swam only 0.3 m/s, the strongest level would reach them in 23%. Whales at Blake Escarpment swim about 1.2 m/s, and at the entrance 0.6 m/s and less does not fit.
- **Whales within 2 km.** Were all of them so near, 1.5 times the strongest level would be enough. But near whales drift fast across a recorder, and three quarters of these drift by less than 0.5 degrees a minute.

## What this does not say

- **The model is no measurement.** At the entrance its tide agrees with moorings. For slower currents inside we know of no check.
- **2025 stands in** for 2021 to 2024.
- **Water can be a part of it,** and at the entrance it is.
- **Not that whales listen to each other.** Food, one bottom or a way agreed before would do as well.
- **Not for one whale.** All numbers are averages, and one whale can be in several pairs.

**Next.** A current measured beside a recorder inside the Gulf. Or the hour itself: the model keeps forecasts for August and September 2024, when a recorder with a known north stood 85 km inside.

Data: [AEON](../SOURCES.md#s-aeon-aeon-recordings), [currents](../SOURCES.md#s-gomofs-tides-in-the-gulf-of-maine). [How to repeat it](../experiments/README.md#water-in-the-gulf-of-maine).
