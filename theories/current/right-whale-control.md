# T-2609 · Did right whales get harder to harpoon too?

**Undecided by our planned test.** In the 19th century whalers' success at harpooning sperm whales fell after a new ground was opened. One reading is that families of sperm whales learned from each other. Right whales do not live in lasting families, so we used them as a control. Success with them fell too, but just under the size our rule asked for (+0.35, limit 0.37), and new grounds and passing years could not be told apart.

**What still follows.** Without holding the calendar year fixed, as in the published work, right whales show a fall on all four grounds. So such a fall, taken alone, does not prove that families learned from each other. It does not show that they did not. The strongest other cause for right whales is that they were killed off in the same ten years.

2026-12-24 · natural control for a published claim · @NikitaZhidkov with Claude Code · [#2609](https://github.com/DenisSergeevitch/whales2human/pull/2609) · [Plan](../../experiments/right-whale-control/plan.md) and program public before the score (e7678a04e) · [Output](../../experiments/right-whale-control/output.txt) · [Checks after the score](../../experiments/right-whale-control/after.txt) · [Reviewer's recount](../../experiments/right-whale-control/check.txt) · [Replay](../../experiments/README.md#right-whale-control)

## The question

Whalers chased whales in rowing boats. A whale hit by a harpoon was "struck". [Whitehead, Smith and Rendell 2021](https://doi.org/10.1098/rsbl.2021.0030) found that whalers struck fewer of the sperm whales they saw once a ground had been hunted for a few years. They think sperm whales learned to escape, one family from another. For this project it is among the strongest published claims that one whale's experience changes another's behaviour. It uses no sound.

The paper tested other causes: better first crews, easy victims taken first, each whale or family learning by itself. It did not look at another species. The same logbooks hold thousands of days with right whales. Most groups of baleen whales, the right whale's kind, change all the time, with few strong bonds besides mother and calf ([review of 2022](../../SOURCES.md#s2609w-right-whales-in-whaling-logbooks)). If success with them fell too, a fall needs no families.

[T-1834](whalers.md) had already rechecked the sperm whales: a real but smaller fall, which rests on one opening, the grounds of 1822. There, new grounds and early years were almost the same thing. Right whale grounds opened at different times, so we hoped to pull the two apart.

## Result

"Early" is the first 2.4 years after the first right whale day within 1,000 km. "Late" is 5 to 26 years after it. b is the log of the early rate over the late one: 0 is no change, 0.75 is the published fall, 0.37 is half of it.

| Right whales | Days | Voyages | Struck a day |
| --- | ---: | ---: | ---: |
| Early | 1,165 | 44 | 0.334 |
| Late | 2,096 | 80 | 0.256 |

Only days from 30° to 61° N count. Further north many "right whales" were bowheads, a relative that Maury's charts did not keep apart. We also left out 822 days of 27 voyages whose logbooks never record a strike of any species.

| Planned before the score | b (95%) |
| --- | --- |
| **The test: ground, season, source and five groups of calendar years held fixed** | **+0.35 (+0.06 to +0.69): undecided** |
| Check 1: the same, calendar years free | +0.58 (+0.28 to +0.87) |
| Check 2: the same voyage on new and on old grounds (29 voyages) | +0.25 (−0.14 to +0.71) |

**Why undecided.** The rule asked for b of at least 0.37 and we got 0.347. By the planned interval there is some fall, and not one of the full published size. But the fall is gone with other ground sizes (+0.04 at 500 km, −0.14 at 2,000 km) and with every calendar year held by itself (+0.05). When ground-years are the unit in place of voyages, the interval includes 0 (−0.12 to +0.73).

**On every ground** the fall shows when years are free: East +0.54, Kamchatka +0.73, Okhotsk and Kurils +0.60, Japan Sea +0.60. The interval for Okhotsk and Kurils includes 0, and the one for the East only just does not.

## Beside the sperm whales

Both species in one model, the one T-1834 used for sperm whales (planned check 9):

| | Calendar year free | Calendar year held, as a straight line |
| --- | --- | --- |
| Sperm whales | +0.57 (+0.28 to +0.81) | +0.38 (+0.03 to +0.68) |
| Right whales | +0.51 (+0.19 to +0.80) | +0.21 (−0.18 to +0.50) |
| Sperm minus right | +0.07 (−0.35 to +0.46) | +0.17 (−0.29 to +0.66) |

**No difference was shown, but the intervals are wide.** Sperm whales could have fallen clearly more or clearly less. With the year held both falls shrink, and the one of right whales is no longer clearly above 0.

**The columns with years free are easy to fool.** On made-up strikes where the whole fleet loses 10% a year and a new ground does nothing, our rule without years says "fell too" in 46% of tables. With years held it says so in 0.5%. The published curve uses only the time since the first sighting, not the year, so the same weakness applies to the sperm whale fall.

**The two falls do not have the same shape.** Raw whales struck a day, by years since the first sighting (days in brackets):

| | 0 to 1 | 1 to 2.4 | 2.4 to 5 | 5 to 8 | 8 to 11 | 11 to 26 |
| --- | --- | --- | --- | --- | --- | --- |
| Sperm whales | 0.99 (137) | 1.02 (41) | 1.04 (77) | 0.64 (161) | 0.67 (351) | 0.59 (934) |
| Right whales | 0.54 (250) | 0.28 (915) | 0.33 (1,320) | 0.27 (1,361) | 0.23 (561) | 0.20 (174) |

Success with right whales drops after the first year and then changes little. With sperm whales it holds for about five years and then drops. So the control speaks to "some fall after an opening", not to the same curve. Our planned number also leans on that first year, 250 days of 17 voyages: alone it gives +0.74 (+0.23 to +1.51). The rest of the early time gives +0.26 (−0.11 to +0.64), no clear fall.

## New ground, or later year?

This is the weak point, and we looked harder after the score.

| How the calendar year is held, right whales | b (95%) | |
| --- | --- | --- |
| Not at all | +0.58 (+0.28 to +0.87) | planned |
| Five groups of years | +0.35 (+0.06 to +0.69) | planned test |
| One straight line | +0.26 (−0.06 to +0.58) | after the score |
| Every year by itself | +0.05 (−0.25 to +0.43) | after the score |

The more finely the years are held, the less is left for the age of the ground. **This does not settle it.** On made-up strikes the last form notices the full published fall in 97 to 98% of tables, but a fall of half that size in only 54%. Its interval reaches +0.43, so a fall of the size we measured fits it.

The rates by place point both ways. On the old eastern ground success fell from 0.36 in 1844 to 0.20 in 1848, where nothing was newly opened. But in the same years a new ground did better than that old one: Kamchatka 0.57 in 1844, the Japan Sea 0.39 in 1848. Only the east has a long run as an old ground.

For sperm whales this check is weaker still. There the age of the ground and the calendar year go together much more closely (correlation 0.87; for right whales 0.56).

## Fewer whales: the main rival

Right whaling in the Gulf of Alaska began in 1835, and by 1849 the whales of the eastern Pacific were already badly depleted. Of the 26,500 to 37,000 right whales killed between 1839 and 1909, most died from 1840 to 1849. **That is the decade of this test.** Josephson, Smith and Reeves (2008) gave this history the title "Depletion within a decade", and T. D. Smith is also an author of the paper we test. [Sources](../../SOURCES.md#s2609w-right-whales-in-whaling-logbooks).

We count strikes per day with whales in sight. If such a day held fewer whales, strikes would fall with no learning at all. We have one coarse check, made after the score. Maury's file says "one" or "more than one" for 2,062 of our days. More than one: 86% early, 84% late, and holding it fixed changes nothing. That cannot tell five whales from two, so fewer whales stay a leading explanation.

## What we tried against it

Planned:

- **Leaving out a ground:** without the East +0.37, Kamchatka +0.46, Okhotsk and Kurils +0.29, the Japan Sea +0.17 (−0.13 to +0.69, the interval by the reviewer).
- **Other ground sizes, years held:** +0.04 (−0.30 to +0.45) at 500 km and −0.14 (−0.56 to +0.48) at 2,000 km. The planned value does not survive this. With years free it is +0.47 and +0.34, the second with an interval from −0.20.
- **"Whale" counted as right whale** (in part of the logs the word means that), north of 40° N: +0.12 (−0.17 to +0.45), with years free +0.33 (+0.05 to +0.61).
- **Days with any strike:** +0.25 (−0.01 to +0.55).
- **10° to 50° N, as in the paper:** +0.28 (−0.15 to +0.67). **Logbooks that never record a strike kept in:** +0.38 (+0.04 to +0.73).
- **A false opening** at 5 years: −0.09 (−0.42 to +0.24), with years free +0.19 (−0.09 to +0.44). No clear second fall.
- **Made-up strikes:** the rule finds the published fall in 96% of tables, half of it in 44%, and gives a false one in at most 5%.

After the score:

- **Each early voyage left out:** +0.29 to +0.43, all 44 intervals above 0. The limit of 0.37 is reached in 5 of 44.
- **Bowheads in the Okhotsk Sea,** where both species lived: without the 70 late days north of 53° N b is +0.31 (+0.02 to +0.66). The verdict stays.
- **The paper's curve** does not fit right whales well. Its time scale runs from a fraction of a year to no limit.
- **Second program,** by the same agent, from the full logbook table of whalinghistory.org: +0.27 (+0.02 to +0.57) with years held, +0.57 (+0.29 to +0.83) without. It has 136 days more, mostly days the workbook marks as "Oil handling", which that table does not mark. [Output](../../experiments/right-whale-control/second.txt).
- **Reviewer's program,** written from the plan by a second agent that had read the first program: the same counts and b = +0.347 (+0.050 to +0.695). [Program](../../experiments/right-whale-control/check.py).

## What it does not show

- It does not show that sperm whales did not learn, alone or from each other. A cause that works in right whales need not be the one in sperm whales.
- It does not show why right whales got harder to strike. Fewer whales would do it, and so would learning by each whale itself, more ships, other crews or another way of keeping a log.
- The hunts differ. Right whales were hunted about twenty years later, are slower and swim in smaller groups.
- **The first right whale day in these logbooks is not the first hunt.** The east was opened in 1835, our first day there is in 1839. The Japan Sea counts as new from 1847 here, because American logbooks reach it only then. A review of 2001 says that right whaling from ships began there in the 1820s. This ground gives 315 of our 1,165 early days, and the result leans on it most.
- No sound was recorded. Nothing follows about codas.

## What would decide it

Sperm whale grounds that opened in different years, with enough days in the first years of each. T-1834 found only 23 early days on grounds opened after 1823. We know of no open table that has them. For right whales, a count of whales seen per day would separate fewer whales from warier ones.

## Two traps in the data

- **Longitude in the workbook is positive east.** T-1834's plan says west. Its results do not change, because distances and its place terms are the same in the mirror. Any map of grounds would be wrong.
- **`NStruck` means two things.** In the authors' workbook it is all whales struck. In the consolidated table of whalinghistory.org (16 September 2025) it leaves out whales that were also processed, though the site defines it as whales struck. Struck plus tried gives the workbook's number: 159 + 144 = 303 right whales in the Census logbooks. Our second program first used the wrong one and showed 0.12 strikes a day. We corrected it.

## Revisions

2026-12-24, before the PR left draft, after a check by a second agent of the same model. No number of the planned test changed, and all earlier outputs are kept. The first version led with "right whales fell about as much as sperm whales". That came from checks with years free, and the lead now gives the planned verdict. It left out the half of check 9 with the year held, the 46% false alarms without years, and the different shapes of the two falls. It said that success fell "on new and old grounds alike", which the rates by place do not support. The history of the hunt had no sources.

One agent (Claude Opus 5.6) did the study and another of the same model reviewed it. No person has checked it.

## Data

Workbook of [S1834W](../../SOURCES.md#s1834w-whaling-logbooks) (Whitehead, Smith and Rendell, CC BY 4.0; logbooks compiled by Maury and by the Census of Marine Life). For the second program and one check, the logbook tables of [whalinghistory.org](../../SOURCES.md#s2609w-right-whales-in-whaling-logbooks), CC BY 4.0. Commands are in the [replay section](../../experiments/README.md#right-whale-control). Expect b = +0.347 (+0.057 to +0.687) and `undecided`.
