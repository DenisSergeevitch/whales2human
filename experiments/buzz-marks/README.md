# T-2964 · Are the marks of feeding complete?

@sergey-nechaev with Claude Code (Opus 5.6) · 25 December 2026 · [Plan](plan.md), pushed in [`a5c82ccc4`](https://github.com/sergey-nechaev/whales2human/commit/a5c82ccc4) before any new output was opened · Corrected the same day after reviews and recounts, see [what they changed](#what-the-reviews-changed)

**No. Two of the whales tagged off Norway in 2019 chased prey through ten whole dives that our main table calls empty.** [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) says "no buzz" for 257 minutes of sw19_244a and sw19_255b in which the field team's own plots show one. We put these marks back and ran the published programs again. **Seven of 115 studies change their verdict by their own rule, nineteen more lose a sentence, and no discovery changes.** Four of the seven move from "no" to "maybe", three the other way. Only three change in every repair that was tried: T-368, T-1286 and #1295. None of the four is a sign of listening yet: three need a pair of whales whose distance in the scored minutes nobody knows, and the fourth still loses to a simpler rule.

The click lists of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) have gaps too. The list named sw19_243a holds the clicks of another whale, and 13 of the 40 lists that we could compare miss more than a fifth of the buzzes that a person marked. Without the foreign list no verdict changes and one sentence falls.

This checks our records. It says nothing new about whales.

**26 December follow-up.** [T-3375](../../theories/current/buzz-key.md)
found archived start times matching all 257 repaired minutes, including
all 140 on sw19_244a. Of the 1,371 minutes without a plot or checked
click list, two additional zeros have a start on sw19_243a. The
archive uses two different counts there. [Find each source row](../buzz-key/README.md).

## How we know

