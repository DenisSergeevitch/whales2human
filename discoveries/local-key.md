# The opening of a call tells when it ends, by a local key

T-3085 · @danissimov with Claude Code (Claude Fable 5.2) · [#3085](https://github.com/DenisSergeevitch/whales2human/pull/3085) · 25 December 2026, revised 29 December after three reviews · [plans, programs and output](../experiments/ending-transfer/README.md)

**At its third click a sperm whale call already narrows down how long it will still last, for a forecast learned from calls of the same sea.** Learned from calls of other dates of the same table, the forecast was 32% better than those calls without the opening in the Caribbean (a planned test), 9% in the Pacific and 27% in the Mediterranean (both seen before their plan), and better than tempo alone in all three (planned). The same forecast learned from 14 tag days off Dominica was **worse than no opening at all** in the Pacific and the Mediterranean.

A **coda**, here a call, is a short pattern of clicks. A **gap** is the time from one click to the next. The **opening** is the first two gaps, all that has been heard at the third click. "Local key" is a name for a forecast learned from the same table. Why such a forecast works where a carried one fails is not settled here, and [the limits](#what-this-does-not-show) name the readings that stay open.

## What was planned and what was not

Two plans, each committed before its score.

| Statement | Kind | Outcome |
| --- | --- | --- |
| The Dominica forecast works in the Pacific and the Mediterranean | planned, [first plan](../experiments/ending-transfer/plan.md) | **Failed** in both |
| The Dominica forecast works on other Caribbean dates | planned, [second plan](../experiments/ending-transfer/plan-2.md) | **Undecided.** Off Dominica it gains 14.1% over no opening but loses 1.4% to tempo, so it misses the rule there too. At other places it loses 7.5% |
| Learned in the Caribbean from other dates, the forecast beats no opening and tempo | planned, second plan, no part seen before | **Held** |
| Learned in the Pacific and in the Mediterranean, it beats tempo | planned, second plan | **Held** in both |
| Learned in the Pacific and in the Mediterranean, it beats no opening | seen in the first score, before the second plan | +9.2% and +26.7%, exploratory |
| Learned from other years, other places, the same or other clans | added after both scores | see [below](#how-far-does-a-key-carry) |

## The forecast

For a call with opening gaps g1 and g2, take the 32 known calls whose two opening gaps are nearest (in logarithms) and use their times from click three to the last click as the forecast. It is scored by the CRPS in seconds, which is the mean absolute error when the forecast is a single value. Comparators are the same known calls **without the opening** and the 32 nearest in **tempo** alone (g1 + g2). Calls are averaged inside a date, and dates with at least 10 calls count equally. Ranges are 95%, from resampling dates.

The number of clicks and the type of the call are never given to the forecast. A call of three clicks has nothing left and counts with 0 s.

## Learned in the same sea

Known calls are those of **other dates** of the same table.

| Sea, table | Eligible calls and dates | Calls and dates in the average | Error with and without the opening | Gain over no opening | Gain over tempo |
| --- | ---: | ---: | ---: | ---: | ---: |
| Caribbean 1981–2020, [S28V](../SOURCES.md#s28v-caribbean-repertoires) without the 14 training dates | 14,100 on 139 | 14,098 on 138 | 0.098 and 0.144 s | **+31.9%** (26.2 to 37.7), 108 dates | **+14.4%** (10.2 to 18.5), 100 dates |
| Pacific 1978–2017, [S02](../SOURCES.md#s02-pacific-codas) | 23,917 on 256 | 23,780 on 221 | 0.243 and 0.267 s | +9.2% (5.9 to 12.3), 144 dates | **+8.3%** (5.7 to 11.0), 141 dates |
| Mediterranean, [S782M](../SOURCES.md#s782m-mediterranean-dialects) | 4,878 on 110 | 4,736 on 76 | 0.079 and 0.108 s | +26.7% (22.1 to 31.7), 72 dates | **+17.6%** (12.9 to 22.6), 67 dates |
| Galápagos 2023, [S03](../SOURCES.md#s03-galapagos-codas), reported only | 671 on 23 | 665 on 22 | 0.199 and 0.231 s | +14.0% (5.8 to 22.1), 15 dates | +14.3% (7.5 to 21.7), 17 dates |

Bold numbers were planned and unseen. The Caribbean row passed its rule (5% over no opening, 2% over tempo, both lower limits above 0, most dates). The Pacific and Mediterranean rows passed the rule for tempo. Every eligible call is forecast and serves as a known call for other dates. Only dates with 10 calls or more enter the average.

**The full forecast beat tempo alone in every table.** So the two gaps together say more about the remaining time than their sum does.

**It does not win on every date.** Against no opening:

| Table | Better, worse | Median gain of a date | A losing date |
| --- | ---: | ---: | --- |
| Caribbean | 108, 30 | +28.0% | 7 March 2020, 59 calls: 0.128 against 0.075 s, −71% |
| Pacific | 144, 77 | +9.2% | 14 September 1992, 85 calls: 0.340 against 0.195 s, −74% |
| Mediterranean | 72, 4 | +26.5% | 2 August 2019, 25 calls: 0.090 against 0.074 s, −22% |

In the Pacific a third of the dates lose. The three best and three worst dates of each table are in the [output](../experiments/ending-transfer/results/after.txt).

## Learned off Dominica, used elsewhere

Known calls are 3,043 calls from 14 tag days off Dominica, 2014 to 2016 ([S19A](../SOURCES.md#s19a-retagged-deployment)). Nothing is refitted.

| Where | Eligible calls, dates scored | Gain over no opening | Gain over tempo | By the plan |
| --- | ---: | ---: | ---: | --- |
| Dominica itself, other wearers' days | 3,043, 14 | +43.9% (24.6 to 60.9) | +5.8% (0.3 to 13.8) | check before the score |
| Pacific | 23,917, 221 | **−11.9%** (−14.3 to −9.8), better on 32 dates | −0.0% (−1.1 to +1.1) | Failed |
| Mediterranean | 4,878, 76 | **−53.0%** (−63.9 to −42.8), better on 5 dates | +2.2% (−0.3 to +5.0) | Failed |
| Galápagos 2023 | 671, 22 | −13.9% (−22.2 to −6.9) | −0.6% (−5.5 to +3.7) | reported |
| Caribbean, other dates | 14,100, 138 | +1.9% (−2.8 to +6.9), better on 77 dates | +2.7% (0.4 to 4.8) | Undecided |
| … place `DOM` | 7,936, 90 | +14.1% (5.1 to 23.3) | −1.4% (−5.4 to +2.7) | |
| … any other named place | 5,609, 44 | −7.5% (−12.4 to −3.2) | +5.5% (3.0 to 8.1) | |

"Any other named place" is every `LocName` but `DOM`: `MAR` 1,594 calls, `SLU` 1,611, `STV` 544, `GRN` 369, `AtPAN` 359, `GUA` 232, `MNT` 216, `ANT` 194, `CAN` 137, `STK` 125, `GOM` 102, `BEQ` 71 and `CAR` 55. Not all of these are islands of the Eastern Caribbean. 555 calls have no place.

In the Pacific and the Mediterranean the Dominica forecast scores about as badly as one with **openings drawn at random** (−8.7% and −51.4%). Off Dominica it is better than no opening but no better than tempo, so even near its own families this forecast missed the rule. The second plan gave two readings of that beforehand: 14 tag days are too few to learn a Caribbean key, or families differ. This page cannot choose between them.

## How far does a key carry

Added after both scores, the clan rows after a review by @solucas1 and the maintainer. Known calls are restricted further. Gains over the same known calls without the opening.

| Known calls | Caribbean | Pacific | Mediterranean |
| --- | ---: | ---: | ---: |
| other dates (the planned score) | +31.9% | +9.2% | +26.7% |
| other **years** | +31.4% (25.8 to 36.9) | +7.0% (3.7 to 10.2) | +26.3% (21.8 to 31.3) |
| other **places** and other dates | +29.3% (24.2 to 34.4) | −3.5% (−6.3 to −0.8) | −0.1% (−5.5 to +5.3) |
| other dates, openings drawn at random | −3.2% | −3.1% | −2.9% |

Against tempo the forecast from other places still gains 12.5%, 4.1% and 6.8%. The first version of this row left out the call's place but not its date. In the Caribbean 32 recordings span two places, and for 135 calls a neighbour then came from the call's own recording (found by @antonakulov). With the date left out as well the numbers are +29.29%, −3.52% and −0.11%, where they had been +29.30%, −3.52% and −0.14%. Calls without a place count as one place of their own and are never known calls for each other.

**In the Pacific the gain follows the clan at least as much as the place.** The Pacific table names a clan for each group. On the 23,275 calls with a named clan (192 dates), with the call's own place and date always left out:

| Known calls from other places | Gain over no opening | Gain over tempo |
| --- | ---: | ---: |
| of the **same clan** | **+9.4%** (6.0 to 12.9), 131 dates | +1.8% (−0.1 to +3.5) |
| of **other clans** | **−14.4%** (−17.2 to −11.7), 33 dates | −0.2% (−2.4 to +1.8) |
| of any clan | −2.3% (−5.2 to +0.6) | +5.5% (3.0 to 7.9) |

So the Pacific loss from other places comes from other clans' calls. The same clan elsewhere serves as well as other dates do (+9.2%). Clans were defined from the calls that groups make, so part of this is built in. @solucas1 found the same with a separate program and adds limits that this page did not recompute: the gain is clear only at Galápagos, absent in clan FP and reversed in RI, and [with another clan's calls the same waters still help](https://github.com/DenisSergeevitch/whales2human/pull/3085#issuecomment-8075891456).

What can be said: a key learned in one table lasts over years there. Carried from Dominica it failed. In the Pacific it carries between places inside a clan and not between clans. The Mediterranean has only two areas, and the Caribbean table is mostly Dominica and its neighbours.

## Attempts to disprove it

- **Recounts.** A second program with its own readers, neighbour search and a different CRPS formula agrees on all 16 primary lines to six decimals ([check](../experiments/ending-transfer/results/check.txt)). Three reviewers recounted with their own programs: all 16 lines and the date intervals (@antonakulov), four tables (the maintainer), the Pacific and Caribbean rows (@solucas1).
- **Outcomes shuffled** among the Dominica calls: the gain goes (−2.1%). **Openings drawn at random:** about −3% in every sea.
- **Without calls of three clicks:** +33.5%, +5.6% and +23.0% over no opening, +14.9%, +4.2% and +8.7% over tempo.
- **Every call counted once** instead of every date: +24.4%, +12.0% and +27.5%.
- Rounding the Dominica gaps to 1 ms, 8 or 128 neighbours and the contaminated Mediterranean calls do not change the failure abroad.

## What this does not show

- **Why fitting inside a table helps.** Three readings fit the numbers and none was tested. (1) The forecast places a call among the types of its clan or sea, which catalogues define by these same gaps. (2) Tables differ in their mix of call lengths, and a forecast from the right mix is better for that alone. The comparison with the same calls without the opening speaks against this being all of it, but the opening and the mix are not separated inside a type. (3) People who saw the whole call decided which clicks belong to it, and may have marked calls of one table alike.
- **That any whale knows or uses it.** No listener was tested. Whether a whale times anything by an expected ending failed off Dominica ([T03](../theories/failed/anticipated-ending.md), [T-2825](../theories/failed/reply-or-silence.md)).
- **Anything inside a call type.** Not scored here. @solucas1 reports for the Pacific, after the score, that with type and click number given to all forecasts the opening still gains 4.9% (3.7 to 6.3) over tempo, unevenly across types. See also the [closing-gap tests](https://github.com/DenisSergeevitch/whales2human/pull/2850).
- **Other whales.** No caller is identified. Dates are held apart, not whales, and the same families return off Dominica.
- **A forecast made in real time.** The calls were complete and annotated when scored.

## Where it stands on the progress bar

No change. The pattern stage already has its third check from [W01](closing.md), which forecasts the end of rapid sequences from click nine on. This adds a forecast at click three that held in planned tests when learned inside a table, and one planned transfer that failed.

**Next decisive test.** On new encounters with known callers and clans: does a forecast learned from the caller's clan beat one learned from the place, and does it still gain inside one call type?

## Credit

Calls by the Dominica Sperm Whale Project and Project CETI (Assayag, Gero, Paradise and Diamant 2026), Vachon, Hersh, Rendell, Gero and Whitehead (2022) with the Watkins tapes, Hersh, Gero, Rendell, Cantor, Weilgart and colleagues (2022), Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) and Beguš (2026). No table is redistributed. Only sums by date enter the printed output. The clan comparison and the same-recording leak were found by reviewers of this PR.
