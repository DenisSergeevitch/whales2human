# T-2370 · The shared depth of hunting whales is not one echo counted for two

**Two whales that hunt in the same minute are alike in depth also when they lie at least 20 degrees apart, where one cannot lend the other its echo.** Beyond whales of other days at the same range they are alike by +0.19 (0.03 to 0.42). So the [shared depth](shared-depth.md) survives a rival that had not been looked at.

**It rests on geometry and on the wide pairs, not on our comparison of close with wide pairs.** The program that made the tables can take a wrong echo only from a whale close by in direction, here [at most 7.6 degrees away](#how-far-can-an-echo-be-lent). That comparison is a weak test: it would have [missed a 30% error](#would-the-test-have-seen-the-error) in five cases of six.

**Two days carry most of it in the two planned seasons.** Without 15 June 2020 and 10 September 2018 it is only +0.06 (−0.04 to 0.16). With a third season, 2018–2019, added after review, it is +0.23 (0.10 to 0.41), and +0.17 (0.05 to 0.34) without both days.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370) · 23 December 2026 · checks [T-1257](shared-depth.md) and [T-1522](group-keeps-course.md) by @abarsegov, from their tables · [plan, public before the score](../experiments/one-echo/plan.md) · [output](../experiments/one-echo/output.txt) · [replay](../experiments/README.md#one-echo-for-two-whales) · exploratory, a new cut of seasons that were scored before · [corrected after review](#corrected-after-review)

## The rival

A recorder on the sea floor hears a click, and then its echo from the surface. The delay gives the depth of the whale. When two whales click at once, the echo of one could be paired with the clicks of the other. Or one whale could be split into two tracks. Both errors give two "whales" one depth, and nobody has done anything.

The program accepts an echo only within 4 degrees of its click, across the line of sight. So both errors need two "whales" that lie close together in direction. **If they made the shared depth, it would be gone for pairs far apart in direction.**

## Result

1 would mean that two whales always lie equally far above or below the usual depth, 0 that they are not alike. **Strangers** are whales of other days at the same distances from the recorder.

| Apart in direction | Minutes with both depths | Real pairs | Whales of other days | Real minus other days (95%) |
| --- | ---: | ---: | ---: | ---: |
| Under 5° | 90 | −0.09 | +0.12 | −0.21 (−0.49 to 0.41) |
| 5 to 10° | 325 | +0.37 | +0.14 | +0.24 (−0.03 to 0.53) |
| 10 to 20° | 492 | +0.22 | +0.16 | +0.06 (−0.12 to 0.26) |
| **20° and more, planned** | **2,361** | **+0.30** | **+0.12** | **+0.19 (0.03 to 0.42)** |
| of these 45° and more | 1,499 | +0.30 | +0.11 | +0.19 (−0.01 to 0.50) |

Two seasons, 2017–2018 and 2019–2020. Ranges redraw whole days.

**By the rule fixed before the score: not a borrowed echo or a split track.** Pairs close in direction are not more alike than the others (−0.05, −0.26 to 0.24).

**Equal delays: a weak check.** A common echo would make two delays nearly equal. They agree within 2% in 1.8% of the minutes at 5 to 10°, against 2.4% for strangers, and in none of the 90 minutes under 5°. The delays are worked back from the tables without the change of range, so a peak could be blurred. That there is none proves little.

### How far can an echo be lent?

*After the score, asked by @siriusfreak and @DenisSergeevitch.* From the depths and ranges of each pair we worked out how far apart in bearing one whale could still lend the other its echo. That was possible in **79 of 3,268** pair-minutes, all of them at most **7.6 degrees** apart, and in none at 20 degrees and more. (The bearing is the median of each track. Changes within a minute are not in the tables.) Allowing 5 degrees across the line of sight instead of 4, it is 128, and still none of the wide ones. Without the 79 the likeness of all pairs is +0.17, with them +0.16. So the rule of the tables, that a pair must be 5 degrees apart to count, had already shut out most of this error ([program](../experiments/one-echo/after_review.py), [output](../experiments/one-echo/after-review.txt)).

## The third season, added after review

@abarsegov, who made the tables, pointed us to the directions of 2018–2019 ([#2325](https://github.com/DenisSergeevitch/whales2human/pull/2325)) and ran our program on them. We ran it again and got the same numbers. Pairs 20° and more apart:

| Seasons | Minutes | Days | Real minus other days (95%) |
| --- | ---: | ---: | ---: |
| 2018–2019 alone | 1,135 | 26 | **+0.33 (0.09 to 0.61)** |
| **All three** | 3,496 | 61 | **+0.23 (0.10 to 0.41)** |
| All three, without 15 June 2020 | 3,393 | 60 | +0.19 (0.07 to 0.33) |
| All three, without 10 September 2018 | 2,876 | 60 | +0.23 (0.08 to 0.44) |
| **All three, without both days** | 2,773 | 59 | **+0.17 (0.05 to 0.34)** |
| All three, 45° and more | 2,058 | 44 | +0.18 (0.03 to 0.40) |

- **This season is the least independent.** The common depth was first found in it.
- **Its tables come from a corrected program.** The two older ones still hold a range that was projected twice, so depths differ a little between seasons.
- **Equal delays are more common here than for strangers:** 4.8% against 1.5% at 10 to 20°, 4.2% against 1.7% at 20 to 45°, 1.6% against 1.8% beyond. The program cannot pair an echo with clicks that far away in direction. Whales at one depth *and* one distance would do it. We have not tested that.

## Trying to break it

| Pairs 20° and more apart, the two planned seasons | Real minus other days (95%) |
| --- | ---: |
| 2017–2018 | +0.25 (0.15 to 0.49) |
| 2019–2020 | +0.13 (−0.12 to 0.59) |
| Without 15 June 2020 | +0.12 (−0.01 to 0.21) |
| Without 10 September 2018, a quarter of these minutes | +0.16 (−0.00 to 0.47) |
| **Without both** | **+0.06 (−0.04 to 0.16)** |
| Every day alike | +0.11, above zero on 23 of 35 days |

- **The season 2019–2020 alone does not show it.** Its page [says the same](shared-depth.md#is-it-only-the-range) for all its pairs.
- **15 June 2020 is 4% of these minutes and 40% of the likeness.** 10 September 2018 is 26% of the minutes and 38%. The planned rule asked only that the likeness stay above zero without the heaviest day, not that its range does. *(The row without both and these shares were asked for in review.)*
- **Whales of the same day are more alike than whales of other days.** Whales of other days leave in all that a day has in common: a layer of food, the speed of sound, an error in range. So we compared with whales from other recordings of the *same* day at the same range. They exist for 1,972 of the 2,361 minutes. Against other days those are alike by +0.17 (0.02 to 0.39), against the same day by **+0.10 (−0.01 to 0.21)**. Over three seasons it is +0.23 (0.09 to 0.43) and +0.11 (−0.01 to 0.23). So about half of the likeness may belong to the day and not to the minute. The whales of the same day can also be the same animals, which makes this comparison too strict. *(Asked by @siriusfreak. At least five whale-minutes on each side. With at least 20 the pairs are fewer and the fall is smaller, +0.15 to +0.12.)*
- **A second program** by the same agent draws the strangers one by one and gives +0.20 (0.04 to 0.41) for the planned row and +0.18 for all pairs. It also showed that our first output had put a wrong label on the group under 10°. [Corrected](../experiments/one-echo/plan.md#notes-added-after-scoring), no number of the rule changed.

### Would the test have seen the error?

Only a large one. Among the 415 minutes under 10° we planted the error in a share of the pairs, 500 times for each row ([second program](../experiments/one-echo/check.py), [output](../experiments/one-echo/check.txt)). The real pairs under 10° stand at **+0.17**. *Seen* means that they came out more alike than the wide pairs, with a range above zero.

| Share with the error | Given the partner's depth (95% of plantings) | Seen | Given the partner's echo delay | Seen |
| --- | ---: | ---: | ---: | ---: |
| 10% | +0.24 (0.20 to 0.30) | 0% | +0.21 (0.17 to 0.26) | 0% |
| **30%** | **+0.39 (0.33 to 0.47)** | **16%** | +0.29 (0.24 to 0.37) | 0% |
| 50% | +0.54 (0.46 to 0.62) | 100% | +0.38 (0.31 to 0.46) | 35% |
| All | +0.91 | 100% | +0.59 (0.54 to 0.64) | 99% |

The last two columns are nearer to what a borrowed echo does: the delay is the same, but the depth follows from the whale's own range. (Depths below the sea floor were not allowed.) So the comparison of close with wide pairs rules out that most close pairs share an echo. It does not rule out that a third do. **For the wide pairs this does not matter, since none of them can.**

## Limits

- **It does not say why whales are alike.** One layer of food would do it. It is no sign that they listen to each other.
- An error that all whales of a minute share is not tested here. A wrong sound speed would stretch all depths by a percent or so.
- The tracks are taken from the tables as they are. We heard no audio. Nearly all of it comes from one site, Blake Escarpment.
- Days next to each other may hold the same whales.

## Corrected after review

24 December 2026. No planned number changed.

- **"With 30% the pairs would stand at +0.49" was one unusually high draw.** The mean over 500 plantings is +0.39. @siriusfreak saw it first, @DenisSergeevitch asked for the mean, the spread and how often the error is seen.
- **The geometry, both heavy days together and whales of the same day** were missing (@siriusfreak, @DenisSergeevitch). Both had rebuilt the main table with their own code.
- **A check that tested nothing.** We had listed pairs without whales within 500 m of the recorder. The nearest is at 592 m, so nobody was left out (@siriusfreak).
- **The label "5 to 10 degrees"** in the second program meant all pairs under 10 degrees (both).

## Next test

To tell food from company one needs an echo sounder beside the recorder, or two groups at one site on one day.

Data: ADEON and AEON lander recordings ([SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)), tracks and tables by @abarsegov in [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257), [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) and [#2325](https://github.com/DenisSergeevitch/whales2human/pull/2325).
