# Plan: one microphone against four

27 December 2026, 22:00 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any of the new sound was opened by us

## The question

Our echo tools hear a single microphone. They find a whale by the line of echoes behind its clicks, take the echoes out, tell how far away the whale is and how rough the sea is. At [ten places of Pacific islands](../echo-steps/details.md) nobody could say of a single click whether it was an echo. We had to use stand-ins: time turned round, strange clicks laid in, swallowed tones.

On the slope of the US Atlantic each recorder has four microphones half a metre apart. Together they tell where every single click comes from. **So we let our tools hear the first microphone only, and ask the other three whether the tools are right, click by click.** All settings below are locked. They are not changed once the reading has begun.

Two programs are new since the islands, and this is their test on sound they have never met:

- **The finder looks twice** ([look_twice.py](../echo-steps/look_twice.py)). After the first look, clicks that stand where its lines say an echo has to be come off the list. Then it looks again.
- **Version 3 of the remover** ([remover3.py](remover3.py)). Version 1 failed its mark at the islands (71 of 100 lines gone, 80 asked). It did not listen to faint clicks, and it took loud echoes for clicks of another whale. Version 2 listens from 18 dB on. Version 3 asks the neighbours, too: if the clicks before and after have something at the same delay, to within half a thousandth of a second, more often than chance gives, it is an echo.

## The judge

[judge.py](judge.py), built on [adeon/lander.py](../adeon/lander.py) (@abarsegov) and the shapes and leans of the recorders in [whale-minutes](../whale-minutes/recorders.csv) (@lemonleks). Our tools are never told anything of it.

- **Each click.** The four microphones follow whales by their directions and know for many clicks whether they came *straight*, and when the echo off the surface followed. A click of our list within 2.5 ms of such an echo is an *echo*. All the others are *not known* and have no vote.
- **Each line.** An echo off the surface comes from the side of the whale and from higher up. A line is *true* if at its delay at least 8 pairs of sounds stand like that (within 6 degrees of the arc from the click to the point overhead, 3 degrees higher or more), three times as many as at eight wrong delays. With fewer than 8 pairs of any kind the line cannot be asked.

The judge is not perfect. @abarsegov found that for one track in five the echo does not come from where flat geometry puts it ([echo-check.md](../adeon/echo-check.md)). So the marks below are what a good tool reaches with this judge, not 100.

## What must come out

Ranges: 10,000 draws of days of a recorder, 95 of 100, because two recordings of a day can hold the same whales.

**1 Find.** A recording is *clean* with 5 lines or more, and turned round at most a fifth as many.

- With time turned round at most 10 lines for 100, upper end at most 15. The half of a recording counts if the other half has 3 lines or more and at most a fifth as many turned round
- In clean recordings at Blake, Savannah and Wilmington at least 60 of 100 lines are true, lower end at least 50. The same lines 100 ms later: at most 15

**2 Take out,** version 3, the first 375 s of each clean recording.

- At least 80 of 100 lines gone, lower end 70. With all cuts 40 ms too late at most 30
- Version 3 takes more echoes off the list of clicks than version 2 (lower end of the difference above 0), **and** at most 3 of 100 straight clicks are lost, upper end 5
- Strange clicks laid into the echoes stay: 95 of 100 loud ones (22 to 42 dB), 90 of 100 faint ones (18 to 22 dB)

