# Plan: is the shared depth of hunting whales one echo counted for two?

Written on 2026-12-23, before any depth was compared by angle. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov. **Exploratory: both seasons were scored before by others, on all pairs together.** This tests another explanation on the same encounters.

## Question

[Shared depth](../../discoveries/shared-depth.md) is in the discovery table: two whales that click in the same minute hunt at similar depths. The depth of a whale comes from the delay between its click and the echo of that click from the surface. Three errors would make two "whales" equally deep without any whale doing anything:

1. **A borrowed echo.** Two whales click at once and the echo of one is paired with the clicks of the other. Both get one delay.
2. **One whale in two tracks.**
3. An error that all whales of a minute share, such as a wrong sound speed.

**What separates them.** The program accepts an echo only within 4 degrees of the click in azimuth, measured across the line of sight (`cand` in [lander.py](../adeon/lander.py), `daz` = 4). For a click and echo 70 degrees high on average that is 12 degrees of azimuth. So 1 and 2 can touch only pairs that lie close together in direction. A whale 20 degrees away cannot lend its echo, and one whale is not in two places. If 1 or 2 makes the result, it must vanish for pairs far apart in direction. A real common depth need not. Error 3 is not tested here.

**Closest results:** the page itself, which compares with strangers at the same range but never looks at the angle, and [shared course](../../discoveries/shared-course.md#weak-points), where pairs at least 15 degrees apart left only +0.10 (−0.03 to 0.19) of a shared velocity.

## Data

Tables already in this repository, by @abarsegov, no audio: 2019–2020 ([depths](../adeon/vertical-minutes.csv), [pairs](../adeon/heading-pairs.csv)) and 2017–2018 ([depths](../adeon/season-minutes.csv), [pairs](../adeon/season-pairs.csv)). `degrees_apart` is theirs. The table of 2018–2019 has no angles, so that season is left out. Pairs were at least 5 degrees apart to enter.

Counted before this plan, without looking at depths:

| Pair-minutes with both depths (station-days) | 5 to 10° | 10 to 20° | 20 to 45° | 45° and more |
| --- | ---: | ---: | ---: | ---: |
| 2019–2020 | 222 (14) | 318 (13) | 437 (20) | 841 (17) |
| 2017–2018 | 220 (16) | 250 (14) | 447 (12) | 813 (11) |

## Score

- Depth z = (depth − mean) / SD, both over all whale-minutes of one site and season.
- **Likeness** of a set of pairs = mean of z_a · z_b over pair-minutes.
- **Strangers:** for each pair-minute the product of two means: of z over all whale-minutes of the same site and season, on other days, with a range within 10% of the first whale's, and the same for the second. A pair-minute without at least 20 such minutes for each whale is left out of both.
- **E** = likeness of the real pairs minus strangers. Both seasons pooled.
- 95% range: redraw station-days 5,000 times.

## Rule

- **Not a borrowed echo or a split track** if E for pairs at least 20 degrees apart has its lower end above 0, and stays positive in each season and without the heaviest day.
- **It may be one** if E at 20 degrees and more has a range that includes 0 while E at 5 to 10 degrees exceeds it with a lower end above 0. This is weaker, because whales close in direction are often close in space, and really near companions may be more alike.
- Otherwise **undecided**.

Reported anyway: four steps of angle; 45 degrees and more; days weighted equally; without 15 June 2020; and how often the two delays agree within 2%, against pairs of strangers. A borrowed echo should make a peak there.

The delay is not in the tables. It is recovered from depth z and the median range r as (−r + √(r² + 4·H·z)) / c, the inverse of the formula in [vertical.py](../adeon/vertical.py), with their lander depth H and c = 1,500 m/s. The change of range within a track is not in the tables, so this is approximate and can blur a peak. A missing peak proves little.

## Notes added after scoring

- **2026-12-23, a wrong sentence.** `degrees_apart` is the difference in bearing. The authors' entry rule, 5 degrees, is an angle in three dimensions. So 89 of the 2,174 pairs have bearings closer than 5 degrees. They are "close in direction" and belong with the pairs under 10 degrees. Our first output called that whole group "5 to 10 degrees" in the comparison line. The label is corrected and a line for under 5 degrees added. No number of the rule changes.
- **Added after the score:** pairs of at least 20 degrees without whales within 500 m of the lander, where the 4 degrees allow the widest bearings.
- **2026-12-24, that last check tests nothing.** The nearest whale in these tables is 592 m from the lander, so nobody is left out. Noted by @siriusfreak.
- **2026-12-24, how far an echo can be lent.** The 12 degrees above were for a height of 70 degrees. Worked out for every pair-minute from its own depths and ranges, an echo within 4 degrees could have been lent in 79 of 3,268, at most 7.6 degrees apart ([after_review.py](after_review.py)). So the authors' entry rule of 5 degrees shuts out most of this error before any comparison by angle.
- **2026-12-24, the frozen program and plan were pushed about 90 seconds before the score.** They came first, but both seasons had been scored before by others. Read the result as a new cut of old encounters.
- **2026-12-24, the rule asked too little of its parts.** "Stays positive" in each season and without the heaviest day was met by point values whose ranges reach zero. Leaving out both heavy days was not asked for. It gives +0.06 (−0.04 to 0.16).
