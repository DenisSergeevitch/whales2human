# Plan: does a sperm whale's click pace foretell the pace of the whale heard one to three hours later, at seven new places in the Pacific?

Written on 25 December 2026, before any pace of these recordings was compared, shown or averaged. Owner @kuatro, with Claude Code (Claude Opus 5.6). Times below are UTC.

## Why

A hunting sperm whale clicks about twice a second. In the Gulf of Mexico the pace of one train of clicks says a little about the pace of the next one heard at the same place some hours later ([T-2666](../../discoveries/pace-hours-apart.md), @abarsegov). Whoever claims that one whale's clicks change another's pace has to beat this likeness, because it needs no listening. So far it rests on one sea, and there it was absent in the last seven months.

**Closest result, shared encounters and what separates the explanations, in one sentence:** T-2666 found +0.18 (0.15 to 0.22) for whales of any size 0.5 to 3.1 hours apart in the Gulf, [T-2636](../../theories/failed/pacific-pace-hour.md) could "neither confirm nor deny it" at four Pacific places with 48 pairs (+0.16, −0.08 to +0.41), none of our places or days are in either, and a pace that belongs to **the hours** predicts that trains 1 to 3 hours apart are more alike than trains 1 to 3 days apart, while a pace that belongs to **the place or the season** predicts that both are equally alike.

| If | 1 to 3 hours apart | 1 to 3 days apart |
| --- | --- | --- |
| nothing is shared | 0 | 0 |
| place, season or the kind of whale sets the pace for days | above 0 | as much |
| the hours set it: one group, one whale again, food, depth, or whales that heed each other | above 0 | less |

**What it cannot say:** whether the later whale heard the earlier one, or whether the two are different whales. A yes would be one more reason *not* to read a shared pace as an answer. No check of the listener stage can pass here. The missing check it could pass is *transferred* for the shared pace of T-2666, in another ocean.

## The sound

