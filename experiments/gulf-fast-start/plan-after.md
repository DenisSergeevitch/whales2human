# Plan for the next count: after a call, do several whales go down?

Written on 25 December 2026 (public since 00:37 UTC), after eight of the 17 deployments were read and before any echo of the test recordings was looked at. While they are being read we see only how many calls are found. This is a question of its own, for a page and a pull request of its own. It uses the sound that the third count of [plan.md](plan.md) keeps anyway, so its rules had to be fixed before that count is opened.

## Question

Whales call at the surface. In the quarter hour after a call, do more whales leave the surface than their own movement before the call foretells? The first whale to leave may be the caller. **So we count only whales beyond the first.**

- **Sound:** a call as in rule 1 of [plan.md](plan.md), one of every encounter.
- **Moment of the forecast:** the middle of the call. Everything used for it was heard at least 30 s earlier.
- **Caller and others:** we do not know who called. A second whale that leaves cannot be the same as the first. The pulses inside the clicks can tell two whales apart ([T-2686](../../discoveries/who-clicks.md)), and whether the caller is among those that leave would be the next question.
- **What they do:** leave the surface, seen as a new echo line (rule 9 of [plan.md](plan.md)).
- **Horizon:** 15 minutes. **Unit:** the encounter. **Expected:** more.
- **Strongest rival:** the group has a shared schedule. Whales call when all are up, and then they dive together, with or without a call. The forecast and the other moments of the same encounter take away what can be heard of this. They cannot take away what is not heard.

No page of this project shows that a sound foretells what a listener does next ([T-2703](../../theories/current/listener-summary.md)). Off Dominica the partner of a caller on its way down went down too in 178 of 187 calls ([T-2597](../../theories/current/quick-call-at-surface.md)), but nobody could say whether the call adds anything to that.

## What was seen before this plan

Only the practice recorder dep01_s6: the 12 encounters whose calls can vote, and 93 other hours. Many versions were tried there, with shorter and longer times and other limits, so the numbers are a reason to ask and no evidence. In the quarter hour after the 12 calls 14 whales leave the surface, 7 of them beyond the first. The forecast below gives 1.1 beyond the first. The whales come up more than usual in the quarter hour before the call and go down more than usual after it.

## Method in full

1. **Call and sound.** The call of every encounter in the third count of [plan.md](plan.md): the cleaner of its votes. The sound from 68 min before the middle of the call to 72 min after it, as levels and clicks. All 17 test recorders of [deployments.csv](deployments.csv), as far as plan.md reads them.
2. **A whale that leaves** is found by rule 9 of [plan.md](plan.md), over the whole 140 min. Its time is the beginning of its curve.
3. **Pieces of echo lines.** Take the table of rule 9: the sums over three bins of .973 ms, for every 5 s, over the root of their number and limited to ±2.5. A piece is a straight line of one minute, 12 steps of 5 s. Its delay in the middle is one of the bins from the 40th on (38.9 ms), its way one of −2, −1.9 ... 2 ms/s. In each step it takes the bin nearest to the line. Its score is the sum of these numbers over the root of how many there are, at least 8. For every beginning and delay only the best way counts, the lower one if two are equal. From all pieces that score 7 or more take the best first, then each next one, unless a better one was taken that begins within 25 s and lies within 12 bins. The time of a piece is its middle. Its way is up at −.3 ms/s or less, down at .3 or more, else level.
4. **Forecast.** At the moment s let n be the number of pieces from 30.5 min to 30 s before s, and u the number going up among those from 15.5 min to 30 s before s, over their number plus 3. The expected number of whales that leave in the 15 min after s is λ = exp(−8.40 + 1.63 ln(1 + n) + 1.02 u). The three weights come from 81 practice hours that do not touch the sound of the 12 encounters, at 31, 36 and 41 min of each hour, by Poisson regression (half the squares of the last two weights are taken off the log likelihood). Clicks, whales that left before and whales going down did not make the forecast better there.
5. **Moments.** The call, and every 3 min from 36 min before to 51 min after it. A moment counts if no 5 s from 30.5 min before to 19 min after it are a hole in the sound (more than 95 of 100 levels are zero). An encounter counts if the moment of the call does.
6. **One factor for the test.** Recorders differ. So all forecasts are multiplied by one number: the whales that left after all moments 15 min or more away from the calls, over the sum of their forecasts.
7. **Count.** Y is the number of whales that leave in the 15 min after a moment. Beyond the first that is max(0, Y − 1), and by the forecast, if whales leave one by one, λ − 1 + e^−λ. D is the first less the second. We add D at the call over all encounters.
   - *a.* From every encounter draw one moment by lot, the call among them, and add D. p is the share of 100,000 draws that reach the sum at the calls.
   - *b.* The same with only the moments whose quarter hour ends before the call, and the call itself.
   - *c.* Draw Y at the calls from Poisson numbers with mean λ and add max(0, Y − 1). p is the share of 100,000 draws that reach what was seen.
8. **Blind look.** For every encounter two pictures of 20 min, level by time and delay: one begins a minute before the call, the other a minute before another moment that counts and lies at least 15 min from the call, drawn by lot. The order is drawn by lot and nothing is written on them. The agent writes how many separate lines leave the top of the picture between two marks 15 min apart. Lines beyond the first are added for the calls and for the other moments, and the two pictures of an encounter are swapped by lot 100,000 times.

**Held** if p ≤ .01 in a, b and c, and the look agrees (p ≤ .05). **Not held** in any other case. Then we give the 95% limits of D for one call, by drawing encounters by lot with replacement. An excess as on the practice recorder (+.49 whales for one call) is excluded if the upper limit lies below it.

**What the count can find.** On the practice encounters, drawn again and again: with 120 encounters it says "held" in 99 of 100 trials if whales leave after half of the calls as they did there, in 45 if after a quarter. With 60 encounters it is 85 and 17. With calls at any moment it never said so in 150 trials.

**Without a vote:** all whales less the forecast; fast and slower calls apart; by place and season; time turned round, where no echo can be; whales that leave and the way of the pieces by the minute from the call.

## What the answer would mean

A yes is a forecast: after a call on new recordings, more whales leave than the sound before it foretells. It does not show that they heard the call, that it was meant for them or that they would have stayed without it. The next contrast would then be groups that come up in the same way and do not call. A no would say that on these recordings a call adds nothing to what the movement of the group already tells, within the limits above.

A second program, [recount_after.py](recount_after.py), is written from this text and not from [after.py](after.py).

---

*Note of 06:31 UTC, 25 December 2026, before the pictures of the test are drawn:* **the working rule of the blind look,** written on the pictures of the practice recorder. A line counts if it is first seen at less than 120 ms, goes to later echoes for two minutes or more, and, drawn back straight to the top, begins between the two marks. A line that stays near one delay does not count, nor one that comes up. Two lines side by side are two if they stay apart for a minute or more. Where the sound ends, only what can be seen counts. In doubt a line does not count.

*Note of 07:20 UTC, 25 December 2026, after the look and before its key is opened or anything is counted:* the agent has seen all 174 pictures and enlarged the upper part of 52 of them. Two cases that the rule does not name were decided in one way everywhere. A line that is there before the first mark does not count when it goes down later. Neither does a line that comes up and then turns. It found 48 lines ([words](../after-a-call/surface/words.txt), in the order of the pictures).
