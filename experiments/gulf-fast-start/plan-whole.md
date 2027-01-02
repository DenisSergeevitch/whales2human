# Plan of the second round: every minute around every encounter

*02:43 UTC, 25 December 2026. Written after the first count and before any of the new sound was read.* @Tenischev with Claude Code (Claude Opus 5.6)

**Why a second round.** The first count ([plan.md](plan.md), [score.txt](score.txt)) says "undecided". None of 71 fast callers goes down. But our rule asks for the same answer from calls that were sampled evenly, and only 30 encounters had such a fast call: one goes down and two are deep with an unknown way. After the count we compared like with like, without a vote ([deep.py](deep.py), [deep.txt](deep.txt)). Of the callers that are deep enough for an echo and whose way is known, 9 of 41 fast ones go down and 6 of 27 slower ones, 22% each. Below 10 m off Dominica it was 98% and 17%. This round puts both questions to sound that we have not read.

**What is read** ([whole.py](whole.py)). For each of the 120 encounters every stretch of four minutes from 60 min before its first call to 60 min after its last one: 5,275 stretches, 350 hours. 1,423 stretches were read in the first round. Those inside these hours keep their calls, the others are new. For the third count of the first round a part of it was already searched for whales that leave the surface, an hour and more around one call of 87 encounters. No call was looked for there. The rules for clicks, calls, echoes and ways stay as they are in plan.md (rules 2 to 6), and so do the programs. Order: the deployment with the fewest stretches first. If the reading is not finished by 06:00 UTC, only the deployments that are complete count.

## First question: which way do deep callers go?

It needs no estimate of what we miss, because it only compares callers whose echo we hear.

1. **Calls:** from the new stretches only, readable, with an echo and a known way (down, level or up).
2. **A blind look** at the picture of each, in an order drawn by lot, mixed with a quarter as many calls without an echo. What the eye does not take for a call is left out.
3. **Shares:** of the fast ones and of the slower ones that go down, over all calls. Limits from 10,000 resamplings of whole encounters, both kinds together.
4. **"No tie"** if at least 10 encounters have such a fast caller, the upper 97.5% limit of the share of fast ones is below 2/3, and the lower 5% limit of the difference (fast less slower) is not above 0. **"A tie"** if the share of fast ones is 2/3 or more and the lower 5% limit of the difference is above 0. **"Open"** otherwise.

## Second question: how many fast callers go down when every call has the same chance?

5. **Calls:** all of all stretches, old and new. A long session and a short burst in these hours are now both heard.
6. **Votes:** one for each encounter and kind, drawn by lot among the readable calls. Not the cleanest one, because quiet moments may be more common at the surface. The lot is the smallest SHA-256 of the name of the call, as in `20190701_163711@3144.2595`. The blind look (rule 7) follows, and if it finds no call the next one by lot takes its place, up to the fifth.
7. **Verdict:** the table of plan.md, by the program and by the eye, with S by the same formula and the same hearing.csv. Because this is a second try, the limits are stricter: the upper limit is that of 98.75% (97.5% in the first round), and Fisher's p has to be .025 or less.

## Both rounds together

| Verdict | Condition |
| --- | --- |
| **Does not carry over** | the first question says "no tie", and the second "does not carry over", by the program and by the eye |
| **Carries over** | the first question says "a tie", and the second "carries over" |
| **Undecided** | anything else |

**Our bet:** no tie, with 10% to 40% of the deep fast callers going down, and "does not carry over".

**What this round cannot do.** The encounters are the same ones, so these are not other whales. The hours were chosen because the first look had heard something like a call there, which a long session makes more likely than a short burst. Within the hours everything counts alike.

**Without a vote:** whether a whale leaves the surface around the new votes (by the program only), and the shares by place and season. A second program repeats both counts from the raw sound.

*Note of 02:52 UTC, 25 December 2026, while the reader was at the eighth of 17 deployments, before any call of the new sound was put into a table or looked at:* the counting programs are [second.py](second.py) and [recount_second.py](recount_second.py). We tried both on calls of the first round, with words made up by lot. Four things that the text above leaves open:

1. Encounters are made anew from the calls of both rounds, by the rule of plan.md. So two encounters of the first round may become one.
2. A call that had its blind look in the first round keeps its words.
3. The calls without an echo that are mixed into the look are drawn by the same lot as the votes.
4. The second program can only use words for calls that the first one chose. It passes over the others and says how many there are.

*Note of 02:54 UTC, 25 December 2026, still before any call of the new sound was put into a table:* one more count without a vote. Off Dominica the sign is strongest for one kind of fast call, five quick even clicks. There 95% of its callers were going down, against 91% of all fast ones without the long call `10i` ([T-2597](../../theories/current/quick-call-at-surface.md)). So second.py also counts the deep callers with only this kind as the fast ones: five clicks, the longest gap at most 2.5 times the shortest.

*Note of 03:36 UTC, 25 December 2026, after the blind look, before any count of this round:* the reader finished at 03:26 UTC. It read 5,275 stretches, 4,152 of them for the first time, and none failed. The new ones hold 1,382 calls ([whole.csv](whole.csv)). The look at the calls took four rounds. Of 193 calls 19 were struck out, by the working rule of the first round. In 16 of 141 pictures the eye sees an echo, and in 4 more it cannot tell. A line that stands before 21 ms, where the window opens, is not counted as an echo. The words are in [whole-looks.csv](whole-looks.csv), and which way each caller goes by the program in [whole-ways.csv](whole-ways.csv). Nobody has looked at that table yet, and all three go online before the count.

*Note of 03:43 UTC, 25 December 2026, after the count:* **both rounds together say "does not carry over"** ([second.txt](second.txt)). The first question ends in "no tie": 5 of 45 fast and 2 of 15 slower deep callers go down. The second ends in "does not carry over" by the program (2 of 87 fast votes go down, at most 52% of fast callers) and by the eye (1 of 87, at most 36%). [The second program](recount_second.txt) says the same: 2 of 39 against 1 of 14, and 1 of 85 against 1 of 67. Of the 1,382 new calls it takes 1,265 for the same kind and 117 for no call. Two things came after the count, without a vote. When any drift towards a later echo counts as going down, it is 19 of 45 fast ones, at most 52%, and 4 of 15 slower ones. And [whole-votes.csv](whole-votes.csv) lists every vote and every deep caller, so that they can be looked up in the sound.

*Note of 03:50 UTC, 25 December 2026, after the count and without a vote:* does the eye see these whales go the way the program says? [ways_by_eye.py](ways_by_eye.py) draws the echo of each of the 60 deep callers for 45 s on both sides of the call. The order is drawn by lot, half of the pictures are turned upside down in time, and place, date, kind, delay and way are not shown. The dashed lines in the pictures are the limits of the program. The agent wrote its words before it joined them with the calls ([ways-by-eye.csv](ways-by-eye.csv)). It could tell 52 of the 60. In 45 its word is that of the program, and never the opposite one. Of the other seven six lie within .1 ms/s of the limit, and in one the program follows a weak line. By eye 3 of 40 fast callers go down, 31 stay level and 6 come up. Of the slower ones none of 12 goes down, 8 stay level and 4 come up.
