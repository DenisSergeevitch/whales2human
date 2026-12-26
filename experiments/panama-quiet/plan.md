# Plan: do Bryde's whales in another ocean also fall quiet after a neighbour's call, and does the sound hold calls that the list lost?

Written before the score. Owner: @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. New track.

## Question

[T-2751](https://github.com/DenisSergeevitch/whales2human/pull/2751) counted placed calls of Bryde's whales off Kauai. From 10 to 30 s after the call of a neighbour 10 to 45 km away arrives, the listening whale has 4 calls in the table where 61 were due. Either the whales wait, or the Navy's recorders and call finder lose a call that follows another whale's call. That stayed open, because nobody here had the sound.

A second set of placed Bryde's whale calls exists: the Panama Basin, other recorders, another team, another call finder. **It comes with the sound of every listed call.** So two questions can be asked, in this order:

1. **The list.** Is the same quiet time there?
2. **The sound.** If it is, are there calls in the sound, in those quiet seconds, that the list does not have?

Closest results: T-2751 and [T-2687](https://github.com/DenisSergeevitch/whales2human/pull/2687) (minke whales, same recorders as T-2751). No recording is shared with them or with any page here. The observation that separates the rivals is an unlisted call, heard at the listener's own place, in the seconds in which the list is empty.

## Rivals

| Explanation | List, 10 to 30 s after arrival | Sound, 5 to 30 s after arrival |
| --- | --- | --- |
| The listener makes no call then | almost empty | no unlisted call |
| Calls are lost by the finder or the analyst | almost empty | unlisted calls |
| No link in this group | as usual | no unlisted call |

**What this can not separate:** a whale that waits because it heard the call, and whales that take steady turns by any other means. Three whales with steady rhythms could also miss each other by luck for some hours. The chance level below is made for that.

## Data

Tary, J. B., Peirce, C., Hobbs, R. W. (2025), *Bryde's whale calls from the Panama Basin, recorded during the JC114 cruise*, [doi:10.5281/zenodo.14998950](https://doi.org/10.5281/zenodo.14998950), CC BY 4.0, read on 25 December 2026. SHA-256 of every file used: [inputs.sha256](inputs.sha256). Nothing is copied here.

- 25 recorders on the sea floor at 3 km depth, 5 km apart, in a square of 20 by 20 km near the Costa Rica Rift, and one string of hydrophones, January and February 2015.
- 1,966 calls found by an energy trigger and then by likeness to known calls (a "subspace detector"). 938 lines with a place. Papers: [Tary et al. 2024](https://doi.org/10.1121/10.0025290) (we could read only the abstract), [Tary, Peirce and Hobbs 2025](https://doi.org/10.1121/10.0036223), [Tary et al. 2025](https://doi.org/10.1121/10.0039043).
- For each call a clip of 22 to 33 s from all recorders.
- By the authors' own test on known examples the finder misses about 21% of calls (recall 0.79) and gives 3% false ones. They do not say how it treats a call close after another.

**One afternoon can be used.** On 29 January 2015 three whales called at the same time for hours, 10 to 23 km apart, inside the ring of recorders. All 165 listed calls of that day have a place, most within 0.5 km. The authors say that several whales called at once on that day. On other days calls have no place, or errors of 8 km and more, or one whale was there, or 20 of the 25 recorders had been taken up (1 February). The ship's airguns stopped at 14:23:34 that day and began again on the next ([cruise report](https://www.bodc.ac.uk/resources/inventories/cruise_inventory/reports/jc114.pdf)); the three whales are listed from 14:25 to 21:28.

**So the unit is one group on one day.** A yes shows that the quiet exists elsewhere. It can not say how common it is.

**Other tables looked at.** Gray whales off Granite Canyon, California (Guazzo 2017, [doi:10.82144/acb3bd80](https://doi.org/10.82144/acb3bd80), 11,463 calls): the array is about 2 km wide and the places lie within 5 km, so sound needs under 4 s from whale to whale; a whale makes about 6 calls a day while passing; the open copy has no track mark; and the finder is of the same family, by an overlapping team. It can not test the arrival. Not used.

## What was seen before this plan

The clips and calls of 26 January, on which the listening was set up. For 29 January: places by hour, own gaps of each whale, distances, the counts below, and the authors' labels (their tracks 1, 2 and 3 are our three whales). In the authors' track 2 one gap of 5 s was seen; it is a call placed twice. No clip of 29 January was listened to or measured. When a whale called relative to another whale's call was not computed.

## Part 1. The list

1. **Calls:** `NonLinLoc_locations.txt`, 29 January from 12:00. Time is when the whale called. x = (longitude + 83.78) × 111.1 km, y = (latitude − 3.27) × 110.6 km.
2. **Whales, by place alone:** north of y = 5 km is "north" (74 calls). The rest swim east one behind the other: "south, ahead" (27) if x > −6 + 4 × (hours after 14:00) and it is before 18:00, else "south, behind" (61). A second call of the same whale within 10 s is the same call placed twice and is dropped (2 calls).
3. **All rules of T-2751 stay as they are:** each pair both ways; arrival = time of the call + distance / 1.5 km/s; the listener on record 320 s before and after; 10 to 45 km; at most 7 calls of the listener in the 320 s either side of the arrival and 8 of the caller either side of its call; **seen** = the listener's calls from 10 up to 30 s after arrival; **due** = 20 s times its own pace 120 to 300 s before and after.
4. **Chance level:** each whale's calls are moved in time by one random amount up to 15 minutes either way, 9,999 times. p = share of these worlds with a ratio as low.

**Counts:** 239 calls heard, **13.1 due** in the 20 s, 6.6 due in the first 10 s, 12.8 due while neither whale can have heard the other. North and ahead 3.6, north and behind 6.4, ahead and behind 3.1. With the link cut the ratio is 0.42 or less in 2% of worlds ([output](counts.txt)).

**Rule**

- **Quiet:** ratio at most 0.40, p at most .02, at most 0.55 without any one of the three pairs, and lower than the ratio for "neither has heard the other".
- **No quiet of the Kauai size:** ratio 0.60 or more.
- **Undecided:** anything else.

| Made-up case, 300 runs each | "Quiet" | "No quiet of the Kauai size" | Undecided | Ratio, mean |
| --- | ---: | ---: | ---: | ---: |
| **No link** | **2** | 270 | 28 | 0.99 |
| No link, spells in which half of all calls are missed | 3 | 268 | 29 | 1.04 |
| Finder deaf for 5 s after another whale's call | 1 | 280 | 19 | 1.05 |
| Finder deaf for 30 s | 171 | 13 | 116 | 0.28 |
| **Finder deaf for 60 s** | **278** | 0 | 22 | 0.00 |
| Finder deaf for 90 s | 106 | 0 | 194 | 0.00 |
| **Whales put calls off as in T-2751** | **285** | 0 | 15 | 0.13 |
| the same, 80% as strong | 217 | 17 | 66 | 0.31 |
| 60% as strong | 104 | 76 | 120 | 0.48 |
| 40% as strong | 30 | 167 | 103 | 0.64 |
| Whales skip the call for good, as strong as T-2751 | 229 | 6 | 65 | 0.15 |
| the same, 70% as strong | 74 | 78 | 148 | 0.47 |

False yes with no link: 0.7%. A quiet as deep as off Kauai is found in 95%. **The list alone does not tell a quiet whale from a deaf finder.** Hence part 2. ([output](made-up.txt))

## Part 2. The sound

1. **Where to listen.** Each of the 165 clips, for each of the three whales, at its own place at that moment (straight line between its calls).
2. **How.** Sound from 32 to 40 Hz, where the first second of the call lies, smoothed over 0.5 s, in dB. At each of the four recorders nearest to the whale we take the moment at which a call made then would arrive (sea floor 3 km deep, 1.5 km/s, plus 0.7 s to the crest). The rise there = highest level within 0.3 s either side, less the highest level 1 to 2 s earlier. The score is the middle value of the four.
3. **Heard:** 17 dB or more. On 26 January, one whale alone, listed calls scored 20 dB or more at the whale's place, and at 102 wrong places 10 km off no moment passed 16.3 dB ([output](tune.txt)).
4. **Not listed:** no listed call of that whale from 12 s before to 2 s after. The 12 s take out echoes between sea floor and surface; no whale here has two listed calls within 169 s.
5. **From there:** if we search a grid of 2 km steps, the best place for that sound lies within 5 km of the whale.
6. **When.** The class of a moment is set by the latest listed calls of the other two whales: 5 to 30 s after an arrival, 0 to 5 s after, sound still on its way, any other time. Overlapping clips count once.

**Counts from the clip lengths alone:** 1,637 s can be listened to 5 to 30 s after an arrival. **4.6 calls are due** there. When whales are moved in time, those seconds hold no call in 1.3% of worlds ([output](cover.txt)). We take from 5 s, not 10, because the clips end soon after and T-2751 found the quiet from 5 s on.

**Rule, for U = unlisted sounds from there, 5 to 30 s after an arrival**

- **Calls are lost:** U is 2 or more.
- **No sign of lost calls:** U is 0, and at least 90% of planted calls are heard.
- **Unclear:** U is 1, or too few planted calls are heard.

**Planted calls:** a listed call of the listener, cut from its own clip, is added to the clips of the others at a random moment 0 to 20 s after their call. This shows whether *our* listening goes deaf after a call.

**Trial on invented clips** ([program](fake.py), 20 sets each, [output](made-up-sound.txt)): with calls dropped from the list for 60 s after another whale's call but kept in the sound, U was 2 or more in 17, 1 in 3 and 0 in 0 of 20 sets. With no link and a complete list, and with calls that were never made, U was 0 in all 40 sets.

## What the two parts say together

| List | Sound | Reading |
| --- | --- | --- |
| Quiet | No sign of lost calls | These whales did not call in the seconds after a neighbour's call. Lost calls do not explain it here |
| Quiet | Calls are lost | The gap comes from the list. This counts against T-2751 too |
| Quiet | Unclear | Open |
| No quiet | any | Not every group of Bryde's whales does what T-2751 saw |
| Undecided | any | Nothing learned about the quiet; the sound result is reported |

## Planned rows that do not decide

Each pair, each listener, first 10 s, places within 4 km only, places by the authors' second method (hypoDD), usual pace from all 300 s, steps of 10 s from −60 to 150 s, other speeds of sound; how many listed calls we hear ourselves; unlisted sounds in the other three classes; a list of every unlisted sound.

## What it can not show

- How common the quiet is. One group, one afternoon.
- A weak quiet. See the rows with 60% and 40%.
- Anything more than about 15 s after an arrival, for most clips, in the sound.
- Whether a whale waits to listen or to be heard, or what a call means.
- That T-2751's own table lost no calls. Only its own sound can show that.
- Anything directly about sperm whales.
