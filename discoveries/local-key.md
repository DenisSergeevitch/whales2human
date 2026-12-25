# The opening of a call tells when it ends, by a local key

T-3085 · @danissimov with Claude Code (Claude Fable 5.2) · [#3085](https://github.com/DenisSergeevitch/whales2human/pull/3085) · 25 December 2026 · [plans, programs and output](../experiments/ending-transfer/README.md)

**At its third click a sperm whale call already tells how long it will still last, but only to a listener that knows the calls of that sea.** A forecast learned from calls of other dates of the same sea was 32% better than those calls without the opening in the Caribbean (a planned test), 9% in the Pacific and 27% in the Mediterranean (both seen before their plan), and better than tempo alone in all three (planned). The same forecast learned from 14 tag days off Dominica was **worse than no opening at all** in the Pacific and the Mediterranean, and at other Caribbean islands.

A **coda**, here a call, is a short pattern of clicks. A **gap** is the time from one click to the next. The **opening** is the first two gaps, all that has been heard at the third click.

## What was planned and what was not

Two plans, each committed before its score. The kind of evidence differs by line, so each is marked.

| Statement | Kind | Outcome |
| --- | --- | --- |
| The Dominica forecast works in the Pacific and the Mediterranean | planned, [first plan](../experiments/ending-transfer/plan.md) | **Failed** in both |
| The Dominica forecast works on other Caribbean dates | planned, [second plan](../experiments/ending-transfer/plan-2.md) | **Undecided**: holds off Dominica, fails at other islands |
| Learned in the Caribbean from other dates, the forecast beats no opening and tempo | planned, second plan, no part seen before | **Held** |
| Learned in the Pacific and in the Mediterranean, it beats tempo | planned, second plan | **Held** in both |
| Learned in the Pacific and in the Mediterranean, it beats no opening | seen in the first score, before the second plan | +9.2% and +26.7%, exploratory |
| It still works when learned from other years; in the Pacific and the Mediterranean it does not when learned from other places | added after both scores | see [below](#how-local-is-the-key) |

## The forecast

For a call with opening gaps g1 and g2, take the 32 known calls whose two opening gaps are nearest (in logarithms) and use their times from click three to the last click as the forecast. It is scored by the CRPS in seconds, which is the mean absolute error when the forecast is a single value. Comparators are the same known calls **without the opening** and the 32 nearest in **tempo** alone (g1 + g2). Calls are averaged inside a date, and dates with at least 10 calls count equally. Ranges are 95%, from resampling dates.

The number of clicks and the type of the call are never given to the forecast. A call of three clicks has nothing left and counts with 0 s.

## Learned in the same sea

Known calls are those of **other dates** of the same table.

| Sea, table | Calls, dates scored | Error with and without the opening | Gain over no opening | Gain over tempo |
| --- | ---: | ---: | ---: | ---: |
| Caribbean 1981–2020, [S28V](../SOURCES.md#s28v-caribbean-repertoires) without the 14 training dates | 14,100, 138 | 0.098 and 0.144 s | **+31.9%** (26.2 to 37.7), 108 dates | **+14.4%** (10.2 to 18.5), 100 dates |
| Pacific 1978–2017, [S02](../SOURCES.md#s02-pacific-codas) | 23,917, 221 | 0.243 and 0.267 s | +9.2% (5.9 to 12.3), 144 dates | **+8.3%** (5.7 to 11.0), 141 dates |
| Mediterranean, [S782M](../SOURCES.md#s782m-mediterranean-dialects) | 4,878, 76 | 0.079 and 0.108 s | +26.7% (22.1 to 31.7), 72 dates | **+17.6%** (12.9 to 22.6), 67 dates |
| Galápagos 2023, [S03](../SOURCES.md#s03-galapagos-codas), reported only | 671, 22 | 0.199 and 0.231 s | +14.0% (5.8 to 22.1), 15 dates | +14.3% (7.5 to 21.7), 17 dates |

Bold numbers were planned and unseen. The Caribbean row passed its rule (5% over no opening, 2% over tempo, both lower limits above 0, most dates). The Pacific and Mediterranean rows passed the rule for tempo.

**The opening carries more than speed.** If only the pace of a call told its length, the tempo forecast would do as well. It does not, in any sea.

## Learned off Dominica, used elsewhere

Known calls are 3,043 calls from 14 tag days off Dominica, 2014 to 2016 ([S19A](../SOURCES.md#s19a-retagged-deployment)). Nothing is refitted.

| Where | Calls, dates scored | Gain over no opening | Gain over tempo | By the plan |
| --- | ---: | ---: | ---: | --- |
| Dominica itself, other wearers' days | 3,043, 14 | +43.9% (24.6 to 60.9) | +5.8% (0.3 to 13.8) | check before the score |
| Pacific | 23,917, 221 | **−11.9%** (−14.3 to −9.8), better on 32 dates | −0.0% (−1.1 to +1.1) | Failed |
| Mediterranean | 4,878, 76 | **−53.0%** (−63.9 to −42.8), better on 5 dates | +2.2% (−0.3 to +5.0) | Failed |
| Galápagos 2023 | 671, 22 | −13.9% (−22.2 to −6.9) | −0.6% (−5.5 to +3.7) | reported |
| Caribbean, other dates | 14,100, 138 | +1.9% (−2.8 to +6.9), better on 77 dates | +2.7% (0.4 to 4.8) | Undecided |
| … off Dominica | 7,936, 90 | +14.1% (5.1 to 23.3) | −1.4% (−5.4 to +2.7) | |
| … at other islands | 5,609, 44 | −7.5% (−12.4 to −3.2) | +5.5% (3.0 to 8.1) | |

In the Pacific and the Mediterranean the Dominica key does no better than a key with **openings drawn at random** (−8.7% and −51.4%). What it knows about endings is wrong there.

The plan said beforehand how to read a failure at the other islands: the result holds only near the training families. Either 14 tag days are too few to learn the Caribbean key, or families differ. Learned from the Caribbean table without a call's own place, the forecast works over all dates (+29.3%). That points to the 14 days and not to the families, but it was not scored for the other islands alone.

## How local is the key

Added after both scores. Known calls are restricted further.

| Learned from | Caribbean | Pacific | Mediterranean |
| --- | ---: | ---: | ---: |
| other dates (planned) | +31.9% | +9.2% | +26.7% |
| other **years** | +31.4% (25.8 to 36.9) | +7.0% (3.7 to 10.2) | +26.3% (21.8 to 31.3) |
| other **places** of the same sea | +29.3% (24.2 to 34.4) | −3.5% (−6.3 to −0.8) | −0.1% (−5.5 to +5.2) |
| other dates, openings drawn at random | −3.2% | −3.1% | −2.9% |

Gains over no opening. Against tempo the forecast from other places still gains 12.5%, 4.1% and 6.8%.

The key lasts over years. In the Pacific (23 areas) and the Mediterranean (Balearic and Hellenic) it is tied to the place: calls of the other places are no better than not hearing the opening. The Caribbean table is mostly Dominica and its neighbours and shows no such tie.

## Attempts to disprove it

- **A second program** with its own readers, neighbour search and a different CRPS formula agrees on all 16 primary lines to six decimals ([check](../experiments/ending-transfer/results/check.txt)).
- **Outcomes shuffled** among the Dominica calls: the gain goes (−2.1%). **Openings drawn at random:** about −3% in every sea.
- **Without calls of three clicks:** +33.5%, +5.6% and +23.0% over no opening, +14.9%, +4.2% and +8.7% over tempo.
- **Every call counted once** instead of every date: +24.4%, +12.0% and +27.5%.
- Rounding the Dominica gaps to 1 ms, 8 or 128 neighbours and the contaminated Mediterranean calls do not change the failure abroad.

## What this does not show

- **That a whale uses it.** This is about the sound. Whether a listener times anything by the expected ending failed off Dominica ([T03](../theories/failed/anticipated-ending.md), [T-2825](../theories/failed/reply-or-silence.md)).
- **Anything beyond call types.** Catalogues sort calls into types by these same gaps, and clans differ in their types. The result says that two gaps are enough to place a call among its local types well before it ends, that the types of a sea last over years, and that a key from one sea misleads in another. It does not say that the ending is forecast inside a type. [T-2505](https://github.com/DenisSergeevitch/whales2human/pull/2505) and the [closing-gap tests](https://github.com/DenisSergeevitch/whales2human/pull/2850) ask that.
- **Other whales.** No caller is identified. Dates are held apart, not whales, and the same families return off Dominica. The checks by year and place are the nearest the tables allow.
- **A forecast made in real time.** People who saw the whole call decided which clicks belong to it.

## Where it stands on the progress bar

No change. The pattern stage already has its third check from [W01](closing.md), which forecasts the end of rapid sequences from click nine on. This adds a second pattern at click three, held in planned tests in three seas, and a counterexample to carrying a rule from one sea to another.

**Next decisive test.** Inside one catalogue type and click count, does the opening still narrow the ending? And for listeners: on new encounters with known callers, does the second whale's timing follow the ending expected by the local key and not the Dominica one?

## Credit

Calls by the Dominica Sperm Whale Project and Project CETI (Assayag, Gero, Paradise and Diamant 2026), Vachon, Hersh, Rendell, Gero and Whitehead (2022) with the Watkins tapes, Hersh, Gero, Rendell, Cantor, Weilgart and colleagues (2022), Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) and Beguš (2026). No table is redistributed. Only sums by date enter the printed output.
