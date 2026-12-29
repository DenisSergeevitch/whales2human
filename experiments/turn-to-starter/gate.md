# Gate: does a whale that "begins to click" in the tables really begin?

Written 27 December 2026, before any sound was opened for this. It comes before the plan of the test, whether hunting whales turn towards a neighbour that begins to click.
No course, pace or loudness of a listener is read here. Listeners are only counted.

**Why.** In the tables of [T-2986](../../tools/whale-minutes.md) a whale begins when its clicks rise above a threshold. It may have clicked before, turned away from the recorder.
[T-2121](../../theories/failed/quiet-sectors.md) looked for such quiet clicks with a detector for single clicks and missed all 171 planted trains. Here all four
hydrophones are added up in the direction of the whale, and a whole train is looked for, not a click.

**A beginning** ([`begin.py`](begin.py)): 20 clicks or more within 4 degrees in a minute, 10 steady intervals, a pace under 1.4 s, and at most 3 clicks within 6 degrees in the minute before.
Days of other animals and recordings whose array does not fit are left out, as are those with coda-like runs.

**The search** looks at the 60 s before the first click, in the direction of the minute after it. It gets the sound, that direction and the pace after the beginning, nothing about any listener.

**Recorder:** `BLE2018-384` only. Rules are made in its odd weeks (days since 1970 // 7): 20 weeks, 431 beginnings in 243 recordings. The even weeks, 23 with 841 beginnings in 469 recordings,
are opened once, when the program is fixed.

**Planted trains.** 150 recordings of the even weeks, the minute before one beginning in each. Into it goes a minute of a real whale of another recording, 22 dB or louder, with its own rhythm and pauses,
cut out click by click on all four hydrophones and made fainter. The search gets the direction of that whale in the minute *after* the piece, so its way in between counts as it would in the test.
The direction is 20 degrees or more from every whale followed anywhere in that recording and from every bunch of clicks (8 within 4 degrees in one minute). So a real faint whale there is unlikely, and what is
"found" with nothing planted is an error of the search. Levels are those that the tables give to a click. The tables need 11.8 dB.

| | To pass |
| --- | --- |
| A. Found when the middle click lies at 5.8 dB, 6 dB below the threshold | 80% or more of 150 |
| B. "Found" in the same places with nothing planted | 10% or less |
| C. Listeners left in the 31 other deployments, N, and share of beginnings among the clean ones that are still none, d | N of 1,000 or more, and N (1 − d)² of 910 or more |

Also told: 8.8 and 2.8 dB. **For C** the search runs on the 841 real beginnings. One is *clean* if nothing is found before it and its own clicks lie 8 dB or more above the faintest of the three
levels that passes A. Whales that were followed on lose 8 dB from one minute to the next in 1 to 13% of minutes, more often the louder they are (tables of T-2986, whales followed through, so this may be
too low). The share of clean ones, by loudness, times the 2,897 listeners of the others by loudness is the forecast N.

**What stays dirty, d.** Two parts, both by loudness of the beginner. (1) Missed by the search: with A as the share found of planted trains and B as the false ones, a share F of beginnings with something found
means that p = (F − B) / (A − B) had clicked before, and p (1 − A) of all slip through. (2) Fainter than the search can hear: of the falls from one minute to the next that take a followed whale out of the tables, the share that
would take it below the search as well. It comes from whales of 24 dB or more, whose falls can be seen. The power counts with d: a whale that had been clicking all along is no news, so 10% that turn become 10% × (1 − d).
With 1,000 clean listeners the test sees 10% that turn straight to the neighbour in 64 of 100 tries, by the error of [T-3112](../../theories/failed/silent-neighbour.md). N (1 − d)² = 910 is 60 of 100.

**The sieve knows nothing of the listener,** neither its direction nor its loudness. But a loud listener could hide the beginner, and then more beginnings would pass as clean beside loud listeners. So on the odd weeks A is
told apart for recordings whose loudest whale of that minute is loud and faint. If they differ by more than 10 points, *clean* will also ask that a faint train planted in that very minute and direction is found.

**If B fails,** I look at ten of the false finds by eye and say what they are, before anything else.

**All three or no test.** One run, no second set of rules on the even weeks. If A and B hold and C does not, the share of beginnings that are none is still told.

## Fixed on 27 December 2026, after the odd weeks and before the even ones

The program is [`gate.py`](gate.py) with [`train.py`](train.py). It ran on the odd weeks as it will on the even ones ([output](results/odd/tell.txt)). Settled there, or not said above:

- **A train is found** with a score of 3.6 or more if its clicks, all added up, come from within 5 degrees of the direction asked for. Without the second rule something was found in 66% of places 15 degrees
  beside a followed whale, with it in 15%.
- **The last 10 s before the first click do not count,** for planted trains either. In a sixth of the finds the whole train lay there: such a whale did begin, only a little earlier and fainter.
- **The lean of the recorder** changes three times in October and November 2019 ([`moved.csv`](../whale-minutes/moved.csv)). My first version overlooked it and lost every fifth train.
- **Other directions in the same sound.** For each beginning the search also runs in the directions 45, 90 … 315 degrees to the side, if at most 3 clicks lie there and it is 15 degrees or more from the
  beginner. This tells how often something is found where nobody begins. It has no vote.
- **Loud listeners.** At 5.8 dB planted trains are found in 83% of 48 recordings where no whale was followed in that minute, in 91% of 22 where the loudest was under 20 dB, and in 80% of 10 where it was louder.
  The last two differ by 11 points, on ten recordings one train. By the rule above *clean* must then also ask that a faint train planted in that minute and direction is found. This is not in the program yet.
  It can take false beginners away but adds no true one. So N (1 − d)², which is the true ones times (1 − d), can never rise above N (1 − d), the true ones left. **If N (1 − d) is under 910, C fails with or without it.**
  If it is 910 or more, nothing is decided before the demand is added as written above and C is counted again.

**What the odd weeks say.** A 85%, B 8%. A faint train lies before 56% of the beginnings, in turned directions in 11% or less. N (1 − d)² is 609 and N (1 − d) is 879, and 910 are needed. **So I expect C to fail** and no test of turning to follow.
The even weeks are opened all the same, once, for the verdict and for the share of beginnings that are none. That share was seen on the odd weeks first, so the even ones are its test: **I expect between 45 and 65%.**

## Added while the even weeks were being computed and before their output was read

The gate does not change. This is a question of use: which beginnings of the tables can be taken as they are, without the sound? Looked for in the odd weeks only:

| Beginnings of the odd weeks | How many | A faint train before |
| --- | --- | --- |
| all | 431 | 56% |
| 18 dB or louder | 94 | 36% |
| no click at all within 6 degrees in the 60 s before | 227 | 43% |
| both | 58 | 22% |

**One rule to be tested on the even weeks:** both conditions together. I expect a faint train before fewer than 35% of these beginnings, and a share at least 15 points lower than among the other beginnings.
In turned directions 11% are found, so 22% is not yet 22% false. Conditions looked at and not chosen: 20 and 22 dB, no click in 120 s, exactly 1, 2 or 3 clicks, the distance to the nearest followed whale.

## Amendment of 27 December 2026, after a review of the odd weeks and before the even output is read

The even weeks were searched with the program published in aba38ff853. Their output lies unread. Another agent went through the text, the program and the odd weeks and found what follows. Nothing above is changed.

**A wrong name.** The text above speaks of beginnings "in the tables of T-2986". Those tables promise none: a row there is a whale followed for some three minutes, and the page says that one which turns away drops out.
The beginnings here are ours, taken by [`begin.py`](begin.py) from the file of single clicks. That most of them are turns to or from the recorder was said before by [T-2069](../../theories/failed/start-stop.md).
New is a check in the sound and a mark for each beginning.

**A noise that ends looks like a beginning.** Once an hour something hums at this recorder for 64 to 82 s (40 s in one faint case), with sharp edges and lines at 3.3, 3.8 and 5 kHz. It stood out by 6 dB in 24 of 76 recordings of that part of the hour, from
November 2018 to September 2019 ([list](results/hum.csv), [`hum.py`](hum.py)). It began at 51:42 past the hour on 7 November 2018 and ever later, at 52:38 on 24 September 2019, as from another instrument with a clock of its own.
Which one is not known. *(Added on 27 December 2026: when this was written no program printed the three lines. Now [`hum.py lines`](hum.py) does. They stand out in 22, 22 and 19 of the 24 recordings, [output](results/hum-lines.txt).)* The hum lifts the threshold, and when it stops several whales "begin" at once. A beginning counts as *after a noise* if 10 of the 59 s before were 6 dB louder than the second of the beginning
(the reviewer's rule, taken as it came): 94 of 431.

**Condition C.** The text counts every beginning once, and so does the program: N (1 − d)² = 609 and N (1 − d) = 879 on the odd weeks. The test would need listeners, and beginnings with a listener less often have a faint train before them (45% against 65%, without noise). They may be real more often, or the listener's clicks may hide the train.
With one vote for each listener the same formula gives 1,082 and 1,307. **The verdict goes by the text.** The demand for loud listeners, promised above, is now in [`beside.py`](beside.py): a whale of another day at 5.8 dB is planted
in that minute, turned to the direction of the beginner, and must be found. It is found in 86% of all minutes but only in 68% of those where nothing was found before, so some of the clean ones are deaf minutes.

| Odd weeks | N (1 − d)² | N (1 − d) | N (1 − d)² with the demand | N (1 − d) with the demand |
| --- | ---: | ---: | ---: | ---: |
| As written, the verdict | 609 | 879 | 414 | 598 |
| One vote for each listener | 1,082 | 1,307 | 666 | 804 |
| As written, without beginnings after a noise | 578 | 850 | 392 | 576 |
| One vote for each listener, without them | 1,081 | 1,306 | 658 | 795 |

d is left as it was with the demand, which is cautious: the demand should drop more false beginnings than true ones. If C fails as written but N (1 − d)² with the demand is 910 or more by listeners, the page will say that
a test may be possible and needs a new plan. No test follows from this gate then.

**The share, told as a range.** 5 degrees stay the rule. Beside it stand 3 and 8 degrees, and the minutes with at most 5 clicks from all sides, where nothing else can be mistaken for the whale.

| Odd weeks, a faint train before (without the false finds) | Within 3 degrees | 5 degrees | 8 degrees |
| --- | ---: | ---: | ---: |
| All 431 | 41% (37%) | 56% (50%) | 67% (62%) |
| At most 5 clicks from all sides and no noise, 59 | 53% (52%) | 59% (58%) | 61% (59%) |

**The same whale or another one from that side?** [`other.py`](other.py) takes the last faint click and the first loud one. The faint train is searched up to 0.05 s before the beginning and the loud one from there on, so neither knows of
the other. The step is the middle interval of the last 7 faint and the first 7 loud clicks. The score is +1 if they lie within 0.15 of a whole number of steps apart, 1 to 4, −1 if half a step or less, else 0.
For **another whale** the loud train is moved to 40 random moments up to 5 steps earlier. For **the same whale** the loud train is cut in two at one of its clicks 20 s after the beginning, and both parts are linked apart.
The share that is the same whale is (score − moved) / (cut − moved), with intervals over weeks. On the odd weeks it is **89% (75 to 111)**, 91% for trains within 3 degrees and 56% (19 to 103) for those 3 to 5 degrees off
([output](results/odd/other.txt)). **On the even weeks I expect 70% or more, and the lower end of the interval above 50%.**

- **Tried and left:** the last click of the tables instead of a linked train (too many missed clicks), planted whales as the same one (their steps are read from the tables, so −1 hardly occurs: 78% by the near ones, 42% by those half a step
  or less), and the loud train moved later instead of earlier (wrong, another whale can begin in the middle of a step).
- **A second train between the loud clicks,** as another whale would leave, has no vote. It is found after 53% of the beginnings with a faint train and after 40% of those without, so the search is not clean there.
  Taken at its word, 45% (26 to 59) of the faint trains click on beside the beginner. This stands against the rhythm and will be told with it.
- **Not excluded:** a faint train of another whale that ends, while the beginner itself is faint for the last seconds only.

**The rule of use** is an easy one to pass: drawn from the odd weeks at random, such a sample passes in 98 or 99 of 100 tries. The page will say so.

**Added after 48109be531 was public and before any of these programs ran on the even weeks.** The case called "not excluded" above can be looked at. [`inside.py`](inside.py) links the faint train of the 50 s that the gate searches
and that of the last 10 s apart, and asks by the same score whether the second goes on in the rhythm of the first. The loud train cut 40 s after the beginning is the same whale. On the odd weeks 138 can be read, and the share is
96% (73 to 122) ([output](results/odd/inside.txt)). In 63 more the last 10 s hold fewer than 7 clicks, and in 33 the parts lie more than 4 steps apart. **On the even weeks I expect 70% or more, and the lower end above 50%.**

## Second amendment of 27 December 2026, after the even weeks were read

**What the even weeks gave first,** each program run once: A 85%, B 9%, N (1 − d)² = 447, so C and the gate fail and no test of turning follows. A faint train lies before 56% (49 to 60) of the beginnings. All forecasts above came true
([gate](results/even/tell.txt), [beside](results/even/beside.txt), [same whale](results/even/other.txt), [inside](results/even/inside.txt)). None of this changes any more.

**The background was taken too far away.** The share "without the false finds" subtracts what is found 45 degrees and more to the side. Whales keep company, so another faint one is more likely right beside the beginner. The reviewer of this gate
measured that on the odd weeks, without having seen the even output, and gave this rule:

- For each beginning the same search (50 s, pace, score of 3.6, 5 degrees) is asked in four more directions at the same height, 12 and 16 degrees to the left and to the right along the arc: the bearing turns by 2 asin(sin(δ/2) / cos(height)).
  Nearer than 10 degrees the 5 degrees around both directions would touch.
- A direction is skipped if more than 3 clicks of the tables lie within 6 degrees of it in the 60 s before the beginning, the condition under which the beginnings themselves were taken.
- b is the share found in all these directions together. **The share is (found − b) / (1 − b).** Weeks are drawn whole, beginnings and directions together. 20 and 30 degrees are told beside it.

I wrote [`near.py`](near.py) from this text without seeing the reviewer's program. Both give the same on the odd weeks: b = 14.8% (10 to 18) of 1,394 directions, and **48% (44 to 52)** of the beginnings have a faint train that the background
does not explain ([output](results/odd/near.txt)). It was 50% before. b falls slowly with distance: 15, 14, 13 and 11% at 12, 16, 20 and 30 degrees.

**Now the even weeks, once.** I expect a share between 40 and 56%. The forecast is an easy one: the 56% found there are known, only b is not. The page will give both corrections side by side, the first one first.

**Counted once after 0d57ddb8fa was public:** b = 14.0% (11 to 16) of 2,565 directions, and a share of **48% (41 to 54)** ([output](results/even/near.txt)). The reviewer's own program, [`around.py`](around.py), was opened only then. On the odd weeks it gives the same score in each of 2,882 directions.
