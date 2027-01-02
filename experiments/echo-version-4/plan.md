# Plan: version 4 of the echo tools against version 3, on new recordings of two regions

28 December 2026, 18:14 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before any of the new sound was opened by us

## The question

Our echo tools hear a single microphone. They find a whale by the line of echoes behind its clicks, take the echoes out, tell how far away the whale is, how rough the sea is and what the ground gives back. The tests of 27 December ([islands](../echo-steps/details.md), [US Atlantic](../one-against-four/details.md)) showed what they lack: they were made for loud clicks. **Version 4 listens to every sound from 6 dB over the noise on. Is it better than version 3 on recordings that neither has met, and at what price?**

Old and new get the same recordings, the same sound and the same judges. Both are shown beside each other in every table, also where the new one is worse. All settings are locked in the programs of this folder. They are not changed once the reading has begun.

## What is new, and why

**The finder, [finder4.py](finder4.py).**

- Version 3 heard nothing under 18 dB. That limit had no reason (@Tenischev asked for one). Now every sound from 6 dB on takes part, and nothing is cut above that.
- Noise has many faint sounds, so a sound does not count fully. Two looks, independent of each other: in one a sound counts by its loudness (half at 14 dB), in the other by how rare such a loud sound is in the minutes around it (half at 8 a second).
- A whale is followed through the whole recording, not minute by minute.
- Pairs of sounds that stand at the same delay are counted beside the energy after the clicks. The second may be up to 14 dB louder than the first, because a whale can point its beam at the surface.
- Phases, loudest first (an idea of @Tenischev): what sure lines explain leaves the list, then the finder looks again, three times.
- Each line is judged by eleven signs of its own. [weights.json](weights.json) holds how much each counts. Limit: -1.8.
- The finder tests itself. It shakes the sounds of the recording by up to 20 ms and looks once more. If that leaves more than a fifth as many lines, and three or more, something other than echoes makes them, and it gives none. This came last, in the rehearsal: in one recording near Kona something that is no whale had given it 340 lines at delays around 200, 240 and 600 ms.

**The remover, [take_out4.py](take_out4.py).**

- A fault of version 3 is mended: echoes named by their neighbours were guarded, not pressed ([press_check.py](../one-against-four/press_check.py)).
- It uses the lines of version 1 and of version 4 together.
- Every sound is asked both ways: is it better backed as an echo of an earlier click, or as a click with its own echo?
- Faint clicks near an echo and clicks with an echo of their own are guarded while an echo is pressed. Echoes no longer guard each other.
- Then the faint echoes, 14 to 18 dB and 10 to 14 dB, are asked behind the loud clicks that are left.

**The distance.** The delay alone gives a distance only if the depth of the whale is assumed (430 m). That is where the error is. New: distance = 1.53 km x (the distance with the assumed depth, in km) ^ .48. The two numbers were learned on 2018 and 2019 at Blake, Savannah and Wilmington.

Nothing is new in the waves and in the two numbers of the ground, only the lines they get.

## Which recordings

[choose4.py](choose4.py) drew them from older tables and the archive's lists of files. The lists with MD5 are [atlantic.csv](atlantic.csv) and [islands.csv](islands.csv).

- **Atlantic, 205 recordings,** one of a day, from days that our echo tools have never read, drawn by lot among the recordings in which @lemonleks' tables ([whale-minutes](../whale-minutes)) have a whale in four minutes or more. 145 at places like those of the practice: Blake 55, Savannah 15, Wilmington 15, Hatteras 30, Virginia Canyons 30. **60 at places where our echo tools have never been: the Northeast Channel (2022, 2023, 2024) and the second site in the Gulf of Maine (2023), about 240 m deep.** In such shallow water echoes come soon, many of them before the 25 ms from which on our tools listen. So these places are shown by themselves and have no vote.
- **Islands, 187 recordings** at Kona, Ladd Seamount, Pearl and Hermes (three sites), Saipan and Wake (two sites), never opened by us at full quality, a day or more from every recording of the practice. As in T-4244 a line of echoes had been heard there in copies with 10,000 samples a second, or many loud clicks. That older look is a relative of version 3. So the choice, if anything, favours the old finder.
- Same recorders, other days: whales, sea and noise are new, the places at the islands and most in the Atlantic are not.

Practised was on 120 Atlantic recordings and 85 of the islands ([practice.csv](practice.csv)), and all settings come from there. About forty forms of the finder and ten of the remover were tried on that sound.

## The judges

