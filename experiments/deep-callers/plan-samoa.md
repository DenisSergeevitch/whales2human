# Plan · Round two: are deep callers on the move off American Samoa?

@Tenischev with Claude Code (Claude Opus 5.6) · 25 December 2026, 17:42 UTC · fixed before anyone looked at an echo, a way or a picture of a call from there

## Why a second round

The first round ([plan](plan.md)) left its questions undecided. The first one had 9 votes, too few for any verdict. Its eighth recorder, `amsam_a_01`, is dropped by rule 4: the second pass, every minute an hour before and after all calls, would need about 13,300 more stretches of four minutes. That is an hour and a half, and the limit is 18:00 UTC. But the first pass is through since 17:38. It looked into all 11,523 files and read 3,857 stretches, none failed. **It holds 2,202 calls in 259 encounters.** The seven recorders of the first round hold 1,770 in 57. So the first two questions get a second try on this sound alone.

## What was seen before this plan

- How many calls there are, and when: on 186 dates from 22 July 2023 to 7 May 2024. 327 are fast, in 70 encounters, and 1,875 slower. In 49 encounters there is one call, in 62 there are ten or more. The next call comes .6 to 2.5 s after the last one in 25 cases, 2.5 to 10 s after it in 83 and 10 to 60 s after it in 371.
- At 17:39 one line of a check of ours printed that in 762 of the calls the highest point after the clicks lies at 100 ms or later and rises by 2 dB or more. That is not an echo by rule D (5 dB, and 4 dB above the clutter). Which calls these are nobody has looked at.
- No picture, no way, no hunting whale and no listener was looked at.
- So few calls follow each other here that we doubt that all of them are calls. Pieces of the clicking of hunting whales can pass for one. The blind look has to say. We expect it to strike out more than the 16% of the first round.

**Our bet:** callers here do as the hunting whales around them. That is what the first round leaned to.

## What is counted

The calls of `amsam_a_01` in all stretches that `scan.py` read, all alike. Rules A to G stay as they are in [plan.md](plan.md). The recorder stands in 750 m of water, so a way counts as up or down from .2 ms/s on. Place, for the comparison with hunting whales, is American Samoa alone.

This is the second try for both questions. So the chance of a wrong yes or no is cut in half: p .0125 instead of .025, limits of 98.75% instead of 97.5%.

**Count one: are deep callers on the move?** Votes, whales at the same depth and p as in the first round: from each encounter one call with an echo at 100 ms or later and a way beyond doubt (rule G), by lot (smallest SHA-256 of the name), the next one by lot if the eye does not take it for a call, up to the fifth.

| Verdict | Condition |
| --- | --- |
| **On the move there** | p ≤ .0125 and at least 2/3 of the votes on the move, second program p ≤ .025 and at least 2/3 |
| **More often than other whales, but not most of them** | p ≤ .0125 and the upper 98.75% limit (Clopper–Pearson) of the share on the move below 2/3, second program p ≤ .025 |
| **Not so there** | p above .0125 and that limit below 2/3 |
| **Undecided** | anything else, or fewer than 12 votes |

**Count two: does a fast call mark the way down?** Readable calls with an echo and a known way (rules D and E), at most two of each kind from an encounter, by lot, struck out if the eye does not take them for a call. Limits from 10,000 drawings of whole encounters. *No tie* if at least 10 encounters have such a fast caller, the upper 98.75% limit of the share of fast ones going down is below 2/3 and the lower 5% limit of the difference (fast less slower) is not above 0. *A tie* if that share is 2/3 or more and the lower 2.5% limit of the difference is above 0. Else *open*. The other half of the old second count, votes among all calls whether they have an echo or not, is left out. It could notice only 23% of the dives. So this verdict speaks of callers with a readable echo and a known way, and of no others.

**No third count.** Whether whales leave the surface after a call needs every minute around the calls. It gets a plan of its own.

## The blind look

