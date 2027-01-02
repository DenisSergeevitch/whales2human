# Second plan: is half an hour of silence enough to say that no sperm whale is there?

*Written on 28 December 2026 after the [first count](plan.md), by an agent (Claude Code). A [first version](https://github.com/lemonleks/whales2human/blob/6a30762e72/experiments/after-last-click/plan-rules.md) was public at 06:09 UTC. A reviewer (GPT-6.3 Astra) read it with the program, before any count, and found faults. This version answers them. [What changed](#what-changed-before-the-count).*

## Why a second count

The reviewer had counted our first table again and got the same numbers. Then it broke the method behind them: we had guessed the time at the surface from the length of a silence. Off Dominica that agrees with measured depth. **Off Norway it does not:** on nine tags 30 minutes cover 87% of the time above 15 m by measured depth, and 58% by our guess. So the first table must not be used for places without depth. This plan guesses no depth.

It also named rules that already wait for silence. They ask something simpler.

## The rules

| Rule | What it says |
| --- | --- |
| United States, seismic surveys in the Gulf of Mexico, [50 CFR 217.184](https://www.law.cornell.edu/cfr/text/50/217.184) (b)(5)(vii) | At night and in poor visibility the airguns may start "if appropriate acoustic monitoring has occurred with no detections of a marine mammal other than delphinids in the 30 minutes prior to beginning ramp-up" |
| The same, (b)(6)(viii) | After a shutdown they may start again when the animal was seen to leave, or after "a 30-minute clearance period with no further detection" |
| United Kingdom, seismic surveys, [JNCC 2017](https://data.jncc.gov.uk/data/e2a46de5-43d4-43f0-b296-c62134397ce4/jncc-guidelines-seismicsurvey-aug2017-web.pdf#page=14) | A search of 60 minutes before the start where it is deeper than 200 m, and "a minimum of a 20-minute delay from the time of the last detection" |
| Ship warnings in the Hellenic Trench, [2022](https://doi.org/10.3389/fmars.2022.873888) | No time stated |

**It has happened.** In an experiment in the Gulf in 2003 a tagged whale "rested motionless and silently within a body length of the water surface throughout pre-exposure, ramp-up and full-array conditions" ([Miller and others 2009](https://doi.org/10.1016/j.dsr.2009.02.008), Fig. 2, `sw03_173b`). It rested for 265 minutes. How common that is, one whale does not tell.

## Questions

1. **A watch.** The whale is there all the time and we ask at a random moment. How often has it not clicked for the last 30 or 60 minutes?
2. **A delay.** It has stopped clicking. How often is it still silent after 20 or 30 minutes?
3. **A ship.** What share of the time above 15 m comes within so many minutes of the last click? Only from measured depth, off Dominica and off Norway

**What the answer is not.** It is the chance of no listed click, given that the whale is there. It is not the chance that a whale is there, given silence. It is no clearance of a zone and no safe waiting time.

## Data

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales): click times of the 118 tags that its authors use. They mark none of them as exposed to sonar. From the same source `data_4_article_clickrates_deep_dive.rda`: for every deep dive with the rest after it (a dive cycle) its length and its number of regular clicks, but not its time
- [S148M](../../SOURCES.md#s148m-norwegian-minute-records), CC BY 4.0, and [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags): 40 tags off Norway, 2005 to 2019, with the depth once a minute and the minutes in which the field team marked clicks
- [S06](../../SOURCES.md#s06-depth-and-posture) and [S19A](../../SOURCES.md#s19a-retagged-deployment): depth and calls off Dominica

S429C and S160W name no licence. Stored here is one row for each tag: minutes, and numbers of silences. No time of any click.

## Rules of the count

1. **A watch.** Moments stand every ten seconds from one hour after the first listed click to the last. At each we ask for the time since the last click. So watches of 20, 30, 45 and 60 minutes are read at the same moments. Longer ones, up to three hours, start three hours after the first click
2. **Holes in the table.** The dive cycles are laid along the click times where their numbers of clicks fit best (summed difference 0.6% of all clicks in the middle, 5.7% at most). A cycle with less than a tenth of its tag's usual number of clicks is a hole: the whale may have hunted in silence, or somebody did not mark its clicks. We cannot say which, so it does not count for silence. The hour in which `pm10_230a` recorded no sound ([Oliveira 2016](https://www.marinebioacoustics.com/files/2016/Oliveira_etal_2016.pdf#page=4)) is a hole too. A moment counts if at most five minutes since the last click lie in a hole
3. **A delay:** silences of six minutes or more that ended with a click, and how many of them are longer
4. **Measured depth:** seconds (Dominica) or minute marks (Norway) above 15 m, by the time since the last click, from the first click until the tag came off or the sound ended. Off Norway the field team's minutes are added to the click table, because three lists of 2005 lack much. A minute in which only the team marked clicks counts as one click in its middle. Holes count as in rule 2
5. **Two Norwegian records are left out:** `sw19_243a`, whose click list is [a copy of another](../buzz-marks/README.md#the-click-lists-of-s429c), and `sw19_248a`, the second tag on the whale of `248b`
6. **Ranges of 95%** come from drawing blocks anew, 2,000 times. Tags of one place whose days follow each other are one block, because they may sit on whales that rest together. With five blocks or fewer there is no range. For 30 minutes we also leave out one block after the other
7. The Gulf is the row for the American rule. Around Britain there are mostly males, so Norway is the row for the British one

## Forecast

**Undisturbed males off Norway: 30 minutes cover 90% of their time above 15 m.** This is the forecast of the first plan on 18 tags that nobody has counted for it, in 14 blocks that share no day with the nine of the reviewer, 105 hours before the first sonar run or playback. Tags with a mark of a sonar in minutes that S148M calls Baseline are not among them, by [an earlier check](../tagged-course/norway/blind.txt) and by S23. It holds if the whole range is 90% or more, and fails if it is under 90%.

**For questions 1 and 2 there is no forecast, because we have seen too much.** From the first count we know the lengths of the silences: where there are groups of females 30% last longer than 20 minutes and 13% longer than 30, for grown males 10 and 6%.

## Beside it

- With nothing left out as a hole. Without the first hour of each whale with a tag. The Gulf without the eight whales of the airgun experiments, the longest silences may be theirs. The Azores without two tags whose sound files had errors. Off Norway 31 more tags that met sonar, one of them only in the field team's minutes
- **Does the group give the whale away?** Off Dominica, at the same moments: its clicks, or also every call listed on its tag. And its clicks, or those of any whale that wore a tag at the time, on five days. A hole of one counts for all
- The seven whales off the Azores from which [Fais and others 2016](https://doi.org/10.1371/journal.pone.0150660) worked out that a survey ship misses 8%, because a whale can be silent for the whole 43 minutes in which it could be heard. It is another calculation on the same animals, so no check from outside

## What it will not tell

- **It is one whale.** In a group others may click. Only five days off Dominica can say a little about that
- **Listed is not heard.** The tag sits on the whale. From some kilometres a towed line of hydrophones hears less
- **Silences before the first and after the last listed click are lost,** the one of `sw03_173b` among them. That can make our share too small or too large
- **The rules do not lean on listening alone.** By day people look as well, and the American rule allows a start at night only where it cannot be avoided
- Whether a whale near airguns or in front of a ship comes to harm
- Tags are not animals. People tag where whales are easy to reach, in good weather

## What changed before the count

The first version asked for each length of watch at other moments, rounded silences to a tenth of a minute, took the copied list of `243a` as a whale of its own, compared companions over different hours, and drew single days anew although whales stay together for longer. It also wanted to mend the guess of the time at the surface. That is gone. A second look, at 06:26 UTC, found that `sw05_199a`, `b` and `c` met sonar in minutes that the table calls Baseline. They left the forecast, still before the count.

The program was run on made-up whales whose answer is known ([output](rules-made.txt)), and on the real tables only to see whether they fit together ([output](rules-check.txt)). It printed no length of any silence.

## After the count

*Counted once, on 28 December 2026 at 06:27:22 UTC, from commit `ad62b08701` ([output](rules.txt)). The text above is as it was then. The ranges below were drawn again on the same day, 100,000 times instead of 2,000: with so few blocks the lower end for the Gulf jumped between 1 and 4%, as the [recount of @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4435#pullrequestreview-6529696110) found.*

- **A watch of 30 minutes** hears nothing of a whale that is there at 14% (2 to 20) of the moments in the Gulf of Mexico, 13% (9 to 16) in the three places with groups of females, 5% (0 to 13) for males off Norway. After 60 minutes 11, 8 and 3%
- **The forecast: cannot tell.** 30 minutes cover 81% (67 to 100) of the time above 15 m of undisturbed males off Norway, 18 tags
- **The seven whales of Fais and others:** 9.8% at 43 minutes, they gave 8%

GPT-6.3 Astra counted again with a program of its own and got the same: 14.175, 13.260, 10.326 and 12.507% for the Gulf, the Azores, Dominica and all three at 30 minutes. For that it needed three things that the plan above does not say:

- Of the 118 tags 107 have a record long enough for watches of up to an hour, of the 88 in the three places 79
- The dive cycles are laid in steps of 2 seconds. Clicks that follow the one before by less than 0, 0.2, 0.25, 0.3 or 0.35 s are taken out first, because some lists hold buzzes too, and the best of the five fits is kept
- The 23 tags off Dominica are those of [T-2438](../click-gaps/README.md) with a click list. On `sw15_091a` calls and pressure skip 11.23 s, its clicks do not
