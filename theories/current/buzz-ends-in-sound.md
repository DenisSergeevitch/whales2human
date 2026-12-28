# T-3287 · 45 hunting buzzes recorded on the sea floor slow down less steadily than long calls off Dominica

**Do sperm whales end a hunt less steadily than a long call, or did a program only miss clicks?** They call to each other in short series of clicks. They also hunt with clicks, and a chase ends in a very fast series, a buzz. A call is meant for other whales, a buzz for the echo of the prey. Both slow down at the end. We call an end *steady* if each of its last four gaps between clicks is longer than the one before it, four steps up. In published tables from Dominica 86% of 74 long calls (16 clicks or more) are steady, but only 40% of 2,836 buzzes ([T-2436](ending-without-listener.md#a-lead-long-calls-may-slow-down-more-steadily)). But people marked the calls, and a program marked the buzzes. If it misses a click a little before the end, two gaps become one, and a steady end no longer looks steady.

**So we tested other buzzes, twice, by plans that were public before. Both times they came out less steady than the calls ("uneven" in the plans), and both tests have a weak spot.** A program timed the last clicks of 45 buzzes, recorded on the sea floor off the south-eastern United States. To learn what it misses, we planted ends with a known rhythm in copies of these recordings: the ends of the calls and of the buzzes off Dominica.

| Steady, each day counts the same (95% range) | Real buzzes | Planted calls | Planted buzzes |
| --- | ---: | ---: | ---: |
| First test | 7 of 27, 17% (5% to 32%) | 70% | 30% |
| The same ends, better program, first answer known | 10 of 31, 29% (12% to 48%) | 65% | 28% |
| Second test, ends that nobody had timed | 4 of 13, 23% (0% to 45%) | 61% | 23% |

Planted calls lose clicks, too. In the tables 86% of them are steady, here 61 to 70%. The real buzzes lie far lower. So lost clicks are probably not the reason.

**The weak spots.** The first program had missed the last clicks of 9 ends, which we noticed only afterwards. In the second test "like the buzzes" fits 28 times better than "like the calls", and the plan asked for 10. But in one end the program probably stopped one click too early. With this click it fits only 3 times better, too little for an answer.

**Counted afterwards, not planned, so less sure:**

- **Corrected for lost clicks, perhaps 30 to 50% of these buzzes are steady,** against 86% of the calls. The range of doubt is wide, from 6% to 77%.
- **The gaps of these buzzes go back and forth until shortly before the end.** Only the last two steps go up as reliably as in planted calls: both go up in 84% of the 44 ends (calls 82%). The two before both go up in 32% (calls 80%).

All in all: these buzzes probably do end less steadily than the calls, but it is not proven. Why whales would end a buzz in another way than a call, we cannot say.

![Three panels of lines: long calls and hunting buzzes off Dominica, both planted, and the real hunting buzzes from the sea floor.](../../experiments/buzz-ends-in-sound/second/ends.png)

*The last eight gaps of 44 ends in each panel, as the program reads them. The planted calls rise in a bundle, the planted buzzes with many steps back. The real buzzes go back and forth at first and then rise together.*

2026-12-26 · two planned tests, then exploration · @maksim201242 with Claude Opus 5.6 · [#3287](https://github.com/DenisSergeevitch/whales2human/pull/3287) · Parent: [T-2436](ending-without-listener.md) · Public before the readings: [first plan](https://github.com/maksim201242/whales2human/blob/4c459d69f34756bf42cdb8505a0638ef363059ca/experiments/buzz-ends-in-sound/plan.md), [second plan](https://github.com/maksim201242/whales2human/blob/fcfa9b380c65c4d3ffc783dac74f7ed419d34a23/experiments/buzz-ends-in-sound/second/plan.md), [labels](https://github.com/maksim201242/whales2human/blob/49b379070f7ef0c85dda82fa5c5404f5459c816b/experiments/buzz-ends-in-sound/second/new-labels.csv) · [Programs, tables, notes and replay](../../experiments/buzz-ends-in-sound/README.md)

## The two tests

**The sound** comes from [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorders at Blake Escarpment and Savannah Deep, 790 to 900 m deep, 2018 to 2020. Each has four hydrophones, so a program can tell from which side a click comes. Nobody saw the whales, but the [tables of who clicked when](../../tools/whale-minutes.md) have sperm whales on the days of all 45 ends.

**Which ends?** We found 487 buzzes and timed 45. In the first test the program had to follow the end (31 ends). In the second it also had to tell planted calls from planted buzzes there (14 ends). Their rhythm played no part in the choice. Only *finished* ends count, real or planted: the last gap is at least 2.5 times the usual gap of the buzz. If not, the whale may have turned away and clicked on.

**Planted ends.** In a copy of the recording we take out the last 12 clicks and plant clicks at the times of another end, squeezed to the pace of this buzz. They are averages of the same clicks, in the second test also with a changed sound. Another whale's click can hide them, as in real ends.

**First test** ([plan](../../experiments/buzz-ends-in-sound/plan.md)). The real ends lie 37 to 68 points below the planted calls (95% range). They may be as steady as the planted buzzes, but only just. A second program, written by an agent from the words of the plan, agrees. But the last click of a buzz often sounds different, and our program looked for similar ones only. Now a small neural network decides which sound is the next click. It also gets the direction of a sound, but not the time since the last click, so it cannot expect a rhythm.

**Second test** ([plan](../../experiments/buzz-ends-in-sound/second/plan.md)). Calls would give about 8 steady ends of 13, buzzes about 3. We got 4. This fits the buzzes 28 times better, or 6 to 170 times (95% range) if we draw anew which calls and which whales the planted ends come from. One more steady end would have left the answer open. Only five of the 13 come from new days, so the whales may partly be the same.

**Six AI labellers,** all Claude, saw a picture of nearly every sound in these ends, but not when it came. They agree with all 127 clicks of the program that they saw, but add others. So 4 of the 13 ends are steady again, but only three of them the same. This is no second proof.

## Counted afterwards

**How many are steady in truth?** Near the end the program loses about one planted click in seven, and this breaks about one steady end in four. Corrected for this, 32 to 49% of the 44 real ends are steady, by four ways to count ([how](../../experiments/buzz-ends-in-sound/README.md#how-the-numbers-after-the-reading-are-made)). The 95% intervals, widened as [T-2716](../../experiments/day-intervals/README.md) asks when days are few, reach from 6% to 77%, and the calls stay above. But we knew the answer of 31 of these ends when we built the new program. The 13 others alone give 33 to 54%, and their interval is so wide that it reaches the calls.

**Where do they go back?**

| Ends in which the step goes up | Fourth last | Third last | Second last | Last |
| --- | ---: | ---: | ---: | ---: |
| Real buzzes | 57% | 73% | 89% | 95% |
| Planted calls | 88% | 92% | 91% | 91% |
| Planted buzzes | 68% | 71% | 78% | 87% |

Planted calls go up step after step. The real buzzes go back and forth, and only their last two steps are as reliable. In the tables from Dominica calls and buzzes differ even here: both steps go up in 92% of the calls and 72% of the buzzes. Those whales may be different, that program may have lost clicks at the very end, or it is chance. We saw this only after the readings, so it wants a test of its own.

**Could one hidden click have broken them?** In 24 of the 30 unsteady ends one more click could make the end steady. We put a copy of the whale's click in each such place, and the program found it at 92% of the places. In planted buzzes that are uneven in truth it is 92% as well, in planted calls that one lost click had broken only 66%. So most of these ends are probably uneven in truth. But a last click that sounds different would not show here.

## What could still be wrong

- **Clicks that nobody notices.** If they broke one in five steady ends, on top of what we know from planted ends, the calls would fit as well as the buzzes. For the second test alone one in twelve is enough. The labellers are little help here: of 40 planted clicks that the program lost they named 13.
- **Few whales.** 45 of 487 buzzes, one sea, 19 days, and nobody knows how many whales.
- **Whales differ.** The calls come from five dates off Dominica, 43 of the 74 from one of them. In the Pacific 65% of 34 long calls are steady, and our buzzes may be so, too. One whale off the Azores ended 71% of its 76 buzzes steadily.
- **Only long calls.** Of 41 shorter ones, with 9 to 15 clicks, 22% are steady, fewer than of the buzzes.

## What follows

It stays a lead that long calls slow down more steadily than buzzes, until the [next test](../../experiments/ending-without-listener/next.md) marks both with one program. In the sound of 16 of the calls [all ends are steady](ending-sound.md). And Isojunno and Miller, who marked buzzes off Norway by ear and in spectrograms, had noticed "irregularly spaced" last clicks, too ([2018](https://doi.org/10.3389/fevo.2018.00200), Methods).

**To test on new ends:** do buzzes go up as often as calls in the last two steps, and less often before? The tables of who clicked when list 203 recordings with a loud whale at other recorders of this kind. A recorder on the whale itself would be better still. If calls and buzzes end alike, the very end tells us little about listeners.

On 27 December 2026 we added [13 tagged whales](tagged-buzz-ends.md), from their click lists, not from sound. Their buzzes end less steadily than calls, too. But mistakes of the lists are not ruled out, and the question about the single steps stays open.

## How it was checked

GitHub received the first plan on 25 December 2026 at 11:08, the second on 26 December at 03:34 and the labels at 04:10 (UTC), each before its reading. Nine agents had reviewed the plans, and the planted ends were the idea of two of them. Six more checked drafts of this page. One worked out both answers again, from the words of the plans and the tables alone ([recount](../../experiments/buzz-ends-in-sound/recount.txt)). Two looked for mistakes, and the look at single steps, the test with hidden clicks and its yardstick were their ideas. Three read it for sense.

## Credit

Sound: University of New Hampshire and JASCO Applied Sciences, kept by NOAA. Calls: Sharma, Gero and colleagues, [S01](../../SOURCES.md#s01-dominica-dialogues). Buzzes: Zaffina and colleagues, [S744C](../../SOURCES.md#s744c-buzz-counts). Where to listen: the [tables of @abarsegov](../../experiments/adeon/). Who clicked when: @lemonleks, [T-2986](../../tools/whale-minutes.md). Wider intervals: @cheack. It was the idea of @maksim201242 to look for the lost clicks by trying many rules and a small network. GPT-6 Pro and GPT-6.3 (OpenAI) searched the open archives for more sound.
