# Plan: two numbers for the ground at rocky islands

27 December 2026, 10:26 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any echo was measured in the 773 recordings of the test

## The question

A microphone 10 m above the sea floor hears each click of a sperm whale twice within some thousandths of a second (ms): straight, and off the ground. In [T-3821](../../discoveries/two-numbers.md) we took two numbers from the second sound, as @Tenischev had proposed:

1. **What comes back.** How much of the click does the ground send back?
2. **The stretch.** How much longer does the ground make the click?

In the Gulf of Mexico recordings of one place were more alike than recordings of different places, for both numbers. **Two things stayed open:**

- **Is it the place or the recorder?** The two places that stood out had shared a recorder, and with the recorder as the unit nothing was shown.
- **Do the numbers say anything about the ground?** No place there is known as anything but mud.

The Pacific islands of NOAA's network can answer both. They are old volcanoes, with rock, rubble and patches of sediment. At most of them recorders stood at the same spot one after the other, for up to 11 years. And nine hydrophones stood at two or three of the places. Ships have passed over these spots with a sonar that measures how strongly the ground answers.

**So we ask: 1. Does a place give the same numbers when another hydrophone listens? 2. Does more of a whale's click come back where a ship's sonar hears a stronger ground?**

If both hold, a ship's map could tell in advance what the ground does to the sound at a new microphone. No whale behavior is forecast here.

## How the two numbers are measured

