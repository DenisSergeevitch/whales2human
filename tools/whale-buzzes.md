# T-4066 · 807 buzz-like rows of clicks, flagged by two AI models, each to be heard

**When a sperm whale closes in on prey, its clicks run together into a buzz. This table has 807 sounds in which a program found a quick row of clicks, and in which two AI models, blind, both see the shape of a buzz for certain. They come from 16 recorders on the sea floor, from Florida to the Gulf of Maine, 2018 to 2024: [buzzes.csv](../experiments/whale-buzzes/buzzes.csv).** Each has its day and second, the side from which it comes, a link to the public recording, and both answers.

**No person has judged them by ear yet, and the two models are no independent witnesses:** they judged the same pictures of the clicks that the program had picked, by the same words ([what that shows, and what not](#how-sure-is-it)). **What else we asked does not agree,** by rules that were public before anybody looked at a result. Of two models that were given the sound itself one agrees with the table, just so, and the other speaks against it. At Blake Escarpment, where three in four of these rows lie, fewer than half have an even row of clicks in their sound, and for the rest a test with a second recorder stays open. So take a row for a place to listen, not for a hunt.

| Asked of the flagged rows | Blake Escarpment | The other places | What it was held against |
| --- | ---: | ---: | ---: |
| An even row of clicks stands in the sound, by arithmetic | 283 of 604, 47% | 159 of 174, 91% | 5%, by its definition |
| GPT-6.3 Astra, given the sound itself, hears a buzz there | 371 of 604, 61% | 132 of 174, 76% | 41 of 777 moments without a row, 5% |
| Gemini 4 Neon, given the sound itself, hears a buzz there | 215 of 604, 36% | 97 of 174, 56% | 115 of the same 777, 15% |
| Energy comes back as late as the echo of the whale that was followed | 211 of 482, 44% | 35 of 59, 59% | 28 of 393 moments of its usual clicks, 7% |
| A second recorder 281 m away has a longer common run of peaks than by chance | 10 of 24, 42% | was not near | 30 of 210 moments of usual clicks, 14% |
| Somebody who works with this sound hears a buzz | nobody yet | nobody yet | [you can say](https://lemonleks.github.io/whales2human/) |

*One row for each sound in the first three lines, and none that a test was set up with. What each can show and what not: [below](#what-else-was-asked).*

![Three spectrograms of half a minute, from Jordan Basin, Blake Escarpment and Savannah Deep. Single clicks stand as bright lines, then they melt into a patch of 15, 6 and 5 seconds whose bright bands move up and down, and after it the single lines come back.](../experiments/whale-buzzes/three-hunts.png)

*Three of them. The single lines are usual clicks, at Blake Escarpment of two whales. The patch is what is flagged.*

## Judge thirty by ear

**[Listen in the browser](https://lemonleks.github.io/whales2human/), about ten minutes, nothing to install.** You hear 30 sounds, some that the two readers flag and some that they do not, and say in which you hear a buzz. At the end the page gives you a text to paste into a comment under [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066). Anybody can do it. Most of all we look for people who work with the sound of sperm whales. **The rule was written down before anybody listened.** Each set has 12 sounds that both models call a buzz, 8 that both call none and that are as loud before the question begins, 6 between and 4 without any row. It is counted once, on 28 February 2027, for each person the first set. Who has looked into the table before, or hears a buzz in more than one of the 4 without any row, does not count. If five or more people who work with this sound say buzz in more than half of the 12, and more often than in the 8, both with the whole 95% range, we call these rows likely buzzes. If they say "no buzz" in more than half of the 12, with the whole range, we say in the first line that people hear none. Else it is open. Please do not look into the table before you listen: it holds the answers of the models.

## Hear one

Put [hunt.py](../experiments/whale-buzzes/hunt.py) and [buzzes.csv](../experiments/whale-buzzes/buzzes.csv) into one folder. Then

```sh
pip install numpy soundfile matplotlib
python3 hunt.py BLE2018-384_20190208T062618Z_227.34_-52.1
```

It fetches the recording from NOAA's archive (this one 14 MB) and adds up its four hydrophones as the sound of this buzz reaches them. In the folder `heard` you find a picture and a sound file. One hydrophone alone shows fewer: of 128 rows that were clear to both readers with four, 54 were with one ([trial](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in/single.md)). In this recording three rows are flagged, in turn from the sides of two whales about 1.7 km apart. The names of the other two begin with the same recording, at 87 and 140 s.

## What it is good for

- **As a mark of what a whale may be doing, to about two seconds.** 746 of the 824 rows that both readers flag (734 sounds) come from the side of a whale that was followed by its usual clicks, 647 (635) of them with its number in [the tables of who clicked when](whale-minutes.md), and 539 (528) with its distance and depth. That goes by the side, it does not identify the animal. Two recorders put the beginning of the same sound 1 s apart (standard deviation), at most 2 s, and the way from one to the other makes 0.2 of it. So do not time an answer by it
- **To see what another program or person says of the same places.** The 1,398 other rows are no proven silence: in 405 both readers say no, in 992 one or both say perhaps, and in one they contradict each other. 24 of them are one of the 807 sounds in another beam
- **To know where to listen**

## What it is not good for

- **How often whales hunt, or where they hunt more.** Only recordings were read in which we follow whales, and faint buzzes are missed. With the whales made 3 dB fainter we count [55% as many at Blake Escarpment and 47% at Jordan Basin](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in-faint/fainter.md)
- **Proof of a buzz, of the species, or of a catch.** Dolphins buzz as well, and codas and echoes make quick clicks, too. For a sperm whale speaks that the row comes from the side of one that is followed by its usual clicks, and most of all that its loud ones come at a quarter of their pace or less meanwhile. So it is in 361 rows (358 sounds), called `firm`, and only there. Two recorders do not always agree on it: of ten sounds that both have, `firm` differs in four. And a buzz is an attempt, no catch

## Where they are

| | Rows | Both readers flag it | Firm | Dates of these |
| --- | ---: | ---: | ---: | ---: |
| Blake Escarpment, 868 m deep | 1,611 | **625** | 272 | 53 |
| Jordan Basin, Gulf of Maine, 224 m | 278 | **106** | 43 | 19 |
| Savannah Deep | 72 | 52 | 26 | 8 |
| Virginia Canyons | 69 | 20 | 12 | 13 |
| Cape Hatteras | 29 | 10 | 5 | 6 |
| Six other places | 163 | 11 | 3 | 9 |

*These are rows. The 824 that both flag are 807 sounds, because some were heard in two beams. They come from 16 recorders, 108 dates and 403 recordings, all 2,222 rows from 22 recorders, 198 dates and 801 recordings, whose sizes and checksums are in [recordings.csv](../experiments/whale-buzzes/recordings.csv).*

## How sure is it?

**What the two readers show is that they agree on a shape.** Both had the same words: a smooth band of gaps between 0.015 and 0.15 s that lasts a second or longer. That is much like what the program had looked for. They come from different makers and read in different orders, which takes out only a part of the errors that they share. So their agreement does not say how many rows are buzzes.

**How many are wrong nobody can say yet.** In moments at which the program had found nothing they flag 1 of 200, but those are easy. Harder are the rows that the same program finds in beams 40 degrees beside the whales, where none is followed: there both flag 26 of 240, or 20 of 197 different places, 10% (7 to 15). In three of these 20 over 90% of the clicks are those of a flagged row at a whale, so a part of them is real sound from the side. These are mixed controls, no rate of errors and no bound on it.

**No test has used the hard cases on purpose:** calls (codas) with short gaps, trains of echoes, buzzes of dolphins. Two lists of calls from the same recordings of Blake Escarpment ([T-3213](../theories/current/blake-calls.md), [T-3099](../theories/failed/coda-listeners.md)) overlap in time with 5 of the 625 flagged rows there, two of them from about the same side. But both lists ask for 5 to 14 clicks that stand alone, so they do not rule out calls with short gaps. 620 of the 625 rows have more than 14 clicks.

**A second recorder has half of these events too.** In autumn 2019 two lay [281 m apart](../discoveries/two-landers.md) at Blake Escarpment, and each was read on its own. In 8.4 hours both recorded and whales are followed at both, in 145 pieces, or 8.0 hours without the 5 s at each end of a piece. There one list has 24 flagged rows and the other 20. **10 match one to one within 3 s,** 7 of them within 1 s, once the clocks are put right. The usual clicks that both heard say by how much: 50 to 53 s, a little else in each two recordings. With the clocks shifted by 10, 20 and so on to 60 s more, in both directions, one pair matches in all twelve together. At 80% of the shifted times both still recorded, so chance gives 0.1. The ten lie on four dates, five of them on 30 October, four of these within 41 minutes and two from the same side. They are likely the same sounds, and then they stand twice in the table. **That shows that a sound was in the water, not that it was a buzz:** other quick clicks of the same animal would match as well. In three of the ten the echoes put the whale 436 to 705 m nearer for one recorder than for the other, more than the 281 m between them allow, and on 5 November a second row lies almost as near. Each list misses about half of what the other has.

**The neighbour also speaks for some rows that are only "perhaps".** In the same hours both lists together have 44 entries that both readers call a buzz, and for 22 of them the other list has a row of quick clicks within 3 s. Of 41 entries that are perhaps one it has such a row for 13, of 4 that both call none for none. By chance, with the clocks shifted by 10 to 60 s in steps of 5 s in both directions, it would be one of the 44 and one of the 41. A sound that both lists have counts in both. So the words of the readers go with events that two recorders hear, whatever these are. Looked at after everything else.

**In a picture of the sound itself the same readers are sure of fewer.** They had judged the list of clicks that our program picks out, by pace and loudness, and not the sound. So we drew 180 of the first 587 rows with a buzz again as plain spectrograms like those above, by lot and one from a recording, among 60 empty moments. Both are certain of a buzz in **128 of the 180** and in none of the empty ones. In 34 neither is certain, and in 8 of these both say that there is none ([trial](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in/single.md)). Expect the same with hunt.py: not every row of this table is plain to the ear or the eye.

**The readers** are GPT-6.3 Astra and Claude Fable 5.2, by [these words](../experiments/whale-buzzes/look.txt). Hidden among the rows were places where there should be no buzz, and in the last two lots rows that had been read before. All answers are in [readers.csv](../experiments/whale-buzzes/readers.csv). They ran as agents of omp on 27 December 2026, their effort left as omp sets it, and saw one picture sheet after the other. Hosted models change, so these answers can not be made again exactly. The sheets can, with the programs, keys and checksums [on our branch](https://github.com/lemonleks/whales2human/tree/399a7a1fdb/experiments/closing-in).

| Both flag it | [Gulf of Maine](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in/plan-look.md) | [South, with a neighbour](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in/plan-towards.md) | [All others](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in/plan-look-rest.md) | [Faint whales](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in-faint/plan.md) |
| --- | ---: | ---: | ---: | ---: |
| Rows that our rule finds | 113 of 353 | 225 of 386 | 249 of 598 | 237 of 885 |
| Moments of whales at which it finds nothing | 0 of 40 | 1 of 40 | 0 of 40 | 0 of 80 |
| Beams beside the whales, 40 degrees off | 4 of 60 | 9 of 60 | 8 of 60 | 5 of 60 |
| Read before, both certain then: again | | | 28 of 30 | 28 of 30 |
| Read before, neither certain then: now both | | | 1 of 30 | 3 of 30 |

*The one empty moment that both call a buzz lies at a row of another beam, 11 degrees to the side, that both call a buzz as well. The rows that were read before are the same 30 and 30 in both columns: 26 of the 30 that were a buzz were certain for both readers all three times. The 200 empty moments are 198 different ones, the 240 beams 197.*

*The heads link to the plans. `python3 experiments/whale-buzzes/check.py` counts the table, the readers, the two neighbours and the shares of what else was asked again, without the internet ([output](../experiments/whale-buzzes/check.txt)). The hours of the neighbours come from [whale-minutes](whale-minutes.md), so it needs the whole repository. What fainter whales lose is counted [on our branch](https://github.com/lemonleks/whales2human/blob/399a7a1fdb/experiments/closing-in-faint/fainter.md).*

## What else was asked

The rules, and their dated changes, were public before anybody looked at a result, and each was counted once. Rule, program and full output stand together behind each link. A row that a test was set up with does not count for it, and a row that it can not judge has no vote against it. All of them use the same recordings and the same choice of rows, so they can share errors and are no independent witnesses of each other either. The ranges are 95%, from draws of whole dates of a place, for the echo of a recorder.

- **Arithmetic, no model** ([rule and outcome](https://github.com/lemonleks/whales2human/blob/d9ed3fc749/experiments/whale-buzzes/ear-of-a-model/plan-even.md)). In windows of 0.4 s: how well do the clicks fall on themselves if they are moved by one step or two, and how badly if by half a step or one and a half, for the best step of 15 to 99 ms? A row is even if its best window does so better than that of 95% of the moments without a row, at the same seconds. Of the rows between it is 31%, of those that both readers call none 7%. At Blake it goes with how dense the clicks are: 16 of 100 rows with fewer than 12 clicks a second are even, 93 of 117 with 25 or more. Dolphins and machines are even as well, and a faint buzz or one whose pace changes may not be
- **Two models that were given the sound itself** ([rule and outcome](https://github.com/lemonleks/whales2human/blob/d9ed3fc749/experiments/whale-buzzes/ear-of-a-model/plan.md)) heard all 2,222 rows, and 806 moments without one on the same tracks (805 of them count and are in [controls.csv](../experiments/whale-buzzes/controls.csv)), each alone in 12 s, its place by lot. They were not told where to listen, how many have a buzz, or what the readers had said. "At the place" means over the row, with half a second more on both sides. An ear agrees with the table if it hears a buzz at the place in more than half of the flagged rows and more often than in the moments without one, and if it names the beginning, to 1 s, at least 25 points more often than for the marks of the other flagged rows. It speaks against the table if it says "no buzz" of more than half. All that with the whole range. 208 of the 778 rows run out of their 12 s
  - **GPT-6.3 Astra agrees, just so:** 65% (59 to 70) against 5%, and 30 points (25 to 34). It was reader one, too
  - **Gemini 4 Neon speaks against the table:** it says "no buzz" of 58% (51 to 63). It hears a buzz at the place in 40% of the flagged rows and in 39% of the rows between. But it also hears one in 115 of the 777 moments without a row, Astra in 41
  - **Agreement shows that a model finds the marked sound, not that it knows a buzz.** A rule that always says "buzz" and sees only how loud each quarter of a second is, not the order of the clicks in it, passes this test as well, if it has learned on the marks of other places
- **The echo off the surface** ([rule and outcome](https://github.com/lemonleks/whales2human/blob/d9ed3fc749/experiments/whale-buzzes/own-echo/plan.md)). Each click comes twice, straight and off the surface, and how much later hangs on where the whale is. In the flagged rows of Blake without an even row energy comes back at the delay of the whale that was followed in 92 of 251, 37% (29 to 45), in moments of its usual clicks in 12 of 177, 7% (3 to 11). Where both could be asked it is 66 and 12 of 177. **So it matches that delay more often in flagged rows. That does not say whose the quick clicks are:** in made-up sounds a few faint usual clicks among the quick clicks of another animal were enough. In 1,197 of 2,148 rows this can not be asked: 519 have no clear echo, in 316 it comes too soon, 268 have too few quick clicks and 94 too few usual ones
- **The second recorder at Blake** ([rule and outcome](https://github.com/lemonleks/whales2human/blob/d9ed3fc749/experiments/whale-buzzes/two-recorders/plan.md)), this time peak by peak and without any list: is there one delay at which both have a longer run of common peaks, in the first 8 s of a row, than at any of 22 to 28 shifts of the other? Of the flagged rows without an even row 5 of 19 pass (11 to 50%), of the moments of usual clicks 30 of 210 (8 to 26%). By the rule **it is not shown that these rows do better.** One of the five lies inside a row with which the test was set up, without it 4 of 18 pass. All 5 flagged rows with an even row pass, all from dates of the set-up, and 24 of the 44 between

**Together:** arithmetic and both ears speak for 197 of the 778 flagged sounds that count, and none of the three for 135. Of the 380 that both readers call none it is 3 and 258. **Whoever wants to begin with those for which most speaks finds 220 rows:** `both_say_buzz` yes, `more_even_than` 0.95 or more, `astra_hears` and `gemini_hears` buzz. These are the 197, 17 on which the question to the ears had been tried out, and 6 in other beams. 121 are from Blake Escarpment, 53 from Jordan Basin. We chose them after the counts, so that proves nothing.

## Columns

| | |
| --- | --- |
| `buzz` | its name: recorder, start of the recording, second, side of the beam. It will not change |
| `start_utc`, `second_in_recording`, `lasts_s`, `clicks` | when, for how long, how many clicks were heard |
| `db_over_noise` | middle level of its clicks in the sum of the four hydrophones |
| `side_deg`, `side_halves_deg` | from which side of the recorder it comes, and how far the two halves of its clicks disagree. Not degrees from north: for that see [whale-north.md](whale-north.md). It runs clockwise, but anticlockwise at `2022`, `2023` and `2024`, as in the tables of whales. At `AE22023-705` it is 90 less the `bearing` in those tables, because two hydrophones have changed places there and here that is put right |
| `whale` | the side of the whale that is nearest to it, the mean of the time for which it was followed. Only if the row comes from within 3 degrees of where this whale clicks in the 40 s before and after, and the next whale is at least 3 degrees farther off and twice as far. That is an association by the side, no identification. As a whale moves, `side_deg` can differ from this mean by more |
| `whale_number` | its number in `experiments/whale-minutes/whales`, same recorder and recording. Empty at the recorders inside the Gulf of Maine that these tables do not have |
| `same_whale_as` | if that whale is only the echo of another off the surface, or a second track of it: the side of the one it belongs to, whose number then stands in `whale_number` |
| `whale_distance_m`, `whale_depth_m` | of that whale, calculated from the echoes of its clicks, distance on the map. The middle of all the time for which it was followed, not measured at the row. Of the 647 flagged rows with a number 20 begin before or after that time, 5 of them by more than 45 s |
| `usual_clicks_stop` | whether its loud usual clicks come at a quarter of their pace or less in the row. Of the flagged rows 361 yes, 205 no, 258 empty, because it can not be told |
| `reader_one`, `reader_two` | B a buzz for certain, P perhaps, N none. One is GPT-6.3 Astra, two Claude Fable 5.2 |
| `both_say_buzz`, `firm` | both B, called flagged on this page. And the row comes from the side of a whale that was followed, whose loud usual clicks come at a quarter of their pace or less meanwhile |
| `late1_us` to `late4_us` | how much later the sound comes to each hydrophone, for hunt.py |
| `counts`, `set_up` | whether this row stands for its sound in the counts of evenness and of the ears. And the tests that were set up with it, for which it does not count: ears, echo, recorder |
| `more_even_than`, `click_every_ms` | the share of the moments without a row that are less even at the same seconds, 0 to 1, even from 0.95 on. And the step from click to click, if it is even |
| `delay_match` | whether energy comes back as late as the echo of the whale that was followed. It does not say whose the quick clicks are. Empty: it can not be asked here |
| `other_recorder` | whether the second recorder at Blake Escarpment has a longer common run of peaks than at the shifts. Empty: it was not on, or the row lies too near the end of a recording |
| `astra_hears`, `gemini_hears` | `buzz`: at the place of the row. `buzz elsewhere`: only at other seconds of its 12. `no buzz`. For these and for `more_even_than` four rows, none of them flagged, were cut with other delays than they have here, see the correction at the end of this page |
| `lot` | in which of the four readings it was read |
| `same_sound` | the name of the same sound in another beam. **Keep these and all rows of one date together** if you train or test a program, by the date in the name of the recording: 17 rows begin after midnight |

The moments that the ears, the echo and the second recorder were held against are in [controls.csv](../experiments/whale-buzzes/controls.csv), each with the row on whose track it lies.

## How it was made

1. **The whales.** In 2,062 recordings at 16 kHz with four hydrophones whales are followed by their usual clicks, as in [whale-minutes](whale-minutes.md): 25 dB or more over the noise in 735 of them, fainter in 1,327
2. **The beams.** The four hydrophones are added up towards each whale, from 45 s before to 45 s after it was followed, and in up to two beams 40 degrees aside where no whale is within 15, looked up every 30 s. In 4 to 7.6 kHz every peak counts that is 5 dB over the noise of its second and 8 ms from the next
3. **The clicks.** Of these, those with 7 dB or more in which the four hydrophones agree to 0.7 or more, where 1 is the same wave. An echo is left out: it comes after a usual click at the same distance, to 3 ms, as after three or more of the six usual clicks around
4. **The row.** By rhythm alone: no gap over 0.22 s, and somewhere in it twelve clicks whose middle gap is 0.15 s or less and seven in ten of whose gaps are like the one before (the natural logarithms differ by less than 0.3). Rows less than 2 s apart are one. If several beams hear it, the one in which it is loudest has it: a fainter one is left out if over 30% of its clicks lie within 2 ms of those of the louder
5. **Whose it is.** The side is measured anew from the clicks of the row itself. It goes to a followed whale if every second click and the others agree within 3 degrees, that whale is within 3 degrees, and the next one at least 3 degrees farther off and twice as far. `usual_clicks_stop`: loud is less than 8 dB under the middle one of its usual clicks from 12 to 1 s before. From 0.5 s after the beginning to 0.3 s before the end such peaks from within 6 degrees of the whale come at a quarter of that pace or less
6. **The readers** see how loud each click is and how long after the one before, from 12 s before to 10 s after, and say whether a buzz begins or goes on from 2 s before the mark to 3 s after

Programs, plans and what was counted with them: [closing-in](https://github.com/lemonleks/whales2human/tree/e9fdcf5cbf/experiments/closing-in) and [closing-in-faint](https://github.com/lemonleks/whales2human/tree/e9fdcf5cbf/experiments/closing-in-faint) on a branch of ours, with the correction below. Nobody here has checked these programs. The table itself was counted again by @siriusfreak ([#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066)), who also asked for most of what this page says about its limits.

*Corrected on 27 December 2026, 21:10 UTC: `BLE2018-384_20191102T204618Z_160.60_+139.9` had the distance and depth of another whale, and two rows of `20190826T080618Z` had those of one of two whales with the same rounded side. All three are empty now. These two and `BLE2019-705_20200626T195956Z_408.86_+173.0` had the delays of the other track, up to 63 millionths of a second off, and `AEON4JOB-929_20230623T132100Z_276.98_-140.1` by one. None of these five rows is flagged. The two models had heard the four with the old delays, and evenness was measured with them. Found by GPT-6.3 Astra, our adviser.*

The rule was made on buzzes that @maksim201242 had found for [T-3287](../theories/current/buzz-ends-in-sound.md), and whales are followed as @abarsegov showed. Sound: University of New Hampshire and JASCO, [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../SOURCES.md#s-aeon-aeon-recordings), kept by NOAA.

@lemonleks · [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) · by Claude Code (Claude Opus 5.6), 27 December 2026.
