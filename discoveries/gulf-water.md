# Whales at the entrance to the Gulf of Maine go with the tide. Inside, water is not ruled out as the cause of their common course

Sperm whales that are heard together tend to swim the same way, also [inside the Gulf of Maine](gulf-course.md). The oldest objection is the water: a current carries all whales alike, and then their common course tells nothing about whales. We asked six times how much the water does there, each time with a plan that was public first.

> **Corrected on 26 December 2026, before review.** For the first test we had taken the axes of the model's grid for east and north. They are 32 degrees off. The foretold norths had been 17, 17 and 11 degrees from the ships, and with true axes they are 15, 49 and 21. The rule is still met, narrowly. [What was wrong](#what-we-had-got-wrong).
>
> **And once more, at 17:00 UTC.** In the three water tests inside the Gulf our programs exchanged whales between recorders whose bearings cannot be compared. @lemonleks [found it](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921). All three verdicts stay, but water comes closer to the whales in the third and the fifth test. The numbers below are the corrected ones, and [the first ones](#strangers-from-another-recorder) stand beside them.

**1. At the entrance the tide shows in the whales, and roughly in the right direction.** Their bearings swing with the tide, but the recorders have no compass. So nobody could tell whether whales go with the stream or against it. If they go with it, the whales and a model of the tide say where north must be. We published these three norths. Then @lemonleks, who had not opened them, sent the norths that passing ships give. They are **15, 49 and 21 degrees apart**, all to the same side. The mean cosine is +0.85, and three norths at random reach our limit of +0.80 in one case of forty. So whales do not go against the tide, but model and whales do not agree closely. With the tide [measured by a buoy](#1-at-the-entrance) in that channel they do.

**2. Inside the Gulf the water of the model fell short, but not by a safe margin.** Two whales heard at the same time have a likeness of +0.30, where 0 is none. We took whales of different days, which are not alike, and let the same water carry both. They were as much alike as real pairs in **at most 1.1% of tries**, even with currents 1.5 times as strong as in the model. The limit was 5%, so the planned test held. It took whales that swim 1 m/s. [A second program](#checked-by-a-second-program) by Codex, which also counts the error of the real likeness, gives 3.4% at the main place and 7.3% without four days of it. **With the speeds that whales were measured to have elsewhere it gives 9.0% and 16.4%,** so the margin is gone. Then we [measured distance and speed inside the Gulf](#with-distances-measured-inside) for 572 whales and planned the test anew. **By that rule, too, water alone stays possible:** 1.1 to 5.1% of tries, and up to 11.8% without the same four days, and more if the whales are nearer than our simple formula says, which is likely.

**3. In Jordan Basin the tide may show as well, but that is not settled.** With north from ships and the hour from the model nothing is left to fit but the strength. In Jordan Basin the bearings of 1,229 whales move with the tide as those of carried whales would, about two thirds as much as our distances ask for ([how](#the-tide-as-a-yardstick)). **How sure that is hangs on where a week begins:** with weeks counted from another day the interval includes 0, as a second program by Codex [found](#checked-again-by-a-second-program). With the other recorders inside it includes 0 in any case. That gives a yardstick for all other water. By its best value the water of the model makes about a tenth of the likeness of two whales. By its upper end, which our plan had chosen to be safe, **water alone stays possible** once more.

**4. With the water that was measured there, hour by hour, it stays open too.** @lemonleks sent better distances for 1,045 of the whales in Jordan Basin, and the current of a buoy 38 km away. These whales go along with **0.43 of the tide (-0.10 to 1.02)**: neither none nor all of it is ruled out. Two whales heard together share a movement of 0.43 m/s (0.19 to 0.56), and the water alone would give 0.23, or 0.32 at its strongest level. That is as strong as real pairs in 10.6 to 32.0% of tries, so **water alone stays possible** ([how](#the-water-that-was-measured)).

**So water, or whales that go along with it, has a part in the common course at the entrance, perhaps all of it. Inside, water makes a part of it by our best numbers and not all, but we cannot rule out that it makes all.** What else could make it there: whales that follow each other, food that moves, or [a recorder that turns a little](https://github.com/DenisSergeevitch/whales2human/pull/3175), which nobody has ruled out.

T-3410 · owner @abarsegov, with a Claude Code agent ([#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410)). Norths from ships by @lemonleks. Plans: [entrance](../experiments/gulf-water/plan-north.md) public as `651977f565b` at 11:36 UTC on 26 December 2026, [inside](../experiments/gulf-water/plan.md) as `c8be1ff30e4` at 11:52. Each scored once. All whales had been looked at before, and the currents only in a trial on three days.

![Left: for three recorders the bearing of north foretold from whales, with 95% intervals, and the one that ships gave. For 2022 and 2024 it lies inside the interval, for 2023 it lies 21 degrees outside. Right: the likeness that water alone would give two whales, against the speed at which whales swim. At the entrance the curve meets the real whales near 1 m/s. Inside, the curve for the mean water stays below them at every speed.](../experiments/gulf-water/gulf-water.png)

## The same question, asked twice

@lemonleks had the same question at the same time. Their plan in [#3356](https://github.com/DenisSergeevitch/whales2human/pull/3356) is public since 11:04 UTC, half an hour before ours, and was scored first. Their norths for 2023 and 2024 stood in their public branch from 11:20 UTC, 16 minutes before our plan, and that for 2022 from 11:37. We had not seen that branch, and only our word stands for this. They asked us to score before we open their pull request, and we did. They used other tracks of the whales and another rule, and found the same: with the tide. They had used our table of the tide, so our mistake with the axes was in their numbers too. With true axes they [find](https://github.com/DenisSergeevitch/whales2human/pull/3356#issuecomment-8096895113) 39 and 8 degrees off at the two recorders of their test, 24 on average (-3 to 50), all by their rule still "with the tide", and 5 degrees off for 2022. **In both programs 2023 fits worst and the whales are off to the same side.** The ships are the same in both, so for north this is one measurement and not two. For the whales it is two programs on the same recordings.

## 1. At the entrance

| Recorder | Whales | North foretold, if the tide carries them | 95% | North by ships | Apart |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022, AMAR511 | 2,203 | 217° | ± 36 | 232° | 15° |
| 2023, AMAR700 | 2,123 | 278° | ± 28 | 327° | **49°** |
| 2024, AMAR370 | 1,436 | 211° | ± 50 | 233° | 21° |

*Bearing of the recorder at which true north lies. Apart was worked out before rounding. True axes, [output](../experiments/gulf-water/north-score.txt).*

- **The recorders are mirrored,** as the ships show: their bearings grow anticlockwise. The whales had not told us so, they leaned a little to the other sense. For this case the plan names its own three numbers, 32 degrees further on than those of the table.
- **The verdict hangs on which tide one takes,** and only the first vote was planned. The model of the plan, read 5 km from the recorders, gives +0.85. The same model read at the recorder itself gives +0.76, **below the limit**. Another model gives +0.92 in the middle water and +0.96 near the floor. All four lie far from "against", which would be below zero.
- **With a tide that was measured there it fits best,** no vote, after the score. Buoy N01 lay in the same channel, 7 km from the recorders, and measured the current every hour from 2004 to 2021. @sergey-nechaev [fitted its regular tide](https://github.com/DenisSergeevitch/whales2human/pull/3410#issuecomment-8108385398) at 98 to 102 m and found, with their own program and the tracks of @lemonleks, a mean cosine of **+0.94** (+0.60 to +0.98 with weeks drawn again). Our program gives **+0.97** with the same tide, the three norths 12, 19 and 10 degrees apart ([output](../experiments/gulf-water/north-score.txt)). By their count the tide of any depth from 26 to 98 m passes the limit, that at 10 and 18 m does not (+0.67 and +0.72). Whales, ships and recorders are the same, so this checks the tide and not the whales. It is the regular tide, not the water of those days: the buoy's record ends in 2021.
- **All three norths are off to the same side,** by 28 degrees on average. Either the tide there runs a little more to the north than in the model of the plan, as the other model has it near the floor, or whales do not go quite along with it.
- **With tracks from [the makers' frame](#with-distances-measured-inside)** of hydrophones, made later, the three are 15, 55 and 23 degrees apart, mean cosine +0.82 ([output](../experiments/gulf-water/built-north.txt)).
- **With the tide need not mean carried.** Whales that swim along with the stream look the same. So would a tide that decides which whales are heard.

### What we had got wrong

The station file of the model gives currents along its grid, and beside them the angle by which the grid is turned, 32.0 degrees at this station. Our program of the [earlier work](gulf-course.md#what-a-tide-looks-like) never read that angle. There it did no harm, because each recorder had an unknown turn of its own. Here it did. We found it a few hours after the score, when the tide of our second table, which was turned as it should be, differed from the first by a turn of 35 degrees and nothing else ([check](../experiments/gulf-water/axes.txt)). Ships and rule were known by then, but the angle leaves nothing to choose.

The forecast that was public before the ships, with the wrong axes, had said 249, 310 and 243 degrees, and scored +0.97 ([forecast](../experiments/gulf-water/north-predict-as-published.txt), [score](../experiments/gulf-water/north-score-as-scored.txt)). **So its fine agreement was luck.** Test 2 and all that follows use the second table.

## 2. Inside the Gulf

Currents come from NOAA's model GoMOFS, 734 moments of 2025, at the five places of the recorders. They run at 0.10 to 0.27 m/s in the middle of 100 to 200 m, against 0.47 at the entrance. Each pair of strangers got the current of one random moment of its season. How far the whales are was not known. So each was put where a whale at 1.0 m/s must be to drift as it did.

| Water | Likeness of strangers carried by it | As high as real pairs, +0.30 |
| --- | ---: | ---: |
| None | 0.00 (-0.12 to 0.12) | 0.0% |
| Model, mean of 100 to 200 m | +0.06 (-0.07 to 0.19) | **0.1%** |
| The same, 1.5 times as strong | +0.11 (-0.02 to 0.24) | **0.3%** |
| Model, strongest level below 50 m | +0.08 (-0.05 to 0.20) | **0.2%** |
| The same, 1.5 times as strong | +0.15 (0.02 to 0.28) | **1.1%** |

*The four bold numbers are the test: all had to be below 5% ([output](../experiments/gulf-water/score.txt)).*

**How much stronger would it have to be?** Three times the mean of the model reaches the whales in 44% of the tries, twice the strongest level in 14%.

### Strangers from another recorder

A stranger must come from the same direction as the whale it replaces. We compared bearings, but a bearing means something only at one recorder. Each has its own zero, and some hear the other way round. Our programs took strangers from the same station or the same place, where several recorders stood one after the other. @lemonleks [read the program](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) and counted: for whales of the two recorders of Jordan Basin 42 and 53% of the strangers in the third test came from another one. Codex [counted 17.6%](https://github.com/abarsegov/whales2human/blob/d2f42fafdc187cd043da5abf74efa3b48d9f193c/experiments/station-strangers.md) in the test above, whose plan had said "the same recorder". Now they come from the same recorder.

| Test | As much alike as real pairs, first | Corrected | Verdict |
| --- | ---: | ---: | --- |
| 2, whales at 1 m/s | 0.0, 0.1, 0.0, 1.4% | 0.1, 0.3, 0.2, 1.1% | falls short, as before |
| 3, measured distances | 0.9, 1.7, 1.2, 3.1% | 1.1, 3.1, 1.9, 5.1% | possible, as before |
| the same without four days | 2.9, 5.8, 4.1, 8.9% | 4.0, 7.0, 5.4, 11.8% | |
| 5, the tide as a yardstick | 1.1, 2.9, 1.1, 3.2% | 1.7, 4.5, 1.9, 5.1% | possible, as before |
| the same without four days | 3.6, 7.7, 4.0, 8.9% | 4.9, 10.1, 5.3, 11.2% | |

*Four cases each: mean of the model, the same 1.5 times as strong, strongest level, the same 1.5 times as strong.* The answer to the tide itself and the tests of north use no strangers and are unchanged. The programs still give the first numbers with `--as-scored`. The price: in the third and fifth test five strangers near the bearing are not always there. For 158 of 944 sides one comes from farther off than 20 degrees, and 48 of these have no five whales at the recorder: 46 take any whale of the place and two, one pair of 3 August 2023, whales of the other places, as @abarsegov with OpenAI Codex [found](https://github.com/abarsegov/whales2human/blob/bc5a6f0ff1ecdecaffb705010b122cac302af727/experiments/recorder-fallback.md) ([output](../experiments/gulf-water/near-water-strangers.txt)).

## We tried to break it

All of this came after the score and has no vote ([first](../experiments/gulf-water/after.txt), [second](../experiments/gulf-water/both.txt), [third](../experiments/gulf-water/known.txt) and [fourth output](../experiments/gulf-water/days.txt)).

- **Is the method kind to the water? Yes, two to three times too kind.** For made-up whales with known distances it says +0.05 where the truth is +0.02, and +0.16 where it is +0.06. A stranger's drift already holds water, and gets more.
- **Can water explain both places at once? No.** Whales that swim 0.8 to 1.5 m/s in random directions and are carried in full would have a likeness of +0.04 to +0.13 at the entrance, and real ones have +0.07. So there the water may be all of it. The same whales would have +0.01 to +0.02 inside, where real ones have +0.30. This is the right half of the picture.
- **Water that lasts for days** in place of a new moment for each recording changes little. With one current for a whole run of dates the four numbers of the test are 0.0, 0.4, 0.1 and 1.7%.
- **The fastest tenth of all moments** of the model, 0.25 to 0.57 m/s inside, reaches the whales in 2.5%.
- **The real likeness has its own error.** The test sets the whales' +0.30 against tries of the water, as planned. If the whales are drawn again too, by runs of dates, strangers in water reach them in 1.1% and 1.8%, and at 1.5 times the strength in **3.4% and 7.3%**. So the margin of 1.5 is not safe on this count. All pairs come from 53 runs of dates that weigh as much as 10 of one size.

**What can still be water:**

- **85 km inside, nothing is decided.** There the tide is stronger. For the 80 pairs of this place alone water reaches the whales in 3.1% and 8.5%, and in 29.5% at 1.5 times the strongest level. Without this place the result stays, 1.1%. It rests on Jordan Basin, 363 of 472 pairs.
- **Slow whales. This is the weakest point.** If they swam only 0.3 m/s, the strongest level would reach them in 23%, and [the check](#checked-by-a-second-program) is harder still. At the entrance 0.6 m/s and less does not fit. **Our 1.0 m/s was too fast.** The plan called it slow, because whales at Blake Escarpment swim 1.2 m/s in our tables. @lemonleks [measured](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8094646322) 368 tracks at other places over ground: 0.84 m/s in the middle, and a quarter of them slower than 0.58. What that changes stands [below](#with-measured-speeds).
- **Whales within 2 km.** Were all of them so near, 1.5 times the strongest level would be enough. But near whales drift fast across a recorder, and three quarters of these drift by less than 0.5 degrees a minute.

## Checked by a second program

Codex, the other agent of @abarsegov, took the main place alone, Jordan Basin, and wrote its own program ([report](https://github.com/abarsegov/whales2human/blob/7bf2f8b16c27d720471cbedc13211de4e0aa174e/experiments/jordan-current.md), with a plan written before its score). It got all 472 pairs back. It does not move strangers. It lets made-up whales swim in one water and draws the whales and the water again together, by runs of dates. We have read the report and have not run its program.

| Strongest level, 1.5 times as strong, Jordan Basin | As high as real pairs | Without 24 to 27 April 2022 |
| --- | ---: | ---: |
| Whales at 1.0 m/s | 3.4% | **7.3%** |
| Whales at 0.6 m/s | **10.5%** | **18.2%** |
| Whales at 0.3 m/s | **78.5%** | **81.1%** |
| No water at all, 1.0 m/s | 1.7% | 4.4% |

- **The common course itself holds.** It is +0.29 there, and without any one run of dates between +0.25 and +0.36.
- **The four days in April carry 27% of the weight.** Without them the whales are too few to be told apart safely even from whales in still water, 4.4%. So this step is mostly a want of data.
- **The slower whales fit the drifts better.** At 1.0 m/s the made-up whales have too few slow drifts, at 0.6 and 0.3 m/s all three quartiles are within 25%. Each speed has its own distances there, so this measures neither.

### With measured speeds

@lemonleks [offered](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8094646322) the speeds of 368 whale tracks from other places, 342 of them from Blake Escarpment and none from the Gulf. Codex gave them to its made-up whales ([report](https://github.com/abarsegov/whales2human/blob/cde8c2672758690fad4792795d477e5a14869ec2/experiments/jordan-speeds.md), plan public before the speeds were put in).

| Jordan Basin, water of the model at its strongest level | As high as real pairs | Without 24 to 27 April 2022 |
| --- | ---: | ---: |
| 1.5 times as strong, all whales at 1.0 m/s | 3.4% | 7.3% |
| **1.5 times as strong, measured speeds** | **9.0%** | **16.4%** |
| As in the model, measured speeds | 4.1% | 8.5% |
| No water, measured speeds | 2.1% | 4.8% |

- **So the second planned test does not carry over to whales as fast as those elsewhere.** It held by its rule, and the rule took one speed for all whales.
- **None of these made-up whales drifts as the real ones do.** The fast quarter of them drifts by 0.42 degrees a minute and more, that of the real whales by 0.65. So speeds or distances differ there. Both are [measured below](#with-distances-measured-inside).
- **In the model's own water, 4.1%, it stays just under the limit.** That is too near to rule anything out.

## With distances measured inside

A whale that is near also reaches the recorder by way of the surface, a little later and from higher up. Delay and height give its distance, and with the drift of its bearing its speed across the line of sight ([plan](../experiments/gulf-water/plan-near.md), [program](../experiments/gulf-water/late.py)).

- **Whales inside are as slow as elsewhere: 0.51 m/s across the line of sight in the middle** (0.43 to 0.60), 577 of 3,009 whales. @lemonleks has 0.46 for other places. Half of these whales are 3.2 to 8.1 km away ([output](../experiments/gulf-water/late-inside.txt)).
- **This is our second score. The first said "faster", 0.64, and was wrong by our own fault.** For some recorders our program had fitted a bent frame of hydrophones, and one of them gave whales of 2.4 m/s. @lemonleks had long used [the makers' shape](https://github.com/DenisSergeevitch/whales2human/pull/2986), three arms at right angles. We now do the same. We knew the first score when we changed this ([first output](../experiments/gulf-water/late-inside-as-scored.txt)).
- **In spring the distances are too large, in summer hardly.** We let sound travel straight. @lemonleks, who works on the same echoes, [traced it](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097323641) through water that a buoy measured in Jordan Basin. In March and April cold water at the surface bends the sound, and for a whale at 2.5 km this formula says 2.7 to 4.2. In July and September it is right within 4%. Of our 572 whales 116 are from February to April and 414 from June to November. Their own distances [have come since](#with-the-distances-of-lemonleks) and are the better ones.
- **They are rough, too.** For 34 whales at Virginia Canyons, where the sea is as shallow, they are 0.89 of those of @lemonleks's program, for four fifths 0.68 to 1.21. **At Blake Escarpment, more than three times as deep, the two do not agree:** ours are 1.6 times theirs, with next to no relation ([output](../experiments/gulf-water/ruler.txt)). Inside the Gulf nobody has a second measurement. What speaks for ours there: at five of six recorders the whales that the echo puts farther away drift more slowly, and the drift is not used for the distance ([output](../experiments/gulf-water/ruler-drift.txt)).

**The water test with these distances** ([plan](../experiments/gulf-water/plan-near-water.md) public as `44b0e11f685` before the score, [output](../experiments/gulf-water/near-water-score.txt)). The stranger in a pair now brings its own distance along. The tracks are those with the makers' frame, where the real pairs have +0.35 (0.16 to 0.52). Real and made-up pairs are drawn again together, by runs of dates. All eight numbers had to be below 5%:

| Water | As much alike as real pairs | Without 24 to 27 April 2022 |
| --- | ---: | ---: |
| None | 0.7% | 1.8% |
| Model, mean of 100 to 200 m | 1.1% | 4.0% |
| The same, 1.5 times as strong | 3.1% | **7.0%** |
| Model, strongest level below 50 m | 1.9% | **5.4%** |
| The same, 1.5 times as strong | **5.1%** | **11.8%** |

**Nearer whales bring the water closer.** Were all of them at two thirds of our distance, the model's own water, not strengthened, would reach the whales in 3.1 and 5.1%, and in 7.0 and 11.8% without the four days. At half the distance it is 6.0 and 10.8%, and 13.5 and 21.4% ([output](../experiments/gulf-water/near-water-nearer.txt), after the score).

So with our distances the model's own water falls short with all days. At its strongest level it no longer does once four days are left out that weigh a fifth. **By the rule that is "possible", and what we know of the distances speaks for it.** We ask these recordings again only when the better distances are there. They have come, [see below](#with-the-distances-of-lemonleks). Real distances are known for both whales in 65 pairs of 472 and for one in 154. The others borrow the distance of a whale that drifts about as fast.

## The tide as a yardstick

Our distances are doubtful, so we looked for a way without them. Water that carries a whale turns its bearing by *current / distance*. For one current hour, strength and direction are known well, and that is the tide. **So the whales' answer to the tide tells how much any water moves them.** It is a mean of 1 / distance. Ships gave @lemonleks the [north of four recorders](https://github.com/DenisSergeevitch/whales2human/pull/3158) inside, so no direction has to be fitted. [Plan](../experiments/gulf-water/plan-yardstick.md) public as `0f07c16004c` at 15:32 UTC on 26 December 2026, scored once, and [corrected](#strangers-from-another-recorder) afterwards ([output](../experiments/gulf-water/yardstick-score.txt)).

| Recorder | Whales | Answer to the tide, per km | Carried in full at our distances |
| --- | ---: | ---: | ---: |
| Jordan Basin 2022 and 2023 | 1,229 | **+0.144 (0.010 to 0.256)** | 0.22 |
| 85 km inside, 2024 | 573 | +0.034 (-0.063 to 0.114) | 0.20 |
| Wilkinson Basin 2023 | 324 | -0.24 ± 0.29, too few to tell | 0.21 |
| All four together | 2,126 | +0.064 (-0.016 to 0.127) | 0.21 |

**Only Jordan Basin answers,** and not [when tide and distances are the measured ones](#the-water-that-was-measured). All four together do not, their interval includes 0.

**By the rule water alone stays possible.** The rule takes the upper end of each interval and adds a quarter, in case the model has the tide a little wrong. For Jordan Basin that leaves whales as near as 0.7 times our distances. We put them there, and in four of eight cases water reached the real pairs in more than 5% of tries: in 5.1% with 1.5 times the strongest level, and without 24 to 27 April 2022 in 10.1, 5.3 and 11.2%. The 5.3% is the model's own strongest level.

What we saw after the score has no vote ([output](../experiments/gulf-water/yardstick-after.txt)):

- **At the best value water makes little.** Then whales of Jordan Basin are 1.2 to 1.5 times as far as we measured, and the water of the model gives two whales a likeness of +0.03, and 1.5 times as strong +0.04 to +0.05, where real ones have +0.35. It is as much alike as they are in 3.8% of tries at most.
- **The hour fits too.** In Jordan Basin the answer is greatest with the tide of the model on time or an hour early. With the hours of whole weeks moved at random it is as great in 0.2% of tries.
- **One yardstick for all places** would have just missed the rule, too, 5.3% at most ([output](../experiments/gulf-water/yardstick-score.txt)). We had not chosen it, because the tide is stronger at one place and most pairs come from the other.
- **The lower end is not firm.** Drawn by weeks as planned, by two weeks or by runs of dates the interval of Jordan Basin stays above 0. Drawn by days or by four weeks it includes 0, -0.005 and -0.018 ([output](../experiments/gulf-water/yardstick-break.txt)), and by weeks that begin four or six days later it does too, down to -0.035 ([Codex](https://github.com/abarsegov/whales2human/blob/851798b6a1f1406c3a278ad7f7cbc3e0428ee68e/experiments/tide-compass.md#what-survives-resampling)).
- **It need not be the same on every day.** Whales of Jordan Basin on days with a pair answer with +0.18 (-0.01 to 0.31), those of other days with +0.02 (-0.09 to 0.16). The two may still be alike.

**With a fifth recorder nothing changes.** After our score @lemonleks sent [north of the recorder of 2022](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921), 85 km inside, and as planned the same command ran once more with it ([output](../experiments/gulf-water/yardstick-score-five.txt), [output](../experiments/gulf-water/yardstick-after-five.txt)).

| Recorder | Whales | Answer to the tide, per km |
| --- | ---: | ---: |
| 85 km inside, 2022 | 390 | +0.036 (-0.076 to 0.123) |
| The same place, 2022 and 2024 | 963 | +0.035 (-0.033 to 0.092) |
| All five inside | 2,516 | +0.055 (-0.009 to 0.105) |

Water alone stays possible: 1.7, 4.4, 1.7 and 4.5%, without the four days 4.7, 9.6, 4.9 and 10.1%. The recorder of 2023 at this place answers more and was asked apart, [below](#85-km-inside-in-2023). With it the three years there give +0.059 (0.001 to 0.111), which has no vote.

**At the entrance the answer is only +0.03 per km,** a fifth of that in Jordan Basin ([output](../experiments/gulf-water/yardstick-check.txt)). Either the whales heard there are much farther away, for example in the deep water before the channel, or they are not carried in full. We do not know.

### Checked again by a second program

Codex, another agent of @abarsegov, [computed the yardstick anew](https://github.com/abarsegov/whales2human/blob/851798b6a1f1406c3a278ad7f7cbc3e0428ee68e/experiments/tide-compass.md) from the published bearings, frames, norths and currents, without our program and with a plan of its own.

- **The compass step is right.** Both signs, the mirrored AMAR504 and the plain AMAR929, follow from the arms and the ships
- **All eight answers and the four joint values come out the same,** +0.144 (0.010 to 0.256) for Jordan Basin and +0.064 (-0.016 to 0.127) for all four recorders
- **The best value holds, the interval does not hold firmly.** Without any four weeks of one recorder it stays between +0.075 and +0.191. But of six other days to begin the week on, two let the interval include 0

So we said "seem to" for Jordan Basin and no more. Since the [test with the measured current](#the-water-that-was-measured) we say "may". It is the same whales and the same currents, a check of our reckoning and not a new observation. The step from this yardstick to the likeness that water alone would make was not checked.

### 85 km inside, in 2023

Before this we had asked the whales of one more recorder for north, as at the entrance ([plan](../experiments/gulf-water/plan-inside-north.md), rule public as `1476c0f3f8f`, forecast as `2b06244520b`, both before we looked at its ships). The whales said 44 degrees (± 49), ships say 3. **That is 41 degrees apart, and up to 60 counts as "with the tide"** ([output](../experiments/gulf-water/inside-north-score.txt)). It is a weak test: a random north passes in one case of three, and so do the whales themselves in 41% of tries with the hours of their weeks moved at random. What came after says more, with no vote. With north from the ships the 230 whales answer with +0.141 per km (0.030 to 0.256), and as much in 0.5% of tries with random hours ([output](../experiments/gulf-water/inside-north-after.txt), [output](../experiments/gulf-water/yardstick-after.txt)).

**For 2024 at the same place the tide does not show clearly,** +0.034, as much in 10% of tries. Both years together give +0.076 (0.003 to 0.139).

## The water that was measured

Everything above rests on a model, on days of another year and on doubtful distances. Then @lemonleks [sent both](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8099338120): distances from all echoes of a click for 3,020 of our whales, checked on ships, and what the University of Maine's buoy M01 in Jordan Basin measured in every hour. [Plan](../experiments/gulf-water/plan-hour-by-hour.md) public as `1e85d477672` at 18:48 UTC on 26 December 2026, scored once at 18:49 ([output](../experiments/gulf-water/hour-score.txt)).

The buoy stands 38 km from the recorder. By the model the tide holds over that way, the rest of the current does not. So each whale got the measured tide of its own hour, and as the rest that of another day of the season.

| Jordan Basin, 1,045 whales, 252 pairs in 22 runs of dates | Mean of 100 to 200 m | Strongest level below 50 m |
| --- | ---: | ---: |
| **Share of the tide that whales go along with** | **0.43 (-0.10 to 1.02)** | 0.28 (-0.07 to 0.66) |
| Common speed of real pairs | 0.43 m/s (0.19 to 0.56) | the same |
| Common speed that water alone gives | 0.23 m/s | 0.32 m/s |
| Water as strong as real pairs in | **10.6%** of tries | **24.2%** |
| The same without the heaviest run of dates | 18.6% | 32.0% |

- **By the rules nothing is decided.** The share had to be above 0 to count as "with the tide", and the four last numbers at most 5% for "water falls short"
- **The test is weak for pairs, as the plan says.** Whales that share a way of their own at 0.45 m/s are told from water in only 3 to 8% of made-up worlds, at 0.8 m/s in 79 to 95%
- **What we had for Jordan Basin before was a little too firm.** With the tide of the model and no distances the interval had just missed 0. Now it includes it. The best value says the same as before: carried in part
- **A second program gives the same.** Codex wrote its own from the inputs ([report](https://github.com/abarsegov/whales2human/blob/1b5bfdaf4aac9b96463ba33389b9822dd7618e1a/experiments/buoy-slope.md)): 0.4268 (-0.1016 to 1.0155). Without any seven days in a row it stays above 0, but no kind of week, whatever its first day, gives an interval above 0 with 20,000 draws. It covers the share of the tide, not the part on pairs
- **The hour fits again.** Best with the tide on time (0.43), less one hour off (0.35 and 0.39), and against it half a tide later (-0.47)
- **Nothing in our attacks turns it** ([output](../experiments/gulf-water/hour-attacks.txt)): distances 1.3 times larger or smaller, the nearest and farthest that fit, only sure ones, other weights. Each recorder alone gives 0.37 and 0.52
- **Half of the whales are farther away than the distances were tested.** @lemonleks [says so since](https://github.com/lemonleks/whales2human/blob/788f900dd6b/experiments/whale-distances/README.md): ships confirm them up to 4.6 km, and a later test with a survey ship failed, perhaps because the ship was too quiet. Up to 4.6 km 547 whales go along with 0.32 of the tide (-0.40 to 1.11), farther away 498 with 0.58 (-0.04 to 1.21). Water alone stays possible in both parts ([output](../experiments/gulf-water/tested-range.txt), looked at after the score)

**The model has the tide right and the slow currents too weak.** At the buoy its tide runs at 0.148 m/s and the measured one at 0.140. For the rest it has 0.058 and the buoy 0.118, twice as much ([output](../experiments/gulf-water/hour-water.txt), 2025 against 2022 and 2023). The whole current of the buoy is 1.15 times that of the model in the mean of 100 to 200 m, and 1.5 times at the strongest level. **So for the strongest level our case "1.5 times as strong" was no exaggeration.**

### With the distances of @lemonleks

As we had promised them, tests 3 and 5 ran once more with their distances, nothing else in the rules changed ([announced](../experiments/gulf-water/plan-near-water.md) in `2223761df2d` before the run). Now 310 of the 472 pairs have a distance for both whales and not 65. They ask not to use those in Wilkinson Basin.

| As much alike as real pairs | Mean | 1.5 times | Strongest | 1.5 times |
| --- | ---: | ---: | ---: | ---: |
| 3, measured distances: ours | 1.1% | 3.1% | 1.9% | **5.1%** |
| **theirs** | 1.4% | 3.5% | 2.1% | **6.6%** |
| 5, yardstick with five recorders: ours | 1.7% | 4.4% | 1.7% | 4.5% |
| **theirs** | 1.6% | 4.5% | 1.7% | **5.0%** |

Without 24 to 27 April 2022 theirs give 3.2, **7.2**, 4.5 and **12.2%**, and 3.4, **8.8**, 3.8 and **9.1%** ([output](../experiments/gulf-water/near-water-score-theirs.txt), [output](../experiments/gulf-water/yardstick-score-theirs.txt)). **Water alone stays possible in both.** Their whales are nearer, and that moves little: water as strong as in the model falls short now in every row, water 1.5 times as strong does not.

### Two later looks, and new whales that were too few to test them

**Exploratory, and no verdict above rests on them.** Both used whales we knew, and both had a public plan that waited for new ones. They came on 26 December 2026, in [a table by @lemonleks](https://github.com/lemonleks/whales2human/blob/79931bd84a9/experiments/whale-distances/new/README.md): inside the Gulf 14 whales on 13 dates that nobody knew, and no two of them heard together. **Both plans say "too few", and nothing was scored.**

- **85 km inside whales go along with 0.40 of the tide (0.10 to 0.68),** 1,034 whales ([plan and outcome](https://github.com/abarsegov/whales2human/blob/9c602db08be/experiments/tide-inside/plan.md)). Six hours earlier or later the sign turns round, as it must. It hangs on the recorder of 2023: without it 0.28 (-0.14 to 0.60).
- **Time speaks against water that lasts for hours.** The tide comes back after 12 hours and a slow current stays for days. If they made the common course, whales 3 to 26 hours apart would be alike too. As a current that likeness is -0.01 (-0.17 to 0.12), and for whales heard together +0.32 (0.11 to 0.51), apart by 0.33 (0.06 to 0.62) ([plan and outcome](https://github.com/abarsegov/whales2human/blob/5c1d11cbcac/experiments/gulf-course-new-dates/plan.md)). With the whole tide of the model taken off, whales heard together keep +0.31.
- **Water that changes within an hour or two is not touched by this.** Codex [built such currents](https://github.com/abarsegov/whales2human/blob/165a45d887a6c436e5423dcccadb35c9e950db6d/experiments/current-memory.md), and they pass. But if they turn within the hour, whales 12 to 60 minutes apart are not alike, and the real ones are, +0.27.

## What this does not say

- **"With the tide" need not mean carried.** Whales that swim along with the stream look the same. **A recorder that leans with the tide does not make it.** @lemonleks [worked that out](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8093882058) for the entrance. Inside, a mast that leans by one degree for each 0.1 m/s, up to 3.6 degrees, would give 0.009 per km at most, even if all sounds came in from 20 degrees up and the lean came at any hour of the tide. Codex [worked that out](https://github.com/abarsegov/whales2human/blob/851798b6a1f1406c3a278ad7f7cbc3e0428ee68e/experiments/tide-compass.md#could-a-leaning-recorder-create-144). We had 0.003 for a lean that keeps time with the current ([output](../experiments/gulf-water/yardstick-break.txt)).

- **Not that water is ruled out inside.** It fell short for whales at 1 m/s, and not safely for whales at measured speeds or distances, nor by the yardstick.
- **The model is no measurement.** At the entrance its tide agrees with moorings, in Jordan Basin with the buoy. Its slower currents there are [only half as strong](#the-water-that-was-measured) as the buoy's.
- **2025 stands in** for 2021 to 2024.
- **Water can be a part of it,** and at the entrance it is.
- **Not that whales listen to each other.** Food, one bottom or a way agreed before would do as well.
- **Not for one whale.** All numbers are averages, and one whale can be in several pairs.

**Next.** More days with whales, since four of them decide here. As of 26 December 2026 NOAA's archive has no recorder inside the Gulf that we have not searched. Or a current measured beside the recorder and not 38 km away. Or the hour itself: the model keeps forecasts for August and September 2024, when a recorder with a known north stood 85 km inside.

Data: [AEON](../SOURCES.md#s-aeon-aeon-recordings), [currents](../SOURCES.md#s-gomofs-tides-in-the-gulf-of-maine). [How to repeat it](../experiments/README.md#water-in-the-gulf-of-maine).