With the programs of T-3821, unchanged ([two_numbers.py](../two-numbers/two_numbers.py), [the method in words](../two-numbers/plan.md#how-the-two-numbers-are-measured)). In short: the clicks of one whale are found by their echo off the sea surface. The echo off the ground is followed through its minutes. The minutes are laid over each other at the first return. *What comes back* is the energy from .2 ms before the first return to 2.2 ms after it, in decibels of the click's own. *The stretch* is the share of it that comes later than .15 ms after the first return.

**What is different here.** All of it was set on known sound, before the new recordings were opened:

- **The recordings** hold 200,000 samples a second. Each is 30 pieces of 75 s put together, and most recorders rested between some of them. The sound shows no gap, only the head of the file knows. [read_islands.py](read_islands.py) never reads across a rest and uses the true times. [islands.py](islands.py) sets the older programs to these recorders.
- **The height of the hydrophone** *([changed before the count](#note-the-hydrophones-hang-at-145-m))*. NOAA lists 10 m everywhere. The echoes say 14.5 m at Pearl and Hermes B (T-2959) and 12.5 m at Kona ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2959#issuecomment-8073887561)). It has a part in the angle only ([recorders.csv](recorders.csv)).
- **The depth of the water** has a part only in one rule: no whale swims faster than 4 m/s. NOAA's list is off by 230 to 480 m at three recorders, and by more than 100 m at three others. So we took the depth and the slope from soundings of ships within 250 m of the spot (where the ground lies, not how it answers). The known whales came out the same with both.
- **What stays with the whale** is taken off as in T-3821, with a table from the known whales of these recorders ([leftover.csv](leftover.csv)).

- **A whale needs three minutes in a row, not five** *([changed before the count](#note-two-minutes-of-a-whale-are-enough))*.

**Which whales count** ([who_counts.py](who_counts.py)). The choice is sharper than in T-3821, because we know its traps now:

| Limit | Why |
| --- | --- |
| Only minutes whose *first return* comes 6 ms after the click or later. In addition the echo that is followed, the strongest return, stands at 22 degrees or steeper, as in T-3821 | The whale's own second pulse comes 3 to 5 ms after the click. It stood in the window of 54 of 249 whales of T-3821. With a hydrophone at 10 m a first return at 6 ms is an angle of 27 degrees |
| Three such minutes or more. Their mean, each weighted by one over its noise squared | as in T-3821 |
| Noise of -30 dB of the click or less | It asks the noise alone and never the echo, so it cannot choose strong or weak echoes. It is wider than in T-3821 (-36 dB), because at rock the noise grows with the echo |
| At most 5 of 100 clicks cut off at the end of the recorder's scale | as in T-3821. A cut click makes its echo look strong |
| The delay of the echo off the surface moves by 3 of 100 or more, and no other line of echoes in the recording stands at a whole multiple of it | A ship's propeller keeps its beat and makes such lines |

Every whale stands in the table, also those that do not count, with the reason.

## What we saw on known sound

**102 recordings of [T-2959](../../theories/current/seabed-copy.md) from these recorders are known** ([known.csv](known.csv)). We read them again from beginning to end with the programs of this test. 23 of them hold 48 whales that count ([known_counted.csv](known_counted.csv), [known.txt](known.txt)):

| Place | Hydrophones | Recordings, whales | What comes back | The stretch | In plain words |
| --- | ---: | ---: | ---: | ---: | --- |
| Kona | 1 | 2, 5 | -7.8 dB | .59 | a sixth of the click, most of it late |
| Pearl and Hermes B, south | 1 | 8, 20 | -13.4 dB | .39 | a 22nd, less than half of it late |
| Saipan | 4 | 8, 16 | -13.7 to -15.9 dB | .16 to .62 | a 23rd to a 39th, for all four hydrophones |
| Pearl and Hermes A | 1 | 1, 2 | -22.3 dB | .87 | a 170th, from one recording |
| Wake, east | 1 | 4, 5 | -27.8 dB | .39 | a 600th |

**What we did with this sound before the rules were written, all of it exploratory:**

- **Limits.** For the first return none, 5, 6 and 6.5 ms, and whales whose second pulse stands outside of the window. For the noise -36, -33, -30, -27 and -24 dB, none, and *10 dB under the echo*. Of 63 whales the limit of 6 ms takes 10 away, that of -30 dB another 2, and 3 look like ships. With every limit Kona, Saipan and Pearl and Hermes B send back more than Pearl and Hermes A and Wake east. One whale at Wake west, 1 km from Wake east, sends back as much as those at Kona, but its first return comes before 6 ms, so it does not count.
- **The scatter in four parts** ([power.txt](power.txt)): what comes back scatters between places by 4.8 dB, between hydrophones of one place by 0, between recordings by 5.3 and between whales of one recording by 5.6. The stretch does not scatter between places at all (0), between recordings by .16, between whales by .25. **The split between places and hydrophones is weak:** it hangs on Saipan, the only place with more than one hydrophone. With a limit of 5 ms it turns round (0 dB for places, 3.9 for hydrophones).
- **An older reading of the same sound** with the reader of T-2959, 82 whales: Kona -9 dB, Pearl and Hermes B -14, Saipan -14.5, Pearl and Hermes A -18, Wake -24 to -26, Kauai -13.5 from a single whale.
- **Against the sonar.** After T-2959 we had looked at maps of the sonar's strength at four sites: at Kauai and Kona the spot is stronger than nine and eight tenths of the ground around it at like depth, at Pearl and Hermes A and B only than four and three tenths ([spot.csv](../seabed-copy/spot.csv)). Held against the known sound these four are in no order at all (rank correlation 0). The map of Pearl and Hermes comes from the same survey as the judge of rule 2.
- **How loud a recording must be.** Of the 45 with 60 or more loud clicks in the first look 16 hold a whale that counts, of the 40 with 20 to 59 seven, of the 17 with fewer none.

## The new sound

NOAA Pacific Islands Fisheries Science Center, Pacific Islands Passive Acoustic Network ([doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95)). **773 recordings, 239 GB, from 43 recorders with 31 hydrophones at 10 places** ([hours.csv](hours.csv), [hours.txt](hours.txt)).

1. **A first look for loud whales** ([first_look.py](first_look.py), [looked.csv.gz](looked.csv.gz)): 114,138 of the 219,565 recordings, four pieces of about 18 s each or one of about 9 s. It counts the clicks of 28 dB or more over the noise and nothing else. Files under 30 MB hold silence and are not read. No echo is measured in it.
2. **The choice** ([choose_hours.py](choose_hours.py)): five loud clicks or more in four pieces, or two in one. Made between the first and the last day of the recorder on the ground. Two days or more from every recording that we had opened at this place before. At each place every hydrophone gives up to 30, those with the most loud clicks first, each a day or more from the others. Where a place then has fewer than 60, its hydrophones give more in turn, until it has them or nothing is left.

**What we had done with sound of these recorders before.** 649 recordings at full quality, for [T-2959](../../theories/current/seabed-copy.md), [T-2975](../../discoveries/distil-echoes.md), [T-2994](../deep-callers/plan.md), [T-3086](../who-calls-next/plan.md), [T-3247](../../theories/failed/echo-tells-who.md) and [T-3250](../../discoveries/own-clicks.md). All of them and the two days around each are left out. In [T-2639](../../theories/current/pacific-fast-start.md) we had also read copies at 10,000 samples a second for calls and for echoes off the surface. No echo off the ground was measured in them, so these are not kept away from: 267 of the 773 recordings lie less than two days from one.

## Rule 1: the place, whichever hydrophone

**Unit: one hydrophone at one place,** the middle of its recordings, three or more. A recording is worth the middle of its whales. If a hydrophone stood at a place for several years, that is one unit. The angle is taken out first, by one curve for all whales (second degree in its sine, least squares), as in T-3821.

**The count** ([verdict.py](verdict.py)), at the places with two or more such hydrophones: the units are ranked by the number, and the sum of squares of the ranks between places is divided by that within them. Then the places are dealt out by lot among the units, 20,000 times. *Chance* is the share of lots that do as well.

**The answer is "both numbers", "one number" or "not shown".** Both: one chance is .025 or less, the other .05 or less. One: its chance is .025 or less. There is no other way to a yes. With fewer than ten such hydrophones or fewer than four such places it is **undecided.**

**Our own bet:** what comes back will hold, the stretch will not. On the known sound the places scatter in the first number and not at all in the second.

## Rule 2: the ship's sonar as the judge

**The judge.** A multibeam sonar sends a fan of sound across the ship's way and stores how strongly the ground answers in each beam. Rock and rubble answer strongly, soft mud weakly. [judge.csv](judge.csv) lists 20 files of two NOAA ships that passed over our places, both with sonars at 30 kHz: the Hi'ialakai (EM300, 2005 to 2007) and the Okeanos Explorer (EM302, 2016 and 2017). We chose the files by where the ships passed and at what angle. No strength was read for that. *([Three files were swapped before the count](#note-three-sonar-files-held-no-strength).)* The older ship passed Kona, Pearl and Hermes, Wake and Howland, the newer one Saipan, Samoa, Kauai and Howland.

[sonar.py](sonar.py) reads them:

1. Taken are beams that hit the ground within 250 m of a recorder of the place and are not marked as unusable.
2. A plane is laid through these soundings. The angle between a beam and the upright on this plane has to be 20 to 65 degrees.
3. By Lambert's law a rough ground answers with the square of the cosine of this angle. Many sonars take that off by themselves as they record. So we do not assume it, we measure it: the beams of a place in one file are put into steps of 5 degrees (10 beams or more, their middle), and one line in 20 log10(cos angle) is laid through all steps of a ship, each place in each file at a level of its own.
4. The strength of a place in one file is its level on this line at 45 degrees, from 50 beams or more. That of one ship is the middle of its files.
5. The two sonars are set to one scale at the places that both passed, Howland and Tinian (no sound of Tinian is in the test): the mean of the differences is taken off the newer ship. A place that both passed gets the mean of both.

Tried on made-up files over eight places, with Lambert's law left in and taken off: the program gives the strengths back within .7 dB.

**The order of work.** First every number of every whale goes online ([counted.csv](counted.csv)). Only then the sonar files are opened.

**Unit: one site,** the middle of its recordings, five or more, with the angle taken out as above. Places less than 3 km from each other are one site: Pearl and Hermes B north and south, Wake east and west. The strength of a site is the mean of its places.

**The count.** Rank correlation between the strength of the ground and what comes back. *Chance* is the share of all orders of the sites in which it is as high or higher. **Yes: .05 or less. Fewer than six sites: undecided.** With eight sites a yes needs a correlation of .64 or more.

**Our own bet: not shown.** The four sites that we can guess already are in no order. And the judge looks at another thing: the sonar sees patches of 10 to 30 m, in sound that goes back where it came from. The whale's echo comes from the ground within some 20 m of the microphone and goes forward. The spot of a recorder is known to 100 or 200 m only.

## Beside the rules, without a vote

1. **The recorder's own part.** How far apart are one hydrophone at two places, two hydrophones at one place, and two that share nothing?
2. Rule 1 with the recording as the unit, as in T-3821, and with every single recorder as a unit.
3. Do the known recordings foretell the order of the places in the new ones?
4. Every place left out once, and every two places.
5. The late energy alone (from .35 ms on), the first return alone, and the stretch against the sonar.
6. Noise and loudness taken out as well. The depth of the water and the slope of the ground against both numbers.
7. The whales of T-3821 and these side by side.

## What else could make places look alike or different

| Rival | What we do about it |
| --- | --- |
| The hydrophone | It is the unit. The same hydrophone at another place is the control |
| The kind of recorder and its anchor | They changed over the years at each place. The same types stood at several islands. If the anchor sent sound back, it would do so everywhere |
| The angle | taken out first |
| Noise and loudness | both taken out as well, and the count is repeated. The same window at 14.5 to 19 ms, where the ground of the spot no longer answers, is read as well |
| Few animals at one place | Hydrophones at one place listened in different years. Recordings are at least a day apart |
| Ships | left out by rule, and counted |
| A steep slope sends the echo elsewhere | Slopes are 0 to 25 degrees. The echo that is followed is the real one, wherever it comes from. The slope is held against both numbers |
| Stretched echoes are harder to follow | They are missed more often at every place (54 of 120 found against 101 of 120 sharp ones, T-3821). That makes places look more alike |
| One odd place | Each is left out once, and every two. If a yes hangs on them, the page says so |

## How sure, and when to stop

**How sure.** 400 made-up tests with the scatter of the known whales, for the recordings of this list ([power.txt](power.txt)):

| If in truth | a yes comes in |
| --- | ---: |
| the places lie as far apart as they seem (4.8 dB) | 74 of 100, rule 1 for what comes back |
| they lie half as far apart | 25 |
| all places are alike | 2 |
| all places are alike and the hydrophones differ | 3 |
| the sonar and the whales see the very same thing | 94 of 100, rule 2 |
| they agree by a correlation of .75 | 53 |
| they have nothing to do with each other | 5 |

About 24 hydrophones and 8 sites should have enough recordings. For the stretch no yes is to be expected, because on known sound the places do not differ in it. **So a "not shown" does not say that all places are alike, and rule 2 cannot say that the sonar is useless.** The scatter itself is known from 48 whales only.

**When to stop.** Every recording of the list is read once, all of it, and counted once *([486 were read a second time, before the count](#note-two-minutes-of-a-whale-are-enough))*. A file that cannot be read after three tries is named and left out, and so is a sonar file that is no longer there or holds no strength. No recording and no sonar file is added *([recordings were added before the count](#note-a-second-list-of-recordings-by-the-whales-own-echo))*. If a program fails and has to be mended, the page says what was changed and when. All whales and all numbers go on the page or beside it, whatever they say.

## Commands

    python3 first_look.py FILES.csv LOOKED.csv 30 [once]
    python3 choose_hours.py join looked.csv.gz LOOKED.csv [...]
    python3 choose_hours.py looked.csv.gz hours.csv > hours.txt
    python3 power.py known_counted.csv known.csv hours.csv > power.txt
    python3 read_islands.py hours.csv SETS 4
    python3 islands.py ../two-numbers/two_numbers.py whales.csv courses.csv SETS/*.pkl
    python3 islands.py ../two-numbers/two_numbers.py minutes minutes.csv SETS/*.pkl
    python3 islands.py ../two-numbers/beside.py beside.csv SETS/*.pkl
    python3 who_counts.py whales.csv minutes.csv beside.csv counted.csv
    python3 sonar.py judge.csv recorders.csv FOLDER > sonar_files.csv
    python3 sonar.py places sonar_files.csv > sonar.csv
    python3 verdict.py counted.csv sonar.csv > verdict.txt
    python3 beside_rules.py counted.csv known_counted.csv sonar.csv > beside_rules.txt

## Note: the hydrophones hang at 14.5 m

27 December 2026, 10:33 UTC. **Written while the new recordings were being read.** 79 of the 773 had been read by then. Of the new sound we knew only how many lines of clicks the program had followed in these, and no number of any echo.

NOAA lists a height of 10 m for every hydrophone. The echo of a whale right overhead then comes 13.3 ms after the click, and none can come later. In the known sound the program finds later ones if it may look for them: up to 19.3 ms, at seven recorders besides those of Pearl and Hermes B ([heights.txt](heights.txt), [heights.py](heights.py)). Where the height is set too low, the true echo of a steep whale is forbidden, and the program follows something else or nothing.

With 14.5 m, the height that T-2959 had found at Pearl and Hermes B, the ways of the 135 known whales collect the most of all heights, and at every place as much as with the best, to one point. **So every recorder gets 14.5 m** ([recorders.csv](recorders.csv)). An angle then means the same delay at every place: 22 degrees is 7.2 ms, and 6 ms is 18 degrees. Only the delay of the echo decided this, not how much comes back.

**The known whales with it** ([known.txt](known.txt)): 50 count, in 27 recordings, instead of 48 in 23.

| Place | Hydrophones | Recordings, whales | What comes back | The stretch |
| --- | ---: | ---: | ---: | ---: |
| Kona | 1 | 1, 3 | -9.3 dB | .91 |
| Pearl and Hermes B, south | 1 | 8, 20 | -13.4 dB | .39 |
| Saipan | 4 | 11, 17 | -15.9 to -25.5 dB | .15 to .58 |
| Pearl and Hermes A | 1 | 2, 3 | -24.4 dB | .89 |
| Wake, east | 1 | 5, 7 | -28.8 dB | .41 |

What comes back now scatters between places by 6.2 dB (4.8 before), between hydrophones of one place by 0, between recordings by 3.4, between whales by 6.0. The split no longer turns round with the limit on the first return. The stretch still does not scatter between places. **How sure** ([power.txt](power.txt)): rule 1 finds places as far apart as they seem in 93 of 100 tries, half as far apart in 58, alike in 3. Rule 2 says yes in 99 of 100 if sonar and whales see the very same thing, in 61 if they agree by .75, in 6 if they have nothing to do with each other.

**Nothing else is changed:** not the recordings, the limits, the rules, the judge or the order of work. The height has a part only in the last step of the reading, in which the way of the echo is looked for. That step is repeated for all recordings.

## Note: one control made narrower, one side program added

27 December 2026, 10:38 UTC, also before the count, with 121 of the 773 recordings read and no number of any echo known.

- **The control at 14.5 to 19 ms** was to be a window in which the ground can no longer answer. With a hydrophone at 14.5 m it can answer there, up to 19.3 ms. So [beside_rules.py](beside_rules.py) takes this control only from whales whose first return comes before 12 ms.
- **[more.py](more.py)** writes the lists for the page: every place with its range, the scatter in its parts, every recording far from its place. It has no vote.
- **Added 10:39 UTC (126 read):** [sonar.py](sonar.py) now writes the strength of the ground within 100 m and within 500 m of the recorder as well, because the spot of a recorder is known to 100 or 200 m only. They have no vote. Rule 2 takes 250 m, and there the program gives the same numbers as before on the made-up files. No sonar file has been opened.

## Note: a second list of recordings, by the whales' own echo

27 December 2026, 11:07 UTC, before the count, with 470 of the 773 recordings read. **This changes one sentence of the plan: "No recording and no sonar file is added." We add 170 recordings.** No sonar file is added.

**Why.** Only 64 of the 470 hold a line of clicks that the program could follow: 40 of 163 at Pearl and Hermes, 12 of 85 at Kauai, 4 of 52 at Howland, 8 of 170 at Kona. The first look counts the loud clicks of any animal, and at Hawaii most of them do not come from sperm whales. With so few whales the rules could end as "undecided" for want of recordings. **How many lines were followed at each recorder is all that we knew of the new sound when we decided this.** No strength, shape or delay of any echo off the ground had been looked at.

**The guide.** For [T-2639](../../theories/current/pacific-fast-start.md) we had read copies of this network's sound with 10,000 samples a second. In two fixed minutes of every 37.5, if they held 25 clicks or more, that program tried for a line of echoes off the sea surface and gave it a score ([the rule in words](../pacific-fast-start/plan.md), "Echo" and "Line"). Sperm whales make such lines, dolphins hardly.

**The rule** ([second_look.py](second_look.py)). Its limits were set on the known recordings:

1. All minutes with a score of 6 or more and the echo 200 ms or more after the click: 1,734 minutes in 1,594 recordings of 36 of our recorders ([seen.csv](seen.csv)). A long delay means a whale that is deep and not far away.
2. Out are the recordings of the first list, those from before the first or after the last day on the ground, and those less than two days from any that we had opened at this place at full quality before. Two recorders are not used, Kauai 01 and Pearl and Hermes A 05: their sound drops out again and again, and the edges look like clicks ([T-3086](../who-calls-next/plan.md)). In the first list they stay. This leaves 1,025 minutes in 954 recordings.
3. Of each such minute we read the 30 s in its middle at full quality and count the clicks of 28 dB or more over the noise, as in the first look ([second_looked.csv](second_looked.csv)). Five minutes run into a rest of the recorder and are not read. No echo is measured.
4. A recording can be chosen if one of its minutes has five such clicks or more. Each hydrophone at each place gives up to 20, those with the most loud clicks first, each a day or more from the others.

Of the 102 known recordings this rule takes 53. The program follows a line in 35 of them, and 18 hold a whale that counts. In the eight known ones with fewer loud clicks in that minute it follows none.

**What it gives: 170 recordings, 51 GB, from 28 recorders with 22 hydrophones at 9 places** ([second_hours.csv](second_hours.csv), [second_hours.txt](second_hours.txt)). Saipan 41, Kona 37, Pearl and Hermes B north 24 and south 12, Howland 20, Wake east 18 and west 4, Kauai 9, Pearl and Hermes A 5. Samoa has none, because T-2639 did not read it that way.

**How the two lists are counted.** The second list is read by the same program, once, all of it *([later both were read again](#note-two-minutes-of-a-whale-are-enough))*. Then both are counted as one, with the same limits, rules and judge, and in the same order of work. 82 of the 170 lie less than a day from a recording of the first list by the same hydrophone. If both hold a whale that counts, the one of the second list is left out (`second_look.py join`). **The first list alone is counted beside it, and the page says where the two differ.** There is no third list.

**Also added, all without a vote:**

- [depths.py](depths.py), [depths.txt](depths.txt): how the depth and the slope at each recorder were taken from the soundings of ships.
- [laid_in_here.py](laid_in_here.py): echoes of known strength laid into the clicks of island whales. What does the program give back?
- [recordings.py](recordings.py) and [more.py](more.py) take both lists.

**A small fault of the first look:** where a piece ends in the middle of a FLAC frame, the decoder can leave noise in the last part, and it was counted as loud clicks. We checked every eighth recording of the first list, 97 in all. One had got into the list that way. It costs a reading and changes no number.

    python3 second_look.py seen.csv second_looked.csv 3
    python3 second_look.py choose second_looked.csv second_hours.csv > second_hours.txt
    python3 read_islands.py second_hours.csv SETS 4
    python3 who_counts.py whales.csv minutes.csv beside.csv all.csv
    python3 second_look.py join all.csv second_hours.csv counted.csv counted_first.csv
    python3 verdict.py counted.csv sonar.csv > verdict.txt
    python3 verdict.py counted_first.csv sonar.csv > verdict_first.txt

## Note: three sonar files held no strength

27 December 2026, 11:17 UTC, before the count, with 625 of the 773 recordings read and no sonar file opened.

The archive keeps a summary beside each sonar file (`.inf`, public bucket `noaa-dcdb-bathymetry-pds`). It counts the beams that hold a depth and those that hold a strength. We should have looked there before. **The three files of the Okeanos Explorer from 2016 (EX1605L1 and EX1605L3) hold no strength at all.** Saipan would have been without a judge. We read only these counts, no strength.

**So these three are swapped for the raw files of the same passes,** which hold a strength for every beam ([judge.csv](judge.csv)). Ship, sonar, passes and places are the same, and it stays at 20 files. [sonar.py](sonar.py) can read raw files now.

**One thing follows for step 5 of the judge.** We do not know whether the strengths in the raw files of 2016 and those in the processed files of 2017 were treated alike. So they count as two sonars. Each has its own line for the angle, and each is set to the scale of the Hi'ialakai at the one place that both passed, 2016 at Tinian and 2017 at Howland. Before, both had one scale from the mean of these two places.

Tried on made-up files of both kinds, over eight places: the strengths come back within .8 dB. The reader was also tried on two real files from elsewhere, a raw one off Seattle from the test files of [Kluster](https://github.com/noaa-ocs-hydrography/kluster) and a processed one of the Okeanos Explorer near Kwajalein from those of [gsfpy](https://github.com/UKHO/gsfpy). Positions and depths make sense. Neither has a part in the test.

Nothing else is changed in rule 2.

## Note: two more controls

27 December 2026, 11:30 UTC, before the count. The first list is read, 773 recordings, every checksum as the archive gives it. The second is being read.

- **[beside_rules.py](beside_rules.py) takes two more things out in part 6:** the delay of the whale's own second pulse, which grows with its size, and the delay of its echo off the sea surface, which grows with its depth. If bigger or deeper whales visited some places more often, the numbers could differ for that reason. No vote.
- [read_islands.py](read_islands.py) can keep the sound around each click, for [laid_in_here.py](laid_in_here.py). Tried on two known recordings, all else that it writes stays the same.
- [judge.csv](judge.csv) says for every sonar file how many beams hold a depth and how many a strength, as the archive counts them.

## Note: two minutes of a whale are enough

27 December 2026, 11:52 UTC, before the count. Both lists had been read, 943 recordings, every checksum as the archive gives it. **This changes the reader: a whale now needs three minutes in a row instead of five.** The minutes lie half over each other, so that is two minutes of its clicks instead of three. Recordings, limits, rules and judge stay as they are.

**Where the five came from.** They stand in a program of T-2959 ([whales.py](../seabed-copy/whales.py), "least minutes of a whale"). Nobody had tested them, and this plan did not even name them.

**What we knew when we changed it.** We ran [who_counts.py](who_counts.py) over both lists and printed how many whales count, at which hydrophone, and why the others do not. The same program writes the strength and the shape of the echoes into a table. We did not look into it. No sonar file was opened. 131 whales count, in 82 recordings, and both rules would have ended as "undecided":

| | needed | with five minutes |
| --- | --- | --- |
| Rule 1: hydrophones with three recordings or more, at places with two or more of them | 10 at 4 places | 10 at 3 places |
| Rule 2: sites with five recordings or more | 6 | 4: Pearl and Hermes B 45, Saipan 15, Pearl and Hermes A 7, Kona 6. Too few: Kauai 4, Wake 4, Samoa 1, Howland 0 |

**The test, on known sound only** ([short_whales.py](short_whales.py)):

1. **The Gulf, T-3821** ([short_gulf.txt](short_gulf.txt)). We cut the longer whales into stretches and followed each stretch anew, as if nothing else of the whale were known. If it passes, its numbers stand beside those of the rest of the same whale, minutes that share no sound with it. A stretch of three passes less often, for the echo must show in every minute. When it passes, it tells the same.

| Minutes in a row | Stretches of whales with a way: pass | Stretches of whales without a way: pass | What comes back: size of the difference, middle | The stretch |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 347 of 1,076 | 8 of 175 | 1.6 dB (86 stretches) | .11 |
| 4 | 442 of 664 | 10 of 90 | 1.4 dB (95) | .11 |
| 5 | 347 of 418 | 20 of 50 | 1.4 dB (67) | .10 |

2. **The 102 known recordings of the islands, read again** ([known_three.csv](known_three.csv), [short_places.txt](short_places.txt)). 109 whales count instead of 50, in 44 recordings instead of 27. Where a recording holds both, the 33 short ones lie closer to the longer ones (middle size of the difference 2.8 dB) than these lie to each other (38 whales, 4.6 dB). All 56 longer whales come out as before. With the short stretches of the known island whales alone ([short_islands.txt](short_islands.txt)) there are too few to say more.

**What to keep in mind.** A short whale passes only if its echo shows in every minute, so weak echoes are lost more often. The short ones are 3.3 dB stronger than the longer whales of other recordings at their place. This should draw places with weak and strong echoes together, not apart. Short whales also fall out more often as "like a ship" (13 of 76, longer ones 3 of 56), because the echo off the surface moves less in two minutes.

**How it is counted.** The 486 recordings with three such minutes or more are read again, whole. The other 457 cannot hold a whale of three minutes and are taken over as they are. **The count with five minutes stands beside it on the page, with its own tables, and so does the first list alone.** The known whales in [beside_rules.py](beside_rules.py) are those of known_three.csv, read in the same way. The reader and the limits are not changed again.

    python3 short_whales.py gulf GULF_SETS/*.pkl > short_gulf.txt
    python3 short_whales.py islands KNOWN_SETS/*.pkl > short_islands.txt
    python3 read_islands.py known.csv KNOWN_THREE 4
    python3 short_whales.py places known_three.csv KNOWN_THREE/*.pkl > short_places.txt
    python3 beside_rules.py counted.csv known_three.csv sonar.csv > beside_rules.txt
