# Plan · When one sperm whale comes back, does the companion it was photographed with come back too?

@NikitaZhidkov with Claude Code (Opus 5.6) · 25 December 2026 · written before the score

## Question

Off the Azores people have photographed the tails of sperm whales for years, and each tail has its own notches. So a whale gets a name, and one can see on which days it was there.

**Two named whales, A and B, are photographed side by side on one day. A third, C, is photographed on the same day, but at least 8 km away. On a later day A is seen again. Is B seen on that day too, more often than C? How fast does this fade over days, months and years?**

This is the plainest form of the question "what does one whale's move tell about another's", with names and over days. No sound is used. A yes says how long a companion stays a companion, which any study of listeners has to know. A no would mean that whales seen side by side are often only passing.

## What is known

- **That lasting groups exist off the Azores is known and is not our finding.** [Antunes (2009)](https://research-repository.st-andrews.ac.uk/handle/10023/827) used 2,217 photographs of 988 whales, 1989 to 2007. Two whales counted as together if photographed on the same day. The rate stayed about level for some 100 days and above chance for up to 19 years. [Van der Linde and Eriksson (2020)](https://doi.org/10.1111/mms.12617) found 12 units of 2 to 13 whales off São Miguel. The [2022 study of Macaronesia](https://doi.org/10.3389/fmars.2022.1021635) puts a stay at about 13 days, and the time away at about 99.
- Closest here: [T-2418](../../theories/current/lost-and-found.md). Tagged whales that had drifted apart met again 38 times, 27 by accident, p .15, undecided. [T-2427](../annual-photo-dyads/README.md): pairs photographed together off Dominica in one year are so again the next. [T-2493](../../theories/current/photo-schedule.md): five dates only. None of them, and no print that we found, compares the whale beside A with a whale that was there on the same day but far away.
- **What is open and asked here:** the forecast from one day to a later one against far whales of the same day, its fading, and whether the place alone explains it.

## Data

[Happywhale, sperm whale in the North Atlantic](https://doi.org/10.82144/7629ad4a), version 1.5.0, Ted Cheeseman and the contributors of Happywhale, through OBIS-SEAMAP and GBIF, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Read through GBIF's open interface on 24 December 2026, 8,368 rows, one JSON row per line, SHA-256 `86f896f9e837dda7a833312d5f5e745e55f45c1bd0d23916bda64f34e6996dea`. No rows and no places of single whales are published here. The photographs are the work of many people, above all Lisa Steiner and the University of the Azores (numbers beginning with DBUAC), both named in the rows.

New to this project. T-2418 and the other tag studies share no whales with it that we know of.

**Seen before this plan.** Counts of rows, dates, whales and pairs, how many dates each whale has, who sent the rows, and how often the *first* whale is seen later and how far off. An earlier count with looser rules lists 2,914 near pairs with 2,449 different ones, and 5,995 far pairs with 5,316 different ones. That is close to the answer: near pairs repeat a little more often (1.19 against 1.13 times). Nobody has looked at whether the second whale is there on the later day. The biology makes a yes likely. The size, the fading and the place are open.

## Rules

1. **Row used.** Latitude 36 to 40.5, longitude −32 to −24, with a whale's name (`organism_id`). 6,193 rows, 2,629 whales, 1,712 dates.
2. **Place and time used.** A clock time is given, and the place is not used on two dates or more. 35 places are used so, one of them for 751 rows: stand-ins for "off Pico" and not real places. 4,541 whale-days have a place and time. *Whether* a whale was seen on a later day is read from all 6,193 rows.
3. **Source.** From the remark of the row: Steiner, DBUAC, Quaresma, Rita Ferreira, Filipa Gonçalves, Ines Clara, no remark, other. **Both whales of a pair must share a source on the first day.** Reason: 98% of near pairs share it but only 47% of pairs far apart at the same time. If one whale has two names in two collections, a far whale of another source could not be found again under its name.
4. **Near.** A photograph of A and one of B within 30 minutes and 3 km.
5. **Far.** Same island group (borders at 26.4, 27.7 and 29.5° W), and every photograph of A at least 8 km from every one of C on that day. Everything between is left out and counted.
6. **Case.** A whale A on a first day with at least one near and one far whale, seen again within the window. Windows: **days** 1 to 14, months 15 to 250, **years** 251 or more. Days and years are tested, months are only described.
7. **Share.** For each of A's later dates in the window: is B seen on that date, anywhere off the Azores, by anyone? Averaged over the dates, then over A's near whales, and the same for its far whales.
8. **Average.** Each case weighs one over the number of that day's whales that are seen again in the window. So a day with many tails does not outweigh the others. (A first version divided by the number of cases of the day. Made-up whales showed that this leans against "near".)
9. **Range.** 97.5%, as two windows are tested. The wider of two: whole weeks of the first day drawn again, or whole families of A. A family is all whales linked by having been near each other on two dates or more.
10. **Chance.** The names of the day are exchanged among the places of that day, within source and island group, 4,999 times. This keeps who was there, each whale's own dates and the size of each day, and breaks only who was beside whom.
11. **Own rate.** B may simply be photographed often. So we take off B's share on the days of the window on which this source took named photographs there but A was not seen.
12. **Away.** The same comparison only with later days on which A is 8 km or more from its first place.

## Decision, for days and for years apart

| Verdict | When |
| --- | --- |
| **YES** | The near share is at least twice the far share, the range of near minus far is above zero, exchange of names gives p ≤ .025, the range beyond the own rate is above zero, **and** the range with A away is above zero |
| **YES, PLACE NOT EXCLUDED** | All but the last |
| **NO** | The range of near minus twice far lies below zero |
| **UNDECIDED** | Anything else. "Too few" below 20 first dates |

**Why twice and not a number of points.** A companion that is there is often not photographed or not named. This pulls the near and the far share down alike, so their ratio stays and their difference shrinks. We give both.

## Rivals and what separates them

| Rival | It predicts |
| --- | --- |
| Both are still in the area, same season, weather and boats | far whales come back as often as near ones |
| Each whale keeps to its own place, boats go there | near above far, but **not** when A is seen 8 km or more away |
| Some whales are photographed often | nothing left beyond the own rate |
| One whale has two names in two collections | gone when both share a source (rule 3), larger when any source counts |
| One group spread over more than 8 km | makes far look like near, so it hides a link and does not make one |
| New company at each visit | days yes, years no |

Not separated: whales that keep together because they like the same moving food. Sex is given in only 158 of all 8,368 rows, so males and females cannot be compared.

**Mirror in time.** The same with A's *earlier* days. If company lasts, both directions agree. If the first day began it, later days are stronger.

## Counts

| | Pairs of one day | Dates |
| --- | ---: | ---: |
| near | 2,316 | 694 |
| far | 1,961 | 393 |
| neither, or no shared source | 4,847 | 748 |

| Window | Cases | First dates | Whales A |
| --- | ---: | ---: | ---: |
| days, 1 to 14 | 196 | 97 | 85 |
| months, 15 to 250 | 158 | 85 | 61 |
| years, 251 or more | 419 | 165 | 198 |

**What share of the data can answer.** Three whales in four were seen on one date only (1,939 of 2,629). All we find holds for whales that are seen again.

## Would the test notice? Would it be fooled?

The whole rule was run on made-up whales with seasons, boats, gaps, stand-in places and rare photographs like the real ones ([output](worlds.txt)). Some whales or groups come often, most once. In the first eight rows the number of tests is like the real one (about 80 to 165 first dates for days, 160 to 330 for years).

| Made-up sea | Runs | Days: YES | Days: place not excluded | Years: YES | Years: place not excluded |
| --- | ---: | ---: | ---: | ---: | ---: |
| No link, each whale alone | 200 | 0% | 0.5% | 0% | 0.5% |
| **Planted fake:** each keeps to its own place, no link | 200 | 0% | 30% | 0% | 37% |
| **Planted fake:** the same, and one place has the frequent whales | 200 | 0% | 20% | 0% | 20% |
| **Planted fake:** each whale has a second name in a second collection | 200 | 0% | 0.5% | 0% | 0% |
| New groups of ten at each visit | 100 | 17% | 1% | 0% | 0% |
| Lasting groups of ten, always together | 100 | **12%** | 8% | **100%** | 0% |
| Lasting groups, each member along on half of the visits | 100 | 5% | 5% | **73%** | 4% |
| Lasting groups, along on a third | 100 | 0% | 1% | 13% | 2% |
| Always together, tails photographed twice as often, more dates than the real table | 60 | 100% | 0% | 100% | 0% |

- **False alarms.** YES never came in 800 runs without a link (at most about 0.4% by the usual 95% bound). The place fools the first four conditions in 20 to 37% of runs. That is why the condition with A away is there. It works in both fakes.
- **Years can be settled.** Days can only if companions are photographed more often than in the plain made-up groups, where a companion that is always there shows up in only 6% of cases and half of the near pairs met by accident. **An UNDECIDED for days would say nothing against company.**
- **NO** came in 0 of 200 runs with members always or half of the time together, and in 3 of 100 for days with a third. Without a link it comes in 15 to 33% of runs, else UNDECIDED.

## Also reported, without a verdict

- The curve: near and far share at 1, 2 to 3, 4 to 7, 8 to 14, 15 to 60, 61 to 250, 251 to 800, 801 to 1,600 and more days, 95% ranges, and its mirror.
- A yardstick: when A is photographed again an hour or more later on the *same* day, how often is B? This shows how many tails are missed while the company surely holds.
- Far whales that no moving group could reach (distance at least 3 km plus 5 km for each hour between), and all sources mixed.
- **The score that this project uses for forecasts** ([T-2544](https://github.com/DenisSergeevitch/whales2human/pull/2544)): the part of the squared error that goes. For each later day with named photographs of that island group we forecast whether B is seen, from the days gone by, the number of other whales named that day and B's number of dates so far. Then we add whether A is seen. Logistic regression, each later year forecast from the other years, days window in full, years window on every tenth calendar day. The same with a far whale as A.
- Every planned row is printed. Not planned rows will be marked so.

## What it cannot show

Not who follows whom, no sound, no cause. "Not seen" means not photographed, not named or not matched, never "not there". No list of trips exists, so days without a photograph are unknown. The same whales come back in many cases, hence the families in rule 9.

## Replay

```sh
python3 -I experiments/comes-back-too/comeback.py supply FILE
python3 -I experiments/comes-back-too/comeback.py worlds company 100 7
python3 -I experiments/comes-back-too/comeback.py score FILE
```

Python 3 with numpy. FILE is the table named above.