A whale closing in on prey clicks faster and faster, a *buzz*. `BUZZ_pres` in S160W says for every minute whether one starts. The [cruise report](../../SOURCES.md#s300f-norwegian-depth-plots) draws the same audit over each dive, with a circle at every buzz start. We read the circles, the clock and the depth line from the vector drawings and compared them with the table minute by minute.

| Recordings | Minutes with a value | On a page | A mark and a circle | A mark alone | A circle alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2016, 7 recordings | 5,576 | 4,690 | 427 | 1 | **0** |
| 2017, 9 recordings | 8,713 | 7,835 | 1,195 | 0 | **0** |
| 2019, 14 others | 14,116 | 10,041 | 3,160 | 0 | **0** |
| 2019, sw19_244a | 1,907 | 1,876 | 397 | 0 | **140** |
| 2019, sw19_255b | 1,057 | 843 | 136 | 0 | **117** |

So everywhere else the two agree to the minute. The one mark without a circle, on sw16_130a, has its circle on the very border of the minute. sw19_259a, 346 minutes, is on no page.

- **Whole dives are missing.** On sw19_244a five dives in a row have no mark at all, from 15:51 to 20:14 on 2 September (UTC). Its lost minutes hold 168 circles, at depths of 323 to 1,578 m. On sw19_255b five dives between 11:04 and 18:41 on 12 September have none. Its lost minutes hold 149 circles, at 461 to 1,906 m. [output.txt](output.txt) lists every dive.
- **A third source agrees.** S429C has a click list for sw19_255b, made from the sound. It holds a buzz in 116 of the 117 lost minutes, in all 136 minutes with a mark and a circle, and in 24 of 590 minutes that are empty in both. sw19_244a has no such list. There the pitch, drawn on the same pages, swings at the lost circles as at the kept ones, 7.3° and 5.6° more than at quiet times of the same dives ([@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8068245886)).
- **This is not the gap already known.** [T-401](../../theories/failed/norway-pair-separation.md), @antonakulov, noted 165 minutes without a value at the end of sw19_244a. There the table itself says that it does not know, and we leave them alone. The minutes here say 0. We found no earlier note of them.
- **Others find the same.** [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8067362535), [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8068245886) and [the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2964#pullrequestreview-6508396521) read the drawings with programs of their own and get these 257 minutes. [@solucas1](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8066769278) found the gap from the clicks alone: 118 minutes of sw19_255b with a listed buzz and no mark, against 50 to 57 on eight other recordings together.

### The minutes that no page draws

4,666 of the 17,426 minutes of 2019 that have a value are on no page. @solucas1 pointed them out, so we checked them too ([rest.py](rest.py), written after the score).

- **No other whole dive is lost.** 304 dives of 2019 last ten minutes or more and reach 200 m. In 15 of them the table has a value for every minute and no mark. Ten are the lost ones. One more is drawn in full, without a circle (sw19_244a, 2 September, 14:57). For three a click list that is not short has no buzz either. The last is sw19_259b on 16 September from 11:02: a third of it is drawn, without a circle, and its list is short.
- **3,295 of these minutes have a click list that is not short,** for sw19_248a and sw19_250b that of the second tag on the same whale. The list of sw19_259a we know only by the table's own marks (145 of 145). A buzz starts there in 24 of 2,279 minutes without a mark, 1.1%. On drawn minutes, where the pages show no lost mark, it is 40 of 4,914, 0.8%. 14 of the 24 are on sw19_248b. Nothing looks like a lost block.
- **1,371 minutes have neither.** 671 are on sw19_243a, 271 on sw19_245a, 200 on sw19_259b, 173 on sw19_241b, 31 on sw19_244a and 25 on sw19_255d. Single marks can be missing there.
- **The recordings of 2005 to 2010 are on no page.** Their marks stand in [S148M](../../SOURCES.md#s148m-norwegian-minute-records). S101B gives the buzzes of 28 recordings of 2005 to 2017 once more, one by one. It has none that S148M lacks, over 24,265 minutes, but both tables come from the same group.

## The verdicts that change

*Put back* is the main run: `BUZZ_pres` becomes 1 in the 257 minutes. *Left out* is a check that adds nothing: the dives that lost five marks or more leave the baseline, 487 minutes. *From clicks* was proposed by @solucas1. No mark in it comes from a plot: sw19_255b gets 118 marks from its click list, and the six dives of sw19_244a are left out. The plots still choose these six dives.

| Study | What its rule asks | As published | Put back | Left out | From clicks | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [A buzz after a gap](../../theories/failed/buzz-direction.md) T-368, @9yocat-rgb | a gain on three of four pairs, and one that survives without any pair | 1 pair, −.0015 | 3, +.0030 | 3, +.0025 | 3, +.0025 | retired → **candidate** |
| [Which tag starts](../../theories/failed/buzz-side.md) T-1286, @storozhukkk | .002 less error than with its own history and than with both (the smaller saving is shown), and a gain on three pairs | −.0086, 2 pairs | +.0095, 3 | +.0104, 3 | +.0109, 3 | retired → **candidate** |
| [Clock agreement](../../theories/failed/buzz-agreement.md) T01, [#1295](https://github.com/DenisSergeevitch/whales2human/pull/1295), @maximlafe | a saving of .001 | .0008 | .0017 | .0013 | .0010 | retired → **inconclusive** |
| [Depth on the next descent](../../theories/failed/dive-layer.md) T-331, @9yocat-rgb | a gain on three of four pairs | 2 | 3 | 2 | 2 | retired → **candidate**, only if put back |
| [Stroke highs](../../theories/current/stroke-high.md) T-495, @zelibobi4, the 2019 part | a gain on three of four pairs | 3 | 2 | 2 | 3 | inconclusive → **retired** |
| [Breaks in feeding](../../theories/current/paired-lull.md) T-175, @TeaOwl | a gain above zero | +.0013 | −.0005 | +.0013 | +.0015 | inconclusive → **retired**, only if put back |
| [One adjacent exchange](../../theories/failed/restart-exchange.md) T-1962, @zelibobi4 | whether moving one mark can clear two limits | 28 of 1,447 moves do | 0 of 1,591 | 47 of 1,441 | 25 of 1,495 | "can" → **cannot**, only if put back |

- **Three changes hold in all three repairs:** T-368, T-1286 and #1295, the last one by .00003. T-331, T-175 and T-1962 change only when the marks of sw19_244a are put back, and the plots are the only source for those. T-495 is on the edge: *from clicks* its third pair gains again, by .00002.
- **The four "maybe" are not yet a reason to look for listening.** T-368, T-1286 and T-331 reach their third pair only with sw19_244a and sw19_245a. T-401 shows these two more than 20 km apart at times, but only during the sonar exposures, and none of those minutes is scored here. How far apart they were in the scored minutes, and whether one could hear the other's buzzes, nobody knows. In T-331 a later control still speaks against the idea: its corrections, dealt out at random among the dives of the same whale, do as well in 51% of all ways (50% before). In #1295 the plain rule without the check of clocks still does better, .4818 against .4831. All four use the pairs on which the ideas were formed.
- **T-1286 hangs on two dives.** Its owner [replayed it](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8067362535) and took the repair apart, and we get the same. It needs both dives of sw19_244a that start at 19:40 and 20:41 on 2 September: with either one left as published it is retired. The marks of sw19_244a alone are enough, those of sw19_255b alone are not. By the replay, seven of 46 single minutes could each cost the third pair. And its score cannot tell an answer to the partner's buzz from a whale that discounts its own.
- **T-495** stays retired as a whole. It had lost on the whales of 2005 and 2017.
- **T-1962** asked how fragile the forecast of [T-810](../../theories/failed/restart-repeat.md) is. With the marks back that forecast loses on average, so no single move saves it.
- When the dives are left out, two more words move. [Feeding clicks and extra strokes](../../theories/failed/buzz-stroke-coincidence.md) T-1263, @levdikpavel, goes from retired to inconclusive, with a gain of −.0001 before, −.0004 with the marks put back and +.0001 without the dives. [Mid-dive strokes](../../theories/failed/concurrent-stroke-change.md), @SeiOkami, [#2364](https://github.com/DenisSergeevitch/whales2human/pull/2364), reads no marks, but keeps 29 of its 34 pairs of dives where it asks for 30, so "unsupported" becomes "inconclusive coverage".

With so many limits, a small push will send some numbers across. A number that crossed says that the result was weak, not that the new side is the right one.

## Same verdict, but a sentence no longer holds

| Study | On the page | Put back | Left out |
| --- | --- | --- | --- |
| [Feeding buzz starts and zeros](../../theories/current/buzz-start-credit.md) T-2566, @karasunokami | "earned 70% of a small improvement. That majority depended on two encounters" | 78%, and it holds without any one pair. It leads and beats its controls in 40 of 81 clock settings, 72 before | 94%, the same; 37 of 81 |
| [Buzz recency](../../theories/failed/buzz-recency.md) T-95, [#374](https://github.com/DenisSergeevitch/whales2human/pull/374), @GusevV1987 | "Even choosing the timing weights after seeing the answers cannot improve our fixed paired forecast on all four experiments" | Some weights can, for recent buzzes and for old ones alike. The pair helped least gains .00002 nats a minute at most, as [its owner found](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8068245886) | They can |
| [Where feeding clicks occurred](../../theories/failed/buzz-locality.md) T-273, @Waland2 | "Its own history gave a better forecast on average. On all four pairs, hiding the order of the first whale's marks [...] improved the two-whale forecast" | The two-whale forecast is 0.3% better than own history, 1% asked. Hiding the order helps on three | Own history wins again; on three |
| [Two matching minutes](../../theories/failed/buzz-clustering.md) T-581, @apodgaiko | "The adjustment raised error on all four deployments" | On three | On two |
| [Which minute has a start](../../theories/failed/buzz-timing.md) T-1006, @artkruglov | "The forecast worsened on all four test pairs" | On three | On four |
| [Movement toward a buzz](../../theories/failed/buzz-depth-target.md) T-163, @Waland2 | "The forecast got worse on three of four whale pairs" | On two | On three |
| [Levelling off](../../theories/failed/buzz-level.md) T-300, @lazarevtill | "worse on three of four tag pairs" | On two, and +.0006 on average instead of −.0002 | On three |
| [Passing an earlier depth](../../theories/failed/layer-pass.md) T-629, @weals-theater | "adding the buzz flag made it worse on three of four later pairs" | On two | On three |
| [Two feeding depths](../../theories/failed/coda-1110.md) T-1110, @weals-theater | "slightly worse on three of four evaluation experiments" | On one. It saves .0015, .002 asked | On one, .0002 |
| [Repeat after a restart](../../theories/failed/restart-repeat.md) T-810, @zelibobi4 | "helped predict a repeat on two of four pairs" | On one, and +.0062 becomes −.0027 | On two, +.0077 |
| [Delayed buzz](../../theories/failed/delayed-buzz.md) T-95, [#160](https://github.com/DenisSergeevitch/whales2human/pull/160), @vezmenov | "helped two pairs and hurt two" | Helps one, hurts three | The same |
| [Buzzes at similar depths](../../theories/failed/buzz-layer.md) T-442, @gulldan | "gave no reliable gain over the second whale's own history" | Error .1227 against .1236; it was .1391 against .1330. It saves .00099 over both histories, .001 asked | .1271 against .1270, .0008 |
| [Buzz recency](../../theories/failed/buzz-recency-746.md) T-746, @TeaOwl | "Even choosing pairs with knowledge of the answers reached at most 43.01%" | 51.7%. The score itself goes from 42.5% to 47.9%, 60% asked | 51.9%; 50.6% |
| [Matching vertical speed](../../theories/failed/buzz-velocity.md) T-518, @SergeyRolich | "Even a smaller positive weight on this same adjustment would have lost on every pair" | Not on 244a and 245a. At full weight it still loses on all four | The same |
| [Hunting depths](../../theories/current/prey-profiles.md) T-1787, @ERuban | "retained 80%", and without pair 241 "just +0.14 points" | 75% and +1.85 points | The program stops |
| [Azores controls](../../theories/current/azores-decoys.md) T-340, @TeaOwl | "slightly lower forecast error than matched Azores tags in all four experiments" | In three | In three |
| [Stroke restart](../../theories/current/stroke-restart.md) T-170, @TeaOwl | "The average error fell slightly when using the buzz indicator" | It rises, .2553 to .2605. Before, .2537 to .2517 | Too few cases for an average |
| [Feeding-start spacing](../../theories/failed/feeding-start-spacing.md) T01, [#1495](https://github.com/DenisSergeevitch/whales2human/pull/1495), @SeiOkami | "saved only 0.000126 Brier loss" | It costs .00028 | It costs .00003 |
| [Peak placement](../../theories/failed/peak-placement.md) T01, [#1269](https://github.com/DenisSergeevitch/whales2human/pull/1269), @axlsane | "a small improvement [...] on each of four deployments", and .000050 over own history | On three, and a loss of .000013 | On three, and a loss |

## The click lists of S429C

**The list sw19_243a belongs to another whale.** 91% of its 135,228 clicks stand on the list of sw19_241a, two days older, at the same time since the start of the recording, to 2 ms. By chance 7% would. Of the buzzes plotted for sw19_243a it holds 8%. We compared each list with every other, 22,350 times in all. Besides these two, both ways, five more share over 3%, sw03_249b with four others and pm10_227b with one, at most 4.5%. Chance alone gives them 2.3 to 4.0%. No other list shares more than one click in a hundred beyond chance.

**Where a person marked the buzzes, many lists are short.** The lists hold 2,490 of 3,349 buzzes (74%) marked in [S101B](../../SOURCES.md#s101b-buzz-tables) at 100 m or deeper, and between 55% and 100% of the starts plotted for 2019, sw19_243a and sw19_248a aside. We call a list short below 80%. That is our own line. These are the 13: sw05_199a and b with none at all, sw05_199c, sw08_152a, sw09_141a, sw10_147a, sw10_149a, sw17_186a, sw19_241b, sw19_243a, sw19_245a, sw19_248a and, just below the line with 79.5%, sw19_259b. 27 lists are confirmed, all off Norway. [recordings.csv](recordings.csv) has the shares. For the other 110 lists we found no marks by a person, so nobody knows whether they are complete. (Six of them were [checked since](#how-much-of-each-list-stands-in-rapid-runs) and lack most buzzes.)

A list without a buzz also shows a gap in the clicks there, so a hunt can pass for a rest. We scored the 28 studies that read sw19_243a or take buzzes from these lists three times: without sw19_243a, which decides, without the 13 short lists, and, after the reviews, on the 27 confirmed lists alone.

**Without sw19_243a** the word stays in all 28. One sentence falls, and its section says that it had no plan. [Click gaps](../click-gaps/README.md) T-2438, @Danikanik, finds 14 of 55 silences of two minutes in which whales off Norway stayed deep. Twelve of the 14 come from sw19_243a, sw19_241b and sw19_259b. Without sw19_243a 5 of 45 are left, without the 13 short lists 2 of 23, on the confirmed lists 2 of 18. The main result gets firmer: a gap of eight minutes meant a visit to the surface in 206 of 209 cases, then in 197 of 198, 142 of 142 and 137 of 137.

**Without the 13 short lists** the rule of six plans gives another word. The 137 lists left still hold the 110 unchecked ones. The last row of the table is a seventh study, whose word moves only on the confirmed lists.

| Study | What its plan asks | On the page | Without the 13 short lists | On the 27 confirmed lists |
| --- | --- | --- | --- | --- |
| [Thirty checks](../../theories/failed/thirty-checks.md) T-429, @lazarevtill, A1 and A2 | two dates or more | failed | one date is left: **no verdict** | no pair is left |
| [Clicks before a buzz](../../theories/failed/before-buzz.md) T-2082, @Waland2 | both of its encounters | not reliably predictable | one is left: **no score** | it stops |
| [A rapid train and search clicks](../../theories/failed/buzz-search.md) T-2582, @alexalexalex333000-ctrl | ten matched cases on each of two dates | retired | none on 29 August 2019, 112 before: **inconclusive** | none on either date |
| [A set number of clicks](../../theories/failed/click-budget.md) T-1926, @boris-timofeenko | an interval with 0 and without .5 is "by time" | not settled, +.22 (−.08 to +.53) | **by time**, +.10 (−.18 to +.29) | **by time**, +.16 (−1.03 to +.47) |
| [A beat through silence](../../theories/failed/silent-beat.md) T-1833, @boris-timofeenko | "does not" if the interval ends below .025 | does not, .0250 | **undecided**, .0252 | **undecided**, .070 |
| [A rest before a longer hunt](../../theories/failed/breath-ahead.md) T-1862, @boris-timofeenko | "little planning" if the interval ends below .2 | little planning, +.17 | **undecided**, +.30 | little planning, +.12 |
| [A late click before a pause](../../theories/current/late-click.md) T-1767, @boris-timofeenko, the forecast | a sure gain, in three quarters of the tags, and .03 more area | undecided, +.019 (−.002 to +.039) | undecided, +.015 (−.008 to +.036) | **passes**, +.139 (+.125 to +.151) |

- Three of the six lose sw19_241b and with it a whole date. The other three stand close to a limit. T-1926 rests on two short lists, sw10_147a and sw10_149a. T-1833 had called itself too close on its own page.
- **Toward a companion's buzz stays "not supported".** [T-2061](../../theories/failed/towards-buzz.md), @kateryna-che, asks for .05 and goes from p .118 to .075 without the buzzes of sw19_241b ([whole.py](whole.py)). Without that date altogether it is .040, a row that its page prints and calls one of four, not corrected.
- **On the 27 confirmed lists 12 of the 28 can be scored.** Nine keep their word and three do not: T-1926, T-1833 and the forecast of T-1767. In one of the nine a headline number falls: in [T-1930](../../theories/current/strangers.md), @Danikanik, strangers whose hunts are scattered at random pass for partners in 18% of tries instead of 52%. It should be 5%. The other 16 name lists that are gone, need pairs that are gone, or study whales off Dominica, where no list could be compared. [decisions.csv](decisions.csv) has each.
- **The forecast of T-1767 passes, and complete lists are not the reason.** It passes too on 39 of the 40 lists off Norway, short ones included and only sw19_243a left out: +.108 (+.091 to +.128), a gain in 87% of tags. So it seems to be the one sea. The alarm before a pause is right in 10% of cases, against 2.5% without lateness and 1% by chance. For 31 of these 39 its program knows no place, so a season can stand on both sides. With whole seasons held out it is +.132 (+.107 to +.150) on the 27 and +.116 (+.102 to +.127) on the 39. Its page had said that a model learned in one sea does not fit every other. We found this after the score, so it needs a test on whales that nobody has used yet. It is a forecast of the whale's own next pause and says nothing about listening.

### How much of each list stands in rapid runs

*Added on 27 December 2026 after two studies had stumbled over it, and corrected the same day after [two](https://github.com/DenisSergeevitch/whales2human/pull/3718#pullrequestreview-6520174575) [reviews](https://github.com/DenisSergeevitch/whales2human/pull/3718#pullrequestreview-6520376304): the groups are named by what was measured, what it means for buzzes is said only of lists that were checked, and a gap is called a gap in the listed clicks, not a silence. A description, no plan and no score.*

**In 88 of the 118 listed tags less than 5% of the clicks stand in rapid runs, in 29 it is 10% or more.** A rapid run is five or more gaps in a row under 0.2 s, as in a buzz. The shares go up to 3% in the 88 and up to 77% in the 29. One list, sw21_209a, lies between with 9%. [holds.csv](holds.csv) has a row for each list, by [holds.py](holds.py).

| Sea | Lists | Below 5% | 5% to under 10% | At least 10% |
| --- | ---: | ---: | ---: | ---: |
| Norway | 9 | 1 | 0 | 8 |
| Mediterranean | 8 | 1 | 0 | 7 |
| Kaikōura | 6 | 1 | 0 | 5 |
| Dominica | 32 | 27 | 0 | 5 |
| Azores | 30 | 25 | 1 | 4 |
| Gulf of Mexico | 26 | 26 | 0 | 0 |
| Delaware | 7 | 7 | 0 | 0 |
| Tags that met sonar, not in the authors' list | 32 | 2 | 1 | 29 |

**A low share alone does not say that a list leaves buzzes out.** 43 of the 88 hold rapid runs, sw10_149a as many as 79, and a whale that hunts little has few of them. Only buzzes that somebody else marked can tell. We have them for 14 of the 118:

| Lists | Clicks in rapid runs | Checked against | What the list holds |
| --- | ---: | --- | --- |
| sw05_196a, sw09_153a, sw10_150a, sw16_131a, sw16_134a, sw19_253b | 50 to 77% | [S101B](../../SOURCES.md#s101b-buzz-tables), the plots of 2019 | 89 to 100% of the marked buzzes |
| sw10_147a | 16% | S101B | 46 of 131 |
| sw10_149a | 3% | S101B | 15 of 79 |
| Six off the Azores: sw18_292a, sw19_088a, 137a, 158a, 160a, 163a | 0.1 to 2% | [S340A](../../SOURCES.md#s340a-azores-dive-segments), new | 82 rapid runs in all, where 845 buzzes were counted |

So all seven of the 88 that could be checked lack most of the buzzes. For the other 81 nobody knows.

**A gap in the listed clicks does not prove a buzz.** For the six Azores lists we laid the half minutes of S340A over the clicks by depth ([azores.py](azores.py), [output](azores.txt), [rows](azores.csv)). A gap of 5 s or more touches 376 of 534 half minutes with a counted buzz, and 912 of 2,609 others of the hunt. But of 990 gaps of 5 to 20 s only 298 (30%) lie in a half minute with a buzz, where chance gives 17%. If the half minutes are moved by 30 s or more, 24% or less are left, so they lie in the right place.

**Nor does it prove that the whale was silent, on any list.** Three of the six lists that hold most of the marked buzzes miss some of them: sw10_150a 21 of 187, sw05_196a 7 of 139, sw16_131a 1 of 42 ([recordings.csv](recordings.csv)). And marked buzzes say nothing about single clicks that a list may lack.

A comparison of two lists, and even more of two seas, can therefore be one of rapid runs. Two open studies show what that does:

- **It turned the sign of a depth.** The clicks in rapid runs lie 71 m deeper than the others of their dive. So gaps in the clicks came out 27 m deeper than the mean of the dive in the lists below 10%, and 27 m shallower in the lists with 10% or more. Measured from the other clicks alone, the 27 m shallower become 3 m deeper ([#3619](https://github.com/DenisSergeevitch/whales2human/pull/3619#pullrequestreview-6519935944)).
- **It hid a change of pace.** At equal length a deeper dive holds fewer clicks, −0.18 (p = .0006) without those in rapid runs and −0.03 (p = .67) with them ([#3629](https://github.com/DenisSergeevitch/whales2human/pull/3629#pullrequestreview-6519949601)).

**What to do:** take the clicks in rapid runs out first, then give the result for each group. Call a gap a gap in the listed clicks, on every list. Whoever wants to say that the whale was silent in a given interval, or that it buzzed, needs evidence from that interval that does not come from the list, such as the sound itself or what a person marked there.

The six lists off the Azores are short by our own line above, too, so it is 19 of 46. We did not score the 28 studies again without them. The runs on the 27 confirmed lists leave them out.

## The minutes of two tags

*Added on 27 December 2026.* Both tables cut every record into minutes counted from its own start. So the minutes of two whales that wore tags at the same time begin at different seconds in 12 of 16 pairs, 3 to 43 s apart ([program](minutes.py), [output](minutes.txt)). Whoever matches them by number (time // 60) and asks what the last minute of one whale says about the next of the other then reads up to 43 s of the answer, in one of the two directions. @kateryna-che found and mended this [in T-1655](../../theories/failed/buzz-next-move.md#corrected-on-23-december-the-clocks-of-2019), and @SeiOkami went by the seconds from the start in [#1914](https://github.com/DenisSergeevitch/whales2human/pull/1914), both for tags of 2019. The five pairs of 2005 and 2017 are looked up here. **Take the sender's last minute that is over when the listener's next one begins.**

## How close the others are

The other 89 studies on S160W keep their word, and we found no sentence on their pages that falls: 87 with other numbers, two with the same. So do 18 of the 28 on S429C with other numbers, and three with the same output. [decisions.csv](decisions.csv) has a row for each: what its rule asks, the word on the page, the word now and what moved.

T-442 above now ends .00001 short of its limit. The one discovery that reads these marks, [T-2258](../../discoveries/slow-click-hunt-over.md), stands: its test is on whales of 2005 and 2010.

## What this cannot clear

- **1,371 minutes of 2019** that no page covers and no click list that we could confirm.
- **The marks of 2005 to 2010,** which we could only set beside another table of the same group.
- **Three columns cannot be repaired.** `state`, `NF_prob` and `LRS_prob` of S160W come from the authors' model, which used the marks. For studies that read them only the run without the dives is a fair check.
- **104 of 150 click lists** have nothing to be compared with, 110 when this was scored. Some look short, among them sw03_253a, b and c, sw21_215b, sw21_230a and pm10_228b. They stay in when we leave out the 13.
- We do not know how the marks were lost. That both whales lost whole dives in a row suggests a step of the file's making, not a slip of the ear.
- All recordings are reused, and we had seen the fault before we wrote the plan. Everything here is exploratory.

## What was run

Every command on the pages of `main` at `b0a770703`, with [tools/rerun.py](../../tools/rerun.md): twice on the published files, then on the repaired ones. A program counts if it reaches the word `BUZZ_pres` or the file `clall.txt` by itself or through a program that it imports or names ([reach.py](reach.py)). [commands.csv](commands.csv) has a row for each command, with how it ended or why it was not run.

- **S160W, 390 programs.** 266 ran, 46 of them by hand because the tool cannot follow their command. With the marks put back 180 print something else, 57 the same, 20 never open the table, and 9 stop at their own check of the published numbers or want the output of a score. The other 124 were not run. About half of them read other recordings or no marks, and most others are second programs of a study whose score was run.
- **S429C, 562 programs:** 547 that reach `clall.txt` and 15 that only get it in their command. 132 ran, 36 of them by hand. Without sw19_243a 50 print something else, 81 the same, and one never opens the archive. The other 430 were not run: 374 take a fixed set of recordings without sw19_243a, 14 keep to the authors' list of tags used, which lacks it, and commands.csv gives the reason for the other 42. We searched the code of all of them for this and read it where the search was not clear.
- **Without the 13 short lists.** 37 of these programs stop, because they name a list that was taken out. 31 belong to eight of the 28 studies. For six of these we took the row that their own output gives without that date, T-2061 has whole.py, and T-2082 cannot be scored. The other six programs read search clicks, not buzzes, and we left it at that.
- **On the 27 confirmed lists** we ran the scores by hand, not the second programs. For T-429, T-2582 and the three studies off Dominica there was nothing to run, since the lists that they name are not among the 27. `lists.py clean` writes this archive as `whole`.

**What differs from the plan.**

- Added after the score: [rest.py](rest.py), the column *from clicks*, the comparison of all pairs of lists and the runs on the 27 confirmed lists. @solucas1 ran the seven programs on that table and again without the 487 minutes. We ran them on our own copy of it, by hand. All values agree.
- The plan asked for every published command. On S429C we ran only the programs that sw19_243a can reach. [T-2481](../sonar-audit/README.md), @Danikanik, had run 113 commands without all 32 whales exposed to sonar, sw19_243a among them, and found no changed verdict.
- Not run although they take every list: `silent-beat/score.py` of T-1833 needs a file of S1767C that we do not have. Its verdict comes from `shuffle.py`, which prints the same interval. [T-2729](../../theories/current/hunt-clock.md), @weals-theater, gives its scores without the exposed whales on its own page, with the same directions.
- The plan did not say which page counts. [plots.py](plots.py) takes every page whose depth line lies on the table, whatever the length of the day it draws. Where the clock labels do not fit the grid, the depth line sets the clock. A circle belongs to the panel that holds its centre.
- The season split of T-1767 ran on a copy of `ListOfTagsUsed.txt` that names Norway for the tags without a place.
- The plan did not say how a marked buzz is found on a click list. [lists.py](lists.py) asks for a listed buzz within 1 s of the interval marked in S101B, and within 5 s of a plotted start. sw19_248a has no plot of its own and is compared with those of sw19_248b, the other tag on the same whale, over its own hours.
- S243C adds nothing. Its seven tags carry the same marks as S101B.
- The run without the dives was read for every study in the two tables above and wherever a program prints a verdict, not for every number of the other 89.
- Four programs ran with `python -O`, which skips their checks of counts. Under Python 3.15 the tool stops programs that ask for a file's size. We used it with a one-line repair. It also reports the size of the published file. With a shorter one pandas 3.1 reads past the end and stops, so five second programs were run by hand. Those runs answer a check of the archive's SHA-256 with the published one, as the tool does.

## What the reviews changed

The [first version](https://github.com/sergey-nechaev/whales2human/blob/3a0096b00/experiments/buzz-marks/README.md) was read by @solucas1, [@storozhukkk](https://github.com/DenisSergeevitch/whales2human/pull/2964#pullrequestreview-6507997882), [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2964#pullrequestreview-6508285188), @GusevV1987 and [the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2964#pullrequestreview-6508396521). The 257 minutes, the seven verdicts and the nineteen sentences stand. These things were wrong:

- **A study was missing.** `reach.py` did not follow `import_module("buzz-direction.score")`, so [T-1225](../../theories/failed/activity-switch.md), @artkruglov, was in no table. It stays retired: 151 of 999 shifts do as well, 176 before, and fewer than 50 were asked. The scorer of T-1006 had no row either. The new reach.py finds 41 more programs that lead to `BUZZ_pres`. Five had no row. It also drops 25 programs that only shared a name with one that reads the click lists, and finds 16 that it had missed there.
- **Pages were missing.** `plots.py` skipped narrow panels, such as sw19_245a on pages 230 and 232, circles over the edge of a panel, and all of 2016 and 2017, which we had called too coarse. It covered 11,168 minutes of 2019, many of them only on pages that draw a whole day, and left 2,718 without any check. Now it is 12,760 and 1,371. Nine marks had seemed to lack a circle. All nine have one.
- **"No other two lists share more than 3%"** was wrong. Five do, by chance.
- **"On whole lists"** meant 137 lists, 110 of which nobody had compared. It now says what it is, and the 27 confirmed lists stand by themselves. There T-1862 returns to the word on its page.
- **The six studies followed no single rule.** T-2061 stays above its limit of .05 and is out. T-2582 loses a whole date and is in.
- **"More than 20 km apart"** was said of the minutes that are scored. It holds for the sonar exposures only.

## Until the tables are mended

Read S160W through `plots.py repair` and give the result with both tables. Leave out sw19_243a and the 12 other lists that [recordings.csv](recordings.csv) calls not whole. For a list that it does not name, say that nobody has compared it.