NOAA Pacific Islands Fisheries Science Center (2021), *Pacific Islands Passive Acoustic Network (PIPAN) 10kHz Data*, [doi:10.25921/Z787-9Y54](https://doi.org/10.25921/Z787-9Y54), public domain by its [data.gov record](https://catalog.data.gov/dataset/pacific-islands-passive-acoustic-network-pipan-10khz-data). One hydrophone near the sea floor at each place. See [S2636P](../../SOURCES.md#s2636p-pacific-islands-recordings-of-noaa) and [SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings).

- **Test:** every deployment in the archive at Hawaii Island, Tinian, Pagan, Palmyra (two positions), Howland, Kingman, the equator, and the deep one at Ladd Seamount (`laddsm_d_03`).
- **Not used:** Wake, Saipan, Pearl and Hermes Reef and Kauai, whose paces T-2636 has shown. The shallow Ladd Seamount deployments: one shaped the program of T-2636. Cross Seamount: its mooring knocks ([T-2639](../../theories/current/pacific-fast-start.md)).
- **What others did with these deployments:** @Tenischev read them for calls and depth (T-2639), not for pace. A few clips off Hawaii Island are in T-2176 and T-1427. Merkens and colleagues marked by hand when sperm whales are present up to 2013 ([2019](https://doi.org/10.3354/esr00960)).
- **Humpbacks:** they sing off Hawaii Island from December to April and their pulses can pass for clicks. Those months at Hawaii Island are left out of the test and shown apart.

## Every rule

1. **Look:** at every full and half hour of the recorder's clock the program reads 6 s. If the recorder sleeps then, the next sound within 10 minutes. At least 10 minutes lie between two looks. A look must fit, with the 20 s after it, into one block of the recording, and starts 0.3 s or more after the block does.
2. **Row, piece and pace** are those of T-2636, rules 3 to 6 of [its plan](../pacific-pace-hour/plan.md), by its own unchanged program [sound.py](../pacific-pace-hour/sound.py): a look with a steady row of five clicks is read on to 20 s, and a pace is given only if one whale stands out from all other sounds.
3. **Counted:** pieces with a pace below 1.2 s, as in T-2666.
4. **Value:** logarithm of the pace less the mean of its deployment.
5. **Near pairs:** two pieces of one deployment 0.9 to 3.1 hours apart. We start at 0.9 h and not at 0.5 h, because one whale can click through most of an hour in a single dive. **Day pairs:** 24 to 72 hours apart. Limits included.
6. **Likeness,** as in T-2666: the sum over pairs of the product of the two values, divided by the sum of the mean of their squares. 1 is the same pace, 0 that of strangers. A pair weighs 1 / √(pairs of the one × pairs of the other), counted among the pairs of that kind.
7. **Range:** weeks of a deployment (168 hours, counted from 1 January 2005) are drawn with replacement, 4,000 times, 2.5% to 97.5%. A pair belongs to the week of its earlier piece. All weeks with a counted piece are drawn, and both kinds of pairs from the same draw.

| | Prediction | Holds if |
| --- | --- | --- |
| **A** | Pieces 0.9 to 3.1 hours apart have a similar pace | lower end above 0 |
| **B** | They are more alike than pieces 1 to 3 days apart | lower end of the difference above 0 |

**Held** needs A and B. **Not confirmed** if either misses. **No verdict** if fewer than 15 weeks have a near pair, the limit of T-2666.
If the upper end of A is below +0.15, a likeness as strong as in the Gulf (the lower end of its +0.18) is excluded here.

Scored once by `score.py score`. The program was tried on made-up tables only, and a [second one](recount.py), in plain Python and written from the rules above, gave the same numbers there.

## Without a vote

- **C:** A with the number of sounds, noise, loudness, purity of the row and the hour of the sun (two waves) taken out.
- **S, unlike whales:** pairs whose clicks both show a clear spacing of the pulses, 0.30 ms or more apart. [Planted clicks](planted.txt) are read right within 0.15 ms where the echo of the sea floor falls outside 2.2 to 7 ms, and often wrong where it falls inside. The microphones hang about 10 m above the floor, so that happens for whales standing 10 to 30 degrees above the horizon. **So S can call one whale two, and gets no vote.**
- Other times apart, each place alone and left out, paces below 0.8 s only, and the humpback months.

## What could make a false yes

- **One whale heard again,** on its next dive. Likely in part, and this test cannot remove it. A yes then means "the pace of the hours", not "of another whale".
- **Machines** tick for days. They raise the day pairs too, which is what B is for. Rows steadier than 1.2% are left out by rule 2.
- **Few weeks with many pairs.** Weeks are drawn, not pairs, and every place is left out once.

## Added on 25 December 2026 while the sound was being read, before any pace was compared or shown

**A second pass.** With half of the files read, 36,440 looks had given 128 paces and 24 near pairs, too few for a verdict. So the program goes back: up to 3 hours 10 minutes before and after every look *with a row*, it also looks at every full ten minutes that is not a half hour, or at the next sound within 4 minutes. A second-pass look closer than 4 minutes to one already kept is dropped. All other rules stay. Whether a place is read more closely depends on whether clicks are heard and never on their pace. Counting rows, not paces, also keeps the choice free of what the first pass measured.

Several pieces can now come from one dive. The weights of rule 6 and the drawing of whole weeks in rule 7 are there for that: more pieces make a visit better measured, but they do not make it two visits.

## Counts and power, 25 December 2026, still before any pace was compared or shown

- **Everything is read:** 366,687 looks in 30,304 files of the eight places (the title says seven, the list above is right). The 262 first files of `hawaii_01` carry no usable clock and are left out. 9,955 looks had a row and 2,709 gave a pace. The likeness is counted on **1,923 pieces in 311 weeks**, with **1,651 near pairs in 178 weeks** and 6,022 day pairs ([output](supply.txt)). The heaviest week has 5% of the near pairs, Hawaii Island more than half. There will be a verdict.
- **S has no data.** Only 68 pieces have a clear spacing. So nothing here can tell one whale heard twice from two whales.
- **Power** ([output](power.txt)), 200 drawings for the real times. The likeness fades in four hours. A drawn likeness of +0.16, near the lower end of the Gulf's +0.18 (0.15 to 0.22), is held in all of them, +0.10 in 82%, +0.07 in 55% and +0.04 in 19%. With nothing shared both hold in 1%. If only whole weeks have a pace, A holds in 45% but both in 8%, which is what B is for.
- **The measure reads 0.02 low** when nothing is shared, because the mean of the deployment holds the pieces themselves. That makes a yes harder and an exclusion of +0.15 a little easier.
- **So:** a likeness as strong as in the Gulf cannot well be missed. "Not confirmed" would leave one below about +0.10 open.
- Repaired while reading: three short files that the archive sends whole were first taken for errors, and were read again. The second pass did not go round their looks.

Table [pieces.csv](pieces.csv), SHA-256 `7b15078bab13b3248d45598cacfb60fc23d1b5ca46c9c6c7f38d7ee33c31fa96`.