**3 Distance.** From the delay alone, the whale taken to be 430 m deep (or .8 of the recorder's depth, if that is less), against the distance by four microphones. Each whale of a clean recording once, Blake, Savannah and Wilmington.

- Rank tie within a recorder: the whole range above 0. And the middle of one over four lies between 2/3 and 3/2

**4 Waves.** The tail of the echo as in [T-2891](../../discoveries/echo-and-waves.md), recordings with 5 tails or more, one value for each day.

- A longer tail in higher waves (ERA5), rank tie within a recorder, chance .01 or less in 100,000 shuffles of its days. Our earlier tests asked for the wind. The height did better in all of them and in the rehearsal, so it is asked now. The wind stands beside it

**5 Ground.** Cannot be read here, and we say so beforehand: the microphones stand 1 to 2 m above the ground, so its echo falls into the click itself. In 13,000 known clicks nothing moved with the angle as a ground's echo must.

**All four cleaned.** @Tenischev asked for this: echoes should be taken out at each microphone before one works out where a sound comes from. In every third recording the cuts found at the first microphone are made at all four, and the judge listens again.

- At least 95 of 100 straight clicks that are still heard come from the same direction as before (1 degree), and at least 90 of 100 are still heard

**Each step has its own verdict. No step is dropped, and none makes up for another.** Every place is shown by itself.


## What we saw on known sound

All settings and marks were chosen on 120 recordings of the first season, 2018 and 2019 ([known.csv](known.csv)). 92 of them were drawn by lot in the way the new ones are, 28 had been opened before that. The locked programs read them all once more ([known.txt](known.txt), tables in [known](known), second program [known_recount.txt](known_recount.txt)). 60 were clean, none at Jacksonville.

| Step | Rehearsal | Mark |
| --- | --- | --- |
| 1 False lines, time turned round | 34 for 1,188 = 2.9 of 100 (1.4 to 4.6) | 10, upper end 15 |
| 1 True lines, Blake, Savannah, Wilmington | 675 of 919 = 73.4 (66.2 to 81.0), 100 ms later 2.7 | 60, lower end 50; 15 |
| 2 Lines gone | 953 of 971 = 98.1 (96.9 to 99.3), cuts 40 ms late 15.4 | 80, lower end 70; 30 |
| 2 Echoes off the list of clicks | version 3: 22.6, version 2: 7.4, version 1: 12.2 of 100. Version 3 less version 2: 15.2 (12.0 to 19.9) | above 0 |
| 2 Straight clicks lost | 490 of 44,257 = 1.1 (.7 to 1.6) | 3, upper end 5 |
| 2 Strange clicks in the echoes stay | loud 97.9, faint 92.3 | 95 and 90 |
| 3 One microphone against four | 149 whales, +.52 (+.34 to +.69), middle .92 | above 0; .67 to 1.5 |
| 4 Waves | height +.68, chance .00005, 35 days; wind +.56, chance .0006 | .01 |
| All four cleaned | 99.2 from the same direction, 97.5 still heard | 95 and 90 |

**What the tools cannot do, known beforehand:**

- One microphone finds a whale in 38 of 100 minutes in which four microphones know one. With seven whales or more at once it is 31.
- "A line is gone" does not mean that its echoes are. Of the echoes that the judge knows on the list of clicks, version 3 takes off 23 of 100, and 35 of those that belong to a line it found. At Blake, where many whales click at once, it is 15. This is reported whatever comes out.
- The distance is rough: half of the whales within a factor of 1.5.

**Forecast.** Draws from the known season with as many days as the new one has ([power_four.py](power_four.py), [power.txt](power.txt)): finding, distance and all four cleaned hold in 100 of 100 draws, taking out in 98 (the faint strange clicks are the least sure), the waves in 100, with half of the effect in 72. We expect all to hold. Jacksonville will give nothing, Charleston Bump and Virginia Canyons too little to speak for themselves.

**What was tried on the way.** Rules for lines: five ways to compare directions. Finders: loud and faint clicks heard apart, lower limits, taking found whales off and looking again. None found clearly more true lines. Neighbour rule: windows of .5 and 1.2 ms, limits of 1.3 to 4 times chance, one or three neighbours, in 53 clean recordings of this season and 62 of the islands. A lost straight click was weighed five times an echo left in. A second echo by way of the sea floor was looked for as a ruler: it is heard in few whales only.

## The new sound

Later seasons, October 2019 to December 2021, 305 recordings of nine minutes, 16,000 samples a second, four microphones ([hours.csv](hours.csv)), from ADEON and its successor AEON (NOAA archive, linked and not copied). [choose_four.py](choose_four.py) drew them by lot from the tables of @lemonleks (T-2986): four microphones had followed whales in four minutes or more, at most two recordings of a day.

| Place | Depth | Drawn | Days |
| --- | ---: | ---: | ---: |
| Blake Escarpment, BLE2019-705 | 868 m | 80 | 49 |
| Savannah Deep, SAV2019-679 | 790 m | 33 | 23 |
| Wilmington, WIL2019-532 | 460 m | 28 | 18 |
| Wilmington, WIL2020-371 | 460 m | 35 | 25 |
| Virginia Canyons, VAC2019-510 | 212 m | 40 | 36 |
| Cape Hatteras, HAT2019-378 | 291 m | 40 | 29 |
| Jacksonville, JAX2020-495 | 317 m | 40 | 24 |
| Charleston Bump, CHB2019-706 | 401 m | 9 | 6 |

**Not unknown sound.** Others in this project have read all of it with four microphones, and that is how we know where whales are. New is that a program with one microphone meets it. We have opened none of these files. Only their names, sizes and check sums were asked for.

The weather is fetched after the tables of the reading are public. Then the count is made, once, by two programs ([count_four.py](count_four.py), [recount_four.py](recount_four.py)). A recording that cannot be read is named and left out.

## What could fool us

- **The judge is no stranger to echoes.** It follows whales partly by the echoes that it finds. It calls a click an echo only where the four microphones hear it from above. If it errs, it errs on clicks of both kinds, and the 40 ms control errs with it.
- **Clicks that the judge does not know** are more than half of the list. How many of them vanish is reported, but nobody can say whether that is right.
- **The numbers of version 3 were chosen with this judge,** on the season before, at the same places. So a pass says "it holds at other times and with other recorders", not "it holds everywhere". The check at the islands stands beside it.
- **Crowds.** With ten whales at once some click stands at any delay. So all rules compare with wrong delays, and each place is shown alone.