- **Atlantic: four microphones** half a metre apart, as in T-4255 ([judge.py](../one-against-four/judge.py), built on @abarsegov's [lander.py](../adeon/lander.py) and @lemonleks' shapes of the recorders). They know for many clicks whether they came straight and when their echo followed, and of a line whether its later sounds stand above the clicks, or at least come from the same side (either is enough to back a line; the first alone is shown beside). Our tools hear the first microphone only and are told nothing.
- **Both regions: shaken sound.** Every sound is moved by up to 20 ms, the same way for both finders. No true echo is left, so every line is false.
- **Places 40 ms later** (31 ms for single sounds): where no echo should be. What a tool finds or takes there is chance.

## What must come out

Ranges hold 95 of 100 in 10,000 draws of days of a recorder. Percentages stand beside of how many.

| Step | The new version passes if |
| --- | --- |
| 1 find, Atlantic | it has a line in more minutes of known whales than the old one, less what each finds 40 ms later (whole range above 0), **and** four microphones back at least 60 of 100 of its lines that can be asked, **and** with its limit raised until as many of 100 lines are backed as of the old one, it still finds more minutes (whole range above 0) |
| 1 find, islands | at most 10 shaken lines for 100 lines, **and** more lines less shaken ones than the old one (whole range above 0). Beside: the old one with the same self-test |
| 2 take out, Atlantic | it takes more echoes of 18 dB or more off the list (whole range above 0), **and** loses at most 3 of 100 straight clicks of 18 dB or more, and surely not over 1 of 100 more than the old one (upper end) |
| 2 take out, islands | it takes more clicks of 18 dB or more at the lines of either finder off the list, less those at the lines 40 ms later (whole range above 0), **and** loses at most 3 of 100 clicks at neither place, and surely not over 1 of 100 more than the old one (upper end) |
| 3 distance | Blake, Savannah, Wilmington, new lines: the rank tie with four microphones lies above 0, **and** more whales within a factor of 1.5 than with the assumed depth, **and** more than if one always said 2.31 km (both whole ranges above 0) |
| 4 waves | in both regions a longer tail in higher waves with the new lines, chance .01 or less in 100,000 shuffles of the days of a recorder. Old lines beside |
| 5 ground | no vote. The two numbers keep the lines of version 1, because the new ones made them no steadier in practice. Shown beside |

**Each step has its own verdict. No step is dropped, and none makes up for another.** "Old" is version 3 of finder and remover, "first" is version 1 of the finder.

Shown without a vote: the same for faint clicks (middle under 21 dB) and for several whales at once; echoes and straight clicks of 14 to 18, 10 to 14 and 8 to 10 dB; sounds that the judge does not know; strange clicks laid into the places of echoes and anywhere, loud and faint; the tie of the waves with the noise taken out; every place by itself.

What the measures cannot say: a minute of a known whale is a minute that four microphones followed, so whales that they missed are in no table. The judge gets help from us nowhere, but in step 3 a line belongs to a whale if it lies within 4 ms of its delay, so the rank tie shows that a delay tells distance, not that one microphone knows which whale it hears.

## What we saw on known sound

The programs were rehearsed on 60 Atlantic recordings and 38 of the islands, drawn by lot from the practice. The weights had been taught on many of these, so the numbers are kinder than the test will be. They are named here so that nobody has to guess what we expected.

- **Find, Atlantic (826 minutes of known whales):** old 42.7 of 100, new 54.8. Lines backed: old 73.6 of 100, new 67.9. **So the new one says yes more easily.** Made as reliable as the old one it finds 46.9, and the range of that gain, -3 to +16, holds zero. This part may well fail.
- **Find, islands:** shaken lines old 15.6 of 100, new 1.8. More lines by 32 of 100 (16 to 54).
- **Take out, Atlantic:** echoes of 18 dB or more gone, old 20.6 of 100, new 34.1. Straight clicks lost, old 1.3, new 1.6. The price: of echoes of 14 to 18 dB the new one takes fewer, 27 against 35 of 100, because it spares faint clicks.
- **Take out, islands (16 recordings):** without the machine at Howland, which is not in this test, 22.6 of 100 clicks at the lines gone with the old one, 28.3 with the new one. Whether that is enough for a whole range above 0 is open.
- **Distance (71 whales of 17 days):** within a factor of 1.5, learned 72 of 100, assumed depth 51, always 2.31 km 56.
- **Waves:** Atlantic +.80, chance .001 (18 days). At the islands nothing in these 38 recordings (-.05, 18 days), +.78 in the 66 pieces of the practice (35 days). Open.

The rules of this plan were changed in the rehearsal, never after it: the self-test of the finder, the second question to the four microphones, the comparison at the same reliability, and how a click counts as gone.

## Order

1. This plan, the programs, the lists: public before any new sound is opened. [run.sh](run.sh) holds every command.
2. The recordings are read once. Tables public, then the weather is fetched, then the count: [count4.py](count4.py), and once more [recount4.py](recount4.py), which shares no line with it.
3. A recording that cannot be read is named. None is put in its place.
4. If the reading stops half-way because of our machine, it goes on where it stopped with the same programs.
