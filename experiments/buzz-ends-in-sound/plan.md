# Plan · Do hunting buzzes end as unevenly in the sound as in the tables?

Written on 25 December 2026, before anybody read the rhythm of these ends. Claude Opus 5.6 for the contributor.

**The question.** Sperm whales call to each other in short series of clicks. They also end a chase with a fast series, a hunting buzz. Both slow down at the end. We call an end *steady* if each of its last four gaps between clicks is longer than the one before. In published tables 86% of the long calls off Dominica are steady (16 clicks or more), but only 40% of the hunting buzzes. So we have a lead: [long calls may slow down more steadily](../../theories/current/ending-without-listener.md#a-lead-long-calls-may-slow-down-more-steadily). But is it the whales or the counting? People marked the calls and a program marked the buzzes, and one lost click can break the steps. If a click two to five places before the last one is lost, only 4% of the calls stay steady. We have searched the sound of 16 of the calls, and [all of them end steadily](../../theories/current/ending-sound.md). This plan asks the same about buzzes.

**The idea: two rulers in the same sound.** One program reads the last clicks of 31 hunting buzzes recorded on the sea floor. It loses some clicks, because other whales click over them. So its count cannot be compared with the tables. Instead we plant ends whose rhythm we know into the same places: the ends of the calls, and the ends of the Dominica buzzes. The same program reads them all. If these whales end a buzz as they end a call, the real ends will look like the first ruler. If they end it as in the tables, the real ends will look like the second.

This is not the [next test](../ending-without-listener/next.md) we had asked for. That one needs new calls and new buzzes, 20 buzzes from each of five known whales, and we found no open sound of that kind. Here nobody knows which whale is which, so the day is the unit, and no new calls are counted.

## The sound

[ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorders on the sea floor off the south-eastern United States, at two places: Blake Escarpment (868 and 900 m deep) and Savannah Deep (790 and 814 m), November 2018 to August 2020. Each recorder has four hydrophones close together, so a click from another side can be told apart.

An agent's program ("the searcher") looked for fast series in 151 recordings: 60 clicks or more, with a median gap of 10 to 60 ms in the middle. Most of the recordings were chosen because [tables by @abarsegov](../adeon/) show a whale nearby. The rhythm of the ends played no part in the search, but their loudness did. Of 214 more recordings it heard only the beginning and passed them over as too quiet. It gave 143 series, listed in [series.csv](series.csv). Nine more are left out and will not be read, because the search took shape on their recordings or because their last gap or two had been seen.

Nobody saw the whales. They are sperm whales by their sound: before 30 of the 31 buzzes come at least 13 slow clicks from the same side, louder than the buzz.

## The program

[clicks.py](clicks.py) goes by the shape of a click and knows nothing about rhythm. It compares the sound of all four hydrophones at once.

1. In the middle third of a series it finds the most frequent shape.
2. From there it goes on, click by click. It takes the mean shape of the last five clicks and looks for the first moment that is alike enough and not more than 12 dB louder or weaker than these five. That is the next click.
3. How alike is enough? Each series sets its own limit: the likeness that nine in ten clicks of its middle reach, less 0.2. A likeness of 1 is the very same shape.
4. The series ends where 0.2785 s pass without a click, as in the buzz tables.

## Which ends can be read?

Four signs decide, and none of them looks at the rhythm of the end ([ends.py](ends.py)).

- **Middle.** The program follows the middle of the series. Its median gap there is that of the searcher, to 15%.
- **Silence.** No click of this shape comes within 1 s after the last one. Louder ones count too, clicks more than 12 dB weaker do not.
- **Agreement.** The searcher's last click is also one of ours. Ours may go on after it. The searcher goes by direction and loudness, and only roughly by shape.
- **Open.** We add a copy of the last click at one place after another between the last six clicks. At 80% of these places or more the program finds it. So few clicks could hide there.

One rule looks at planted ends only: a place is used if at least half of the ends planted there are silent, open and finished (see below).

**31 ends on 14 days can be read.** In 19 of them both programs stop at the same click. In 12 ours goes on.

## The two rulers

[rulers.py](rulers.py) cuts the last 12 clicks out of a buzz and adds them again at the times of another rhythm, squeezed or stretched to the pace of this buzz. The clicks are *added* to what sounds there. So a neighbour's click can hide them, as it can hide a real one. The first ruler is made of the ends of all 74 long calls (five dates). For the second we draw five buzz ends of each of the 20 Dominica whales at random, anew for every place, from the 2,836 buzzes with 60 clicks or more and 1 s of silence after them.

We plant in two ways, and both have to give the same reading. Either every click has the mean shape of the twelve. Or it has the mean shape of itself and the clicks beside it, so that the shape may change along the end. Every planted click is as loud as the one it replaces. A planted end counts only if it is silent and open, like the real ones.

| Read as steady | Ends of the calls | Ends of the Dominica buzzes |
| --- | ---: | ---: |
| Mean shape of the twelve | 71% | 30% |
| Shape of a click and its neighbours | 69% | 30% |
| In truth | 86% | 36% |

So the program misses some of the steady ends, because it loses a click there. It hardly ever takes an uneven end for a steady one (1 to 3%). A second program, written by another agent without sight of ours, planted and read its own ends at the same places and gets nearly the same: 69% and 67% for the calls, 31% and 32% for the buzzes.

Planted clicks are not easier to hear than real ones. Where the gaps in the middle of a buzz are even, a double gap shows a lost click: 2.6% of the real clicks are lost there, and of planted ones 4.1% and 3.8% ([middles.py](middles.py)).

## The score

**Finished ends only.** If a whale turns its head away, its buzz fades while it is still fast, and that looks like an end. In the tables the last gap is at least 2.5 times the pace in 71 of the 74 long calls and in 94.5% of the buzzes off Dominica. So we count only ends with such a last gap, real and planted alike.

**The share of steady ends** is taken for each day at a station, then averaged over the days. In the rulers the dates of the calls and the Dominica whales count equally as well. For the 95% intervals we draw days, dates and whales at random, with repeats, 10,000 times.

| Real minus the ruler of the calls | Real minus the ruler of the buzzes | Reading |
| --- | --- | --- |
| whole interval below 0 | interval holds 0 | **Uneven.** These buzzes end less steadily than the calls off Dominica. Clicks hidden under other sounds are not the reason. The lead stands. |
| interval holds 0 | whole interval above 0 | **Steady.** These buzzes end more steadily than those in the tables, and we see no difference from the calls. The lead gets no support here. |
| anything else | | **Open.** |

The reading is also open

- if the two ways of planting disagree,
- instead of "uneven", if fewer than three in four real ends are finished, because then many of them may be broken off,
- if the second program, with its own rulers, gives the opposite reading, or another yes or no for more than one end in ten. It was written from the words of an earlier version of this plan.

**Reported only, without any say in the reading:** all ends, unfinished ones too; uneven ends that one more click would make steady, at a place where our copy is not found; ends where both programs stop at the same click, and the others; the louder and the quieter half; the two stations; days up to three apart taken as one visit; the last gap in units of the pace, real and planted.

## Can the test tell?

We made up score sheets with a known truth. For each day we drew one date of the calls or one Dominica whale. Each end of that day then got one end planted there from that source.

| In truth | Steady | Uneven | Open |
| --- | ---: | ---: | ---: |
| all days like the calls | **90%** | 1% | 9% |
| three quarters of the days like the calls, the others like the Dominica buzzes | 74% | 11% | 16% |
| half and half | 38% | 38% | 24% |
| one quarter like the calls | 13% | 64% | 23% |
| all days like the Dominica buzzes | 1% | **87%** | 12% |
| the same, but only three whales behind the 14 days | 5% | 76% | 20% |

If one of the two pictures is right, the wrong one hardly ever comes out. If the truth lies in between, the test may say steady, uneven or open. So "steady" does not mean "just as steady as the calls". Silence and openness do not prefer one kind of end: 91% of the planted steady ends have both, and 91% of the uneven ones.

## What it would not show

- **Ends that are broken off.** If a whale turns away, or its last clicks change suddenly in shape or loudness, the program ends the series too early. Planted ends cannot show this, and the rule for finished ends catches it only in part. It would make real ends look less steady.
- **Whales in general.** One sea, and nobody knows how many whales. If only a few stand behind the 14 days, the intervals are too narrow.
- **Calls in general.** The first ruler comes from five dates off Dominica. In the Pacific 65% of 34 long calls are steady.
- **Why.** A listener is one reason to slow down steadily. Another way to stop is a second.

## What we had seen before

Counts, loudness, shapes and the four signs of the real ends, never a gap between the last clicks. The settings were chosen on series that are not scored and on planted ends.

This is the third version. In the first one the control could not fail: planted clicks were pasted over the sound, so nothing could hide them, and 99% of the ends were read correctly while one real click in ten was lost. Two agents who reviewed that plan found this independently, and the two rulers were their idea. Two others reviewed the second version. They found that the sign "open" compared a click with itself and that planted ends did not have to be open. All of them were Claude, and nothing had been scored. One script worked out in memory whether the real ends are steady and dropped the result without showing it.

## Replay

Python 3 with NumPy, curl and ffmpeg. Calls: `sperm-whale-dialogues.csv` ([S01](../../SOURCES.md#s01-dominica-dialogues)). Buzzes: a folder with `buzz_clicks.csv` and `buzz_events.csv` ([S744C](../../SOURCES.md#s744c-buzz-counts)).

```sh
python3 fetch.py PIECES                              # about 1.5 GB of public sound, keeps 330 MB
python3 ends.py PIECES                               # the four signs
python3 score.py rulers PIECES sperm-whale-dialogues.csv BUZZES
python3 score.py power
python3 middles.py PIECES
python3 score.py rehearse PIECES sperm-whale-dialogues.csv BUZZES calls      # the whole reading with planted ends in the place of real ones
python3 score.py read PIECES                         # the real ends
```

[checksums.txt](checksums.txt) holds the checksums of the programs and tables as they stood before the reading.

## Settings

- **Sound:** 16 kHz, four channels. Filter 2.5 to 7.8 kHz, zero phase, with the gain of a fourth-order Butterworth filter at both ends. Six times finer sampling, 96 kHz.
- **A click** is a window from 0.6 ms before to 0.9 ms after its place, over all four channels, not shifted against each other. A *shape* is a mean of such windows, each first brought to the same energy, and has the energy 1 itself. *Height:* the sum of window times shape. *Likeness:* the height divided by the root of the energy in the window. The 12 dB are heights, against the median of the last five.
- **Deaf time** after a click: half the median gap that series.csv gives, but 6 to 16 ms. Of the places that qualify within the deaf time after the first one, the highest is the click.
- **First shape:** the 400 windows of the middle third (by time) with the most energy, at least half a deaf time apart. About 40 of them are tried, at a likeness of 0.6 and heights within 12 dB. The one with most places is kept. Then four rounds: the mean of its places, likeness 0.7, within 12 dB of their median height.
- **Limit of likeness:** each click of the middle, from the fifth on, against the mean of up to five before it. The 10% point of these values less 0.2, but between 0.55 and 0.9.
- **Middle:** 12 clicks or more in the middle third, 12 or more after it.
- **Agreement:** to 12 ms. `end_s` in series.csv is the searcher's last click. Both times count from the start of the recording.
- **Open:** copies every 3 ms, outside the deaf time of every found click, at the median height of the last six clicks. The copied click is left out of the shape. Found means within 0.8 ms.
- **Rhythms:** the last 12 gaps. The pace of a call is the median of its first six gaps, or of the six after the larger of the first two if that one is at least 100 ms. The pace of a table buzz is the median gap of its middle third, by the number of clicks. The pace of our buzzes is the median gap of the clicks found in the middle third. A rhythm is left out if a gap would be under 1.2 times the deaf time or over 0.27 s.
- **Planting:** the holes run from 1 ms before a click to 8 ms after it, at most 0.8 of the gap and at least 1.6 ms. They are filled with sound from 0.02 to 0.9 s after the end. A planted click runs from 0.6 ms before to 4 ms after, at most half of the shortest new gap. The edges are faded over 0.15 to 0.3 ms. The clicks beside a click are taken from the twelve only. Reading starts at the click before the cut, with the limit of this series.
- **Averages:** first over the ends of a day for each date or whale, then over days and dates or whales alike. The rulers use the days on which a real end is finished. The same drawn days serve the real ends and the rulers.
- **Day:** the UTC date on which the recording starts.
