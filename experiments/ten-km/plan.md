# Plan: do whales heard at the same hour, 10 km apart, click at a similar pace?

Written on 2026-12-27, 01:09 UTC, before any pace of the one recorder was set beside a pace of the other. Owner @abarsegov, with a Claude Code agent.

**Why.** Hunting whales of one place and hour click at a similar pace. In the Gulf of Mexico the likeness is +0.52 for whales heard at once ([T-2560](../../discoveries/pace-of-the-hour.md)), and nothing is left of it 31 to 120 km away, +0.01 (-0.02 to 0.05) ([T-2666](../../discoveries/pace-hours-apart.md)). At Blake Escarpment it is there at 3 km ([T-2150](../../discoveries/shared-reach.md)). Between 3 and 31 km nobody has looked, and our [summary](../../theories/current/together-summary.md#what-would-settle-it) names this gap. It matters for the question who sets the pace. A school can be some km wide. A likeness that reaches much further than a school speaks for water and food, and one that ends within it for company.

**Recordings.** The vertical array in Mississippi Canyon (WHOI, 345 m deep) and the Rockhopper S6 (Cornell, 685 m deep) lay 10.0 km apart. Both recorded from 22 May to 25 September 2018. Tables of T-2560 (1,228 tracks) and T-2666 (one train a file).

**What we have seen.** Every pace of both tables was used in those two studies, each for its own recorder. So their spread, their days of odd pace at the canyon (17 September) and the likeness inside each recorder are known. **Never looked at: whether the paces of the two go together.** All blind numbers below come from false pairings, days of S6 moved by 4 to 60 days ([output](blind.txt)).

**One whale or two?** Both recorders can hear one whale. Its clicks then come in the same pattern, with a delay. We laid every train of S6 on the clicks of the canyon ([program](both.py), [output](both.txt)). 114 of 138 clear matches lie within 8 s of one line, where chance gives 1.6: the clocks differ by 45 s on 22 May and by 0.64 s a day less later. So one whale *is* heard at both at times. Of 683 trains during which the array followed a whale, 41 are one of the whales it followed (6%). These whales are left out together with that file of S6. As a control, their pace at both recorders differs by 2.8% in the middle.

**Score.** Log of the pace less the mean of the recorder. S6: the longest train of each file, 25 clicks or more, unevenness up to 0.045. Both: 0.35 to 1.4 s. Likeness: mean product over mean square, a couple weighs 1 / sqrt(couples of the one x couples of the other), as in T-2560. 1 is the same pace, 0 that of strangers.

| | |
| --- | --- |
| **The test** | whale and train up to one hour apart, not one whale: 2,678 couples, 47 days |
| **SHARED OVER 10 KM** if | the likeness is above 97.5% of the false pairings (+0.17), and without the heaviest run of dates above 95% of them (+0.20) |
| **NOT SHARED, at most half of it** if | it is below +0.10 |
| else | UNDECIDED |

**What to expect.** S6 with itself is +0.48 on these days, the canyon with itself +0.52. If all is shared over 10 km we should see about +0.47 to +0.50. False pairings scatter by 0.08. So full sharing would be seen nearly always, half of it (+0.24) in about 55% because of the second condition, and nothing would be called shared in at most 2.5%. **My guess: shared, but less than at one place.**

**The weak side.** 47 days are 9 runs of dates, worth 2.5 equal ones. One run, 2 to 17 July, has 56% of the weight. False pairings keep such runs whole, so they show what a chance meeting of two odd weeks can do, but there are few of them.

**Without a vote:** couples of the same moment, which are two whales for certain (413 couples, 34 days). The same with one-whale couples left in. S6 moved by one to three days. The winter of 2019 to 2020 (105 couples on 11 days) and the slope array with S7, 5.5 km (23 on 8). These two are far too few.

**Rivals this cannot exclude.** One whale heard at S6 now and at the canyon forty minutes later, which no pattern shows. It can add about 0.06 at most if this is as common as at the same moment. Whales of one size that travel together: size sets part of the pace. The distance between two whales is not known, only that of the recorders. A whale between them may be heard at one only, because its clicks are a beam.

Commands: `python3 tenkm.py blind`, then once `python3 tenkm.py score`.