Three kinds of pictures in one deck, in an order drawn by lot, without number, delay, way or kind: the first call by lot of each encounter for count one, the calls of count two, and a quarter as many readable calls without an echo. Then a second deck with the next ones by lot for those that were struck out, and so on. The agent writes "call" or "not": a group that stands by itself, not a piece of a train or clicks of several whales. Evenly spaced clicks that go on before or after the marked ones are a piece of a train, so "not". The words go online before the counts. We print how many are struck out in each kind of picture. If more than half of the deep callers are struck out, the page says that the finder does not work there, whatever the counts say.

## Second program

[recount_second.py](../gulf-fast-start/recount_second.py) reads every call again from the archive, [recount_move.py](recount_move.py) counts the first question from its table, both unchanged. From the first program they take the list of calls, the words of the look and the hunting whales.

## What could this round detect?

If 84% of callers are on the move and 40% of the others, as in the Gulf, the first verdict comes in 77 of 100 tries with 12 votes, in 95 with 20 and in 99 with 30. If callers do as the others (33% against 30%), "not so there" comes in 41, 67 and 91. If 55% of callers are on the move and 30% of the others, the round stays open in 7 of 10 tries, also with 60 votes. Then the numbers and not the verdict tell something. A vote for each encounter assumes that encounters are independent. The same whales may stay for days, so without a vote we also count one call for each week (there are 42).

## What we show, whatever comes out

Both counts with their limits, without the biggest encounter, one vote a week, and by month. How many callers the eye struck out. The echoes with time turned round, where none can be. How loud the echoes of hunting whales are on the way up, down and level, for a whale on its way may be heard better. The pauses around deep calls. Both rounds together, without a vote, saying that the first was known. Every deep caller in the picture, with the reason for each one that did not count. SHA-256 of every recording that holds a call that was looked at.

**No third round** for these two questions in this pull request, whatever comes out.

**How to run it.** `work.py WORK`, then in WORK: `KEEP=keep scan.py FIRST 16 amsam_a_01`, `collect.py FIRST keep whole.csv amsam_a_01`, `direction.py whole.csv whole-ways.csv`, `control.py keep control.csv`, `hearing.py keep - hearing.csv`, `sure.py keep`, `samoa.py draw keep cards`, `samoa.py join cards words.txt`, `samoa.py`, `recount_second.py whole-recount.csv`, `recount_move.py`. The tables go to [samoa/](samoa/). `samoa.py` is the only new program. It takes the votes and the p of count one from `move.py` and changes the limits.

*Note of 18:20 UTC, 25 December 2026, after the blind look and before the counts.* **The eye took none of the 112 pictures for a call.** The first deck had 110, the second one 2, then nothing was left to draw. The words are in [samoa/whole-looks.csv](samoa/whole-looks.csv), and in [samoa/reasons.csv](samoa/reasons.csv) what each picture shows:

- **86 pieces of a train.** Evenly spaced clicks, mostly .12 to .18 s apart, go on before and after the marked ones. The finder had taken some of them, because the clicks between them are weaker or of another shape.
- **15 with clicks of several animals** in no order.
- **11 with noise of the recorder.** For a while it wrote numbers at full scale. In the level curve this looks like a solid block.

So this plan's last sentence on the look applies: more than half are struck out, and the page will say that the finder does not work there, whatever the counts say. Three departures, all of them made before the counts:

- **What we did not run.** `hearing.py`, the part of `sure.py` that follows hunting whales, `pause.py` and the two second programs. They compare callers with something, and no caller is left. So the page has no loudness of echoes, no pauses and no months.
- **The order of the look.** The first deck was drawn before `sure.py` had run, so it held the calls of count two and those without an echo. The calls of count one that were not among them came in the second deck, two of them.
- **One line of a program.** `sure.py` stopped at rows where the recorder had written noise, for they have no highest point after the clicks. `work.py` now lets `score.py` pass over them.

*Note of 18:23 UTC, 25 December 2026, after the counts.* [samoa/samoa.txt](samoa/samoa.txt): no vote in either count, for the eye had struck out all 8 deep callers, all 88 calls of count two and all 22 without an echo (some are in two of these groups). [samoa/recordings.csv](samoa/recordings.csv) has the SHA-256 of the 88 recordings with a call that was looked at. [samoa/examples.png](samoa/examples.png) shows four pictures of each round, the other pictures there are the decks as the agent saw them, with their [key](samoa/key.csv).
