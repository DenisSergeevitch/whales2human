# Plan: does a quick call still mean "I am going down" when a whole family is known to stay up?

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · 24 December 2026 · written and pushed before the gaps inside the calls of the birth table were scored

## The finding under test

Sperm whales talk in codas, short groups of clicks. The [README](../../README.md#discoveries-so-far) says of [W02](../../discoveries/dive.md): when the first five clicks take less than half a second, the caller stays below 10 m for at least 20 minutes on 19 of 20 trips, and after a slower start on 2 of 25. [T-1947](../../theories/current/way-down.md) says that this is one sign: the call `5R1`, five quick even clicks, comes "almost only while they dive", "none at the surface". The caller stage of the progress bar rests on W02, and [F04](../../theories/failed/dive-state.md), [T-539](../../theories/current/companion-regular.md) and [T-1895](../../theories/current/exchange-state.md) lean the same way.

**Why this one.** All of these pages use the same tags off Dominica, 2014 to 2016, with calls marked by one team. No other collection has been asked. Of the other findings about calls, W01 and W04 were tried on other seas and by other teams, and W03 was challenged in T-2357 and T-2538.

**Closest results.** T-1895 looked at the same birth and found that the common call `1+1+3` is quick there for hours at the surface. That is another call (about 0.8 to 1.05 s, never under half a second) and leaves W02 and `5R1` untouched. [T-237](../../theories/failed/newborn-contact.md) used the half-second line at the birth to forecast how many whales touch the newborn. Nobody has counted there how often calls start quickly while the family stays up. [T-1590](../../theories/current/surface-opening.md) asked on the tags whether a quick start near the surface comes before a dive, and could not tell.

## Two explanations

- **Sign of the dive.** Whales make the quick call when they go down. In a family that stays up it is rare.
- **A call like others, missed at the surface.** The tables of the tags leave out most calls made at the surface ([T-1487](../../theories/current/deaf-surface.md): one in ten listed at 0 to 0.5 m). W02 looks only at callers deeper than 10 m. If whales make quick calls at the surface as well, "19 of 20" says where we looked and not what the call tells. Then a family at the surface makes them about as often as whales on the tags do over all their calls.

| Share of calls with five clicks or more | Quick even five (like `5R1`) | Quick start (W02) |
| --- | ---: | ---: |
| Tags, going down | 209 of 371, 56% | 275 of 371, 74% |
| Tags, not going down, below 10 m | 3 of 483, 0.6% | 6 of 483, 1.2% |
| Tags, not going down, at 10 m or shallower | 9 of 396, 2.3% | 66 of 396, 17% |
| Tags, not going down, together | 12 of 879, **1.4%** | 72 of 879, 8% |
| Tags, all calls | 221 of 1,250, **18%** | 347 of 1,250, 28% |

These are from our own program, [tags.py](tags.py), which first rebuilds the published numbers from the raw tables: 19 and 1, 2 and 23 for W02, and 196 calls of `5R1`, 98% on the way down, for T-1947 ([output](tags.txt)). **The table already shows one thing that no page says in a number: above 10 m the half-second start is common on the tags too, without a dive.** We saw this before the plan.

So the first explanation foretells about 1.4% of quick even fives at the birth and the second about 18%. The line is **5%**, near the middle of the two as ratios.

## Data

- **The birth of 8 July 2023**, [S05](../../SOURCES.md#s05-birth-encounter), 5,731 calls in 17 recordings from one hydrophone, found by a program of the University of Haifa. Another year, another recorder and another team than the tags. One family, unit A, eleven whales, watched from boats and by drone ([Aluma and colleagues 2026](https://doi.org/10.1038/s41598-025-27438-3)). The paper says that the birth was complete at 11:45:45 and that the first whale "made a fluke-up foraging dive" at 13:39. No depth, no sure callers.
- **What unit A does on other days**, so that a zero can mean something. Boats, 2005 to 2010: 190 calls of five clicks or more on 8 dates ([S01](../../SOURCES.md#s01-dominica-dialogues), `DominicaCodas.csv`, unit `A`, year up to 2010). Boats, March 2023: 86 such calls in 9 recordings on 7 dates ([S62R](../../SOURCES.md#s62r-remote-codas); the unit and date from sheet A of [S120](../../SOURCES.md#s120-dominica-pulse-intervals)), marked by the same Haifa group. On the tag of ATWOOD, unit A, 42 of 70 calls going down are quick even fives.
- The tags: [S19A](../../SOURCES.md#s19a-retagged-deployment), S01 dialogues, [S06](../../SOURCES.md#s06-depth-and-posture).
- All files with SHA-256 in [data.sha256](data.sha256). No data in the repository.

**Already seen.** All numbers for the tags above. At the birth: 4,394 of the 5,731 calls are `1+1+3` and the second type is `4R` (from the paper), so quick even fives cannot be more than about a fifth. T-1895 found "a handful" of `1+1+3`-shaped calls near 0.33 s. T-237 printed that its forecasts in recordings 279, 280, 282, 283 and 292 met 14 different quick starts among 94 calls. So for the quick **start** we expect a yes, and we show the recordings outside those five by themselves. For the quick **even five** no count was seen by us. Of the birth table we looked only at start times, numbers of clicks and how many calls stand alone. While finding out how the sheets of 2022 and 2023 are laid out we saw six rows each of three recordings that are not used here.

## Which calls count

1. **A call** is a row. Its gaps are read up to the first zero, empty or `NaN` field. Three rows with a gap after such a field are left out. Calls with five clicks or more count.
2. **Quick start** (W02): the first four gaps add up to less than 0.5 s. **Quick even five:** exactly five clicks, the four gaps add up to less than 0.5 s, and the longest gap is at most 2.5 times the shortest. All 196 calls of `5R1` on the tags pass this rule, and besides them 25 of `5R2`.
3. **Before the first feeding dive:** recordings 277 to 283, 285 and 286. T-237 read the starts of 277 to 285 and 292 from Figure 6 of the paper, to about a minute. 286 lies between 285 and 292. Even if all the free time between them came before it, its last call is 27 minutes before the first feeding dive. So no caller of the family went on a feeding dive in the 20 minutes after any of these calls. **2,326 calls** of five clicks or more.
4. Shown but without a vote: 287 (485 calls), which may reach into the last 20 minutes before that dive. 288 and 289 (483), which may lie on either side of it. 290 to 294 (1,891), which begin after it. If the call is a sign of the dive, its share should rise there.
5. **Calls alone:** no click of another call from 0.3 s before the first to 0.3 s after the last click. 837 of the 2,326. Clicks of two whales put into one call, or one long quick call cut in two, could make false quick fives. They are rare among these.

**What share of the data meets the condition of W02?** W02 speaks of callers below 10 m. At the birth nobody knows the caller's depth, and whales dived under the mother. So this does not test W02 inside its own condition. It tests the wider reading, that the start of a call tells of a dive to somebody who only hears it.

## The vote

For each of the two signs the share among the 2,326 calls, with a 95% range from drawing five-minute pieces of recordings (24 pieces) 2,000 times.

- **ABOVE:** the range lies above 5% for all calls and for calls alone, and the share stays above 5% without any one recording.
- **BELOW:** the range for all calls lies below 5%, and the share stays below 5% without any one recording. For BELOW, unit A must also make the call on other days, at least 5% of its 276 boat calls together. If not, the reading is undecided.
- **UNDECIDED** otherwise.

**Quick even five decides about T-1947.** ABOVE: "almost only while they dive" does not hold outside the tags. BELOW: it is firmer, in another year and with another team's marks.
**Quick start decides about the reach of W02.** ABOVE: the README row should say that the rule holds only for a caller already known to be below 10 m. BELOW: the start is a sign also for a listener who does not know the depth.

## Could it find it, and could it fail?

[made_up.py](made_up.py) keeps the real start times and numbers of calls, and fills in calls of tagged whales as patterns. Quick fives come in runs of eight or so. 400 made-up births in each row ([output](made_up.txt)):

| Made-up truth | ABOVE | BELOW | Undecided |
| --- | ---: | ---: | ---: |
| 1.4%, as on tags when not going down | 0% | **84%** | 16% |
| 1.4%, and 10% of overlapping clicks written to the wrong call | 0% | 89% | 11% |
| 1.4%, and 25% | 0% | 94% | 6% |
| 1.4%, and 10% of calls are long quick ones cut in two | **0%** | 0% | 100% |
| 5%, on the line | 2% | 6% | 92% |
| 9% | 60% | 0% | 40% |
| 18%, as on tags over all calls | **100%** | 0% | 0% |
| 18%, and 10% wrong clicks | 100% | 0% | 0% |

A false ABOVE from faults in the marks does not come up. The version before this plan asked calls alone for BELOW as well. That found a true 1.4% in only 60% of 20 tries, because short calls stand alone more often than long ones, so we took it out before the plan.

## What it cannot show

- It is **one encounter**, an unusual one, and one family. A share above the line shows that the call is made without a dive. It does not say how often other families do so. The range covers the pieces of this day and no other day.
- The depth and the name of the caller are not known, nor what a listener makes of the call.
- We take it from the paper that no whale of the family fed at depth before 13:39. A strange whale diving nearby could have been recorded.
- A quick five found by a program was not checked by ear.
- BELOW would not show that the call causes or announces anything.
