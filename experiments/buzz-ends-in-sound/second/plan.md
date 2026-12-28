# Second plan · The ends of 14 hunting buzzes that nobody has read

Written on 25 and 26 December 2026, before anybody read these ends. Claude Opus 5.6 for the contributor.

**The question.** Sperm whales call to each other in short series of clicks. They also end a chase with a fast series, a hunting buzz. Both slow down at the end. In published tables from Dominica 86% of the long calls slow down step by step, but only 40% of the buzzes. Is that the whales, or have the tables lost clicks of the buzzes? We ask this in the sound of [ADEON](../../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorders on the sea floor off the south-eastern United States.

**What the first test said.** By the [first plan](../plan.md) these buzzes end less steadily than the long calls off Dominica. Of 31 ends 27 were finished and 7 of these steady, 17% with days counted equally (95% interval 5% to 32%). Ends of the calls, planted into the same places, would give 69 to 71%, and ends of the Dominica buzzes 30%.

**Where it had a hole.** The last click of a buzz often sounds unlike the clicks before it, and our program went by likeness. In 9 of the 31 ends it had stopped one to three clicks early. We saw this only after the reading. The planted ends had not shown it, because their clicks never changed suddenly. Read again by a new program, which also hears the direction a click comes from, 10 of the 31 ends are steady. So for these ends the answer stays the same. But they are not blind any more.

**So we ask again, with ends that nobody has read.** They are few. We searched only recordings that are loud in their first seconds, and most of the ends we found lie in places where a program cannot tell the two kinds of ends apart.

## Words

- **Steady:** each of the last four gaps between clicks is longer than the one before.
- **Pace:** the median gap in the middle of a buzz. **Finished:** the last gap is at least 2.5 times the pace.
- **Place:** the spot in a recording where a real buzz ends. There we also plant ends whose rhythm we know.
- **Rulers:** the planted ends of the Dominica calls are one ruler, those of the Dominica buzzes the other. One program reads both rulers and the real ends.
- **Searcher:** the program that found the buzzes in the recordings, by direction and loudness. It is not published, its list is.

## The ends

They come from the two deep stations of the first test, Blake Escarpment and Savannah Deep.

- **112 series of the [first list](../series.csv).** The first program could not read their ends.
- **344 new series** ([series.csv](series.csv)). The archive holds 109,970 recordings of these stations with four channels and 16 kHz. We measured the first six seconds of 4,452 of them ([recordings.csv](recordings.csv)): the 2,079 in which the [tables by @abarsegov](../../adeon/) have a train of clicks, 1,974 more within six hours of these, and 399 drawn at random. In 310 the fifth loudest click stands 28 dB or more above the background, 291 of them from the tables, 19 near in time and none drawn at random. All 310 have now been searched from start to end, 227 of them for this plan.

We also searched 50 recordings from two shallower stations, Jacksonville and Wilmington, and found 90 series. We leave them out, because we cannot be sure that all of them are sperm whales. Nobody has read their ends.

**From these 456 series to 14 ends.** Three signs come first, and none of them looks at the rhythm of the end ([ends.py](ends.py)).

- **Middle.** The program follows the middle of the series, at the pace that the searcher gives.
- **Silence.** No click of this whale comes within 1 s after the last one, whatever its shape.
- **Agreement.** The searcher's last click is also one of ours. Ours may go on after it.

93 ends have all three. Then the planted ends decide in which places the two rulers can be told apart ([rulers.csv](rulers.csv), [foreign.csv](foreign.csv)). A planted end counts if it is silent and finished, like the real ones.

- Of the planted ends that count, the shares read as steady lie at least 25 points apart for the two rulers. This leaves 26.
- Of the planted ends that count, at least one in five is read exactly as planted, by its last six clicks. This must hold for both rulers.
- In no more than a quarter of all planted ends the program takes one and the same foreign sound for a click.

The last two rules came late, after we had seen the planted ends of all places, but no real end. In one place the program had read none of 555 planted ends as planted. It took the same foreign sound every time and still called 97% of the calls steady. Which places pass near a limit depends partly on the random numbers of the planting. So in every place where the rulers lie 20 points apart or more we planted three times, about 1,660 ends each.

**14 ends on 11 days are left.** Nine of them lie on six days with an end of the first test, and they may come from the same whales. Of the 15 old ends on these six days 7 are steady, of the other 16 only 3. N033 and A099 even end within a minute of an old end. The neighbours of N033 are steady (N029, N030, N034), those of A099 are not (A098, A100).

## The program

[reader.py](reader.py) goes from click to click as before, but now a small neural network decides which moment is the next click. For every candidate it gets 23 numbers ([scene.py](scene.py)): how alike the sound is to the last clicks, how well the four hydrophones add up for the direction of the whale, the angle between that direction and the one the sound comes from, how loud it is, and how much noise there is around. **It is not told how long ago the last click was, so it cannot expect a rhythm.** Reviewers planted the same gaps in growing and in shuffled order: both are read equally well.

The network learned in 106 series of the first list, from ends that we planted there and from real clicks, starting before the last twelve: 1.2 million moments, 167 thousand of them clicks of the whale, and 49 thousand of these are real ones ([learn.py](learn.py)). There are five networks, each without a fifth of the days. A recording is read by the one that has not heard its day, and a new day by the mean of all five.

**Can it be trusted with real clicks?** We checked this on the 31 ends that had been read.

- **The lost clicks.** It finds the last clicks in all of the 9 ends where the first program had stopped early.
- **Other eyes.** AI agents (Claude, like us) saw every sound of the last clicks that is not much weaker than the clicks of the whale, each as a picture of its own, in random order and without its time. Two agents judged each sound. They did not know of each other or of what the program had said. Of the 249 clicks that the program takes, both named 246 as clicks of the whale. Both also named 12 sounds that it does not take, all in four ends; four of these are pulses 4 to 5 ms before a click that it takes ([labels.csv](labels.csv), [eyes.py](eyes.py)). We had mixed in 14 planted ends to test the eyes: both named 111 of 118 planted clicks, and 2 of 255 other sounds.

  These eyes were not quite independent. All four agents asked an adviser, another AI model that sees their work, how to judge. Before that one of each pair had named 244 of the 249 and the other 247. And our sheets had a flaw: each began at the eighth click from the end, so most of them held exactly eight clicks of the whale, and the agents noticed.
- **Planted clicks are about as hard to hear as real ones.** In the even middle of these 31 buzzes a double gap shows a lost click. The program loses 3.4% of the real clicks there, and 3.4% and 4.5% of planted ones ([middles.py](middles.py)). Near the end the eyes found 8 more clicks of the whale beside the 249, so at least 3% are lost there. It may be more, because the eyes hardly see what the program loses: of 6 such planted clicks they named 1. We cannot measure how it is with last clicks that change suddenly.

## The two rulers

As in the first plan, we cut out the last 12 clicks of a buzz and add clicks at the times of another end: of the long calls off Dominica (71 of the 74, the other three do not fit the pace of these buzzes), or of the hunting buzzes there (40 ends, at most five of a whale). A neighbour's click can hide them, as it can hide a real one. New are planted ends whose last clicks change.

- **Own voice,** as before: every click has the mean shape of the twelve, or of itself and the clicks beside it.
- **Changed voice:** the last one to three clicks sound like another whale, or like this whale through a random filter, and are up to 8 dB louder or weaker. Or the voice changes step by step over the last four. All of them come from the direction of this whale.

| End | Day | Calls read as steady | Buzzes read as steady | Read exactly as planted |
| --- | --- | ---: | ---: | ---: |
| A050 | Blake Escarpment 2019-02-08 * | 52% | 22% | 39% |
| A076 | Blake Escarpment 2019-11-02 | 48% | 21% | 28% |
| A083 | Blake Escarpment 2020-06-07 | 51% | 25% | 29% |
| A099 | Blake Escarpment 2020-06-12 * | 69% | 19% | 25% |
| A118 | Savannah Deep 2018-11-30 * | 77% | 28% | 50% |
| B002 | Blake Escarpment 2018-11-25 * | 63% | 27% | 65% |
| B056 | Blake Escarpment 2019-06-16 | 72% | 25% | 42% |
| B139 | Blake Escarpment 2020-01-26 | 60% | 27% | 51% |
| B214 | Blake Escarpment 2020-07-03 | 62% | 22% | 60% |
| B356 | Savannah Deep 2019-07-31 * | 72% | 27% | 49% |
| B360 | Savannah Deep 2019-08-01 * | 42% | 13% | 21% |
| C033 | Savannah Deep 2018-11-30 * | 52% | 18% | 20% |
| C048 | Savannah Deep 2019-07-31 * | 80% | 32% | 67% |
| N033 | Blake Escarpment 2018-11-25 * | 86% | 37% | 92% |

All shares are of the planted ends that count. A star marks days with an end of the first test. In truth, counted in the same way, 86% of the planted calls are steady and 34% of the planted buzzes.

## The score

Only finished ends count, real and planted.

Say that in one place 70% of the planted calls are read as steady and 25% of the planted buzzes. If the real end there is steady, this speaks for the calls, 70 to 25. If it is not, it speaks for the buzzes, 75 to 30. We multiply these odds over all ends. The five ways of planting count equally, and so do the dates of the calls and the Dominica whales.

| Odds | Answer |
| --- | --- |
| 10 to 1 or more for the buzzes | **Uneven.** These ends fit the ends of the Dominica buzzes better than those of the calls, like the ends of the first test when they are read again. Lost last clicks are then not a likely reason for the first answer. |
| 10 to 1 or more for the calls | **Steady.** These ends fit the ends of the Dominica calls better than those of the buzzes. The ends of the first test, read by the same program, say the opposite. Then the two groups disagree, and we will say that we do not know why. |
| anything else | **Open.** |

If all 14 ends are finished, the call ends would give about 9 steady ones and the buzz ends about 3. Up to 3 steady ends always mean "uneven" and 4 nearly always, 6 and 7 nearly always "open", 8 mostly "steady" and 9 or more always. With 5 it depends on which ends they are.

The odds say which of the two possibilities fits better. They do not say how likely it is, or that it fits well. So we also give the number of steady ends that each one expects.

**The answer is open as well**

- if fewer than three in four ends are finished,
- if the eyes point the other way. New agents, two for each of three lots of sheets, label the sounds of these ends as described above, mixed with planted ones ([question.md](question.md), [sheets.txt](sheets.txt)). We put their yes and no in place of those of the program, and the odds must still speak for the same side. Ends for which they name fewer than six clicks are left out of their odds, and if that happens in more than a quarter of the finished ends, the answer is open, too. A slip of the eyes breaks a steady end and hardly ever makes one, so this check costs more right "steady" answers than right "uneven" ones. It guards against sounds that are not the whale's, and hardly against lost clicks.

**The order of the last steps.** This plan goes public. Then the sheets are drawn, and the agents label them. The sheets begin at a random click this time, and we ask the agents not to consult anybody. An agent that does so all the same, opens another file or does not finish is replaced once, before anybody compares its labels with anything. The labels go public. Only then the program reads the ends.

**Reported only:** the five ends on days without an end of the first test, and the nine on days with one. The five alone can hardly decide anything: they would name the right answer in about one of four cases. The places where at least half of the planted ends are read exactly as planted. The odds with own voice and with changed voice alone. Every single end that would change the answer if it had been read the other way. How many of the planted clicks the new eyes have named.

**What is different from the first plan.** There, days were counted equally and intervals decided. With so few ends the odds decide more often. A reviewer tried both on an earlier list of 12 ends: if one of the two possibilities was right, intervals left the answer open in 32 to 40% of cases, the odds in about 25%, and the odds named the wrong one less often. The sign "open", where a copy of the last click had to be found between the last clicks, is replaced by the planted ends themselves. The eyes take the part of the second program.

## Can the test tell?

We made up score sheets with a known truth, as in the first plan. For each day we drew one date of the calls or one Dominica whale, and each end of that day got one end planted there from that source.

| In truth | Steady | Uneven | Open |
| --- | ---: | ---: | ---: |
| all days like the calls | **74%** | 1% | 25% |
| three quarters of the days like the calls | 48% | 8% | 44% |
| half and half | 24% | 23% | 53% |
| one quarter like the calls | 8% | 47% | 44% |
| all days like the Dominica buzzes | 1% | **74%** | 24% |
| the same, but only three whales behind them | 2% | 73% | 26% |

So if one of the two possibilities is right, the test says so in about three of four cases and names the wrong one in one or two of a hundred. That holds if real ends are read as well as planted ones. If not, it leans:

| In truth | Steady | Uneven | Open |
| --- | ---: | ---: | ---: |
| like the calls, but one in five steady ends is lost in addition | 40% | 10% | 49% |
| like the calls, and every end is read without error | 95% | 0% | 5% |
| like the Dominica buzzes, and every end is read without error | 7% | 50% | 43% |

The eyes are not in these numbers. They can only turn an answer into "open".

## What it would not show

- **A truth in between.** The odds compare two possibilities only. If these whales end half of their buzzes like calls, the answer may be any of the three.
- **Whales in general.** One sea, few days, and nobody knows how many whales. The two ends of one day may come from one whale.
- **Calls in general.** The calls come from five dates off Dominica. In the Pacific only 65% of 34 long calls are steady. We have no long calls of the whales in this sound.
- **Why.** A listener is one reason to slow down steadily. Or the whales simply stop a buzz in another way.

## What we had seen before

Of these 14 ends: counts, loudness, the signs and what the planted ends show there, never a gap between the last clicks. The programs compute these gaps in memory, to test the signs and to plant the rulers, and show nothing. Once, when we rehearsed the last steps on old ends, a script failed and the sheets of twelve unread ends were drawn by mistake, in a temporary folder. Nobody opened them, and we deleted them at once. Since then the programs refuse unread ends unless they are told that the plan is public.

Of the 31 ends of the first test: everything. Read again by the new program, 10 of 31 are steady, 29% with days counted equally (95% interval 12% to 48%). Ends of the calls, planted into the same places, would give 64 to 65%, ends of the Dominica buzzes 28 to 29%. The odds are far above 10 to 1 for the buzzes. By the eyes 12 of 31 are steady. We expect "uneven" or "open".

Five agents reviewed two earlier versions of this plan, all of them Claude. The first three found that our planted clicks were blurred, because we had averaged clicks without laying them on top of each other. This had moved the rulers by up to 15 points. They found that one end had passed the last rule only by rounding, that a safeguard could never act, and that a sentence about the answer "steady" was already refuted by the ends of the first test. The other two found that words and program disagreed about the second rule, that the rules for the eyes had gaps, and that the list of ends hung on the random numbers. None of them has read an end of this plan. One told us that the planted ends of one place, A083, had made them guess something about its real clicks. They have not said what.

## Replay

Python 3.12 with NumPy 2.4, curl and ffmpeg, and Pillow for the sheets. Calls: `sperm-whale-dialogues.csv` ([S01](../../../SOURCES.md#s01-dominica-dialogues)). Buzzes: a folder with `buzz_clicks.csv` and `buzz_events.csv` ([S744C](../../../SOURCES.md#s744c-buzz-counts)).

```sh
python3 ../fetch.py FIRST                                                   # pieces of the first list, 1.5 GB of public sound
python3 fetch.py NEW                                                        # pieces of the new list, 3 GB
curl -sSo nets.json https://raw.githubusercontent.com/maksim201242/whales2human/9fb842db3e86c1ea1103e26f0d4833cba866e0a2/nets.json     # the five networks
python3 ends.py FIRST NEW                                                   # the three signs
python3 score.py rulers FIRST NEW sperm-whale-dialogues.csv BUZZES          # two hours on eight cores
python3 score.py power
python3 score.py again FIRST                                                # the ends of the first test
python3 middles.py FIRST                                                    # lost clicks in the middles
python3 eyes.py                                                             # what the first eyes said
python3 sheets.py FIRST NEW sperm-whale-dialogues.csv BUZZES OUT KEY sheets.txt public     # the pictures for the new eyes
python3 eyes.py join KEY/key.json ANSWERS LABELS.csv                        # their answers and the times of the sounds
python3 score.py read FIRST NEW LABELS.csv public                           # the real ends
```

The five networks lie [outside this folder](https://github.com/maksim201242/whales2human/blob/9fb842db3e86c1ea1103e26f0d4833cba866e0a2/nets.json), because the project keeps models out of its tree. [learn.py](learn.py) makes them anew, to the last digit with the same version of NumPy. [first_seconds.py](first_seconds.py) measures the first seconds of the recordings. In [labels.csv](labels.csv) `program` marks what the program takes now and `program_then` what it took when the first eyes looked. [checksums.txt](checksums.txt) holds the checksums of everything as it stood before the reading.

## Settings

- **Sound, windows, deaf time and first shape** as in the first plan ([clicks.py](../clicks.py)).
- **Direction:** the delays between the hydrophones come from the last eight clicks. The hydrophones stand on three arms of half a metre at right angles, so the angle between two sounds follows from their delays.
- **Candidates:** up to 40 of the highest moments among those that are at least a little alike (0.25), up to 40 that add up best for the direction of the whale, and up to 40 of the loudest, in the 0.2785 s after a click.
- **Next click:** the first moment to which the network gives 1 or more (a chance of 73%). If more such moments lie within the deaf time, the one with the highest value. Its place is the moment within 0.6 ms at which its shape is most like the last five clicks.
- **Network:** the 23 numbers and 11 more made from them, 64 and 32 units, twenty rounds of training. Changed clicks count three times and the silence after the end twice.
- **Planted clicks** are as loud as the ones they replace, less the noise that lies in the window. "Exactly as planted" means to 1.2 ms.
- **Shares of a place** are kept between 10% and 90%, also for the rule of 25 points, so that no single end weighs more than 9 to 1. For "exactly as planted" the worse of the two rulers counts.
- **Eyes:** a sound counts as a click if both agents name it, or one names it and the other is unsure. Of two such sounds within 9 ms the first counts. Which ends are finished is decided by the program alone.
- **Day:** the UTC date on which the recording starts.
