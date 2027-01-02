# T-3671 · The quiet of slow minke whales starts about 12 s after a neighbour's call arrives, at every distance from 10 to 45 km

**Exploratory. A stronger case for a known lead, not a confirmation.** The lead is [T-2687](boing-answer.md) by @NikitaZhidkov: off Kauai, slow callers make about two thirds of their usual calls 10 to 30 s after another slow caller's sound arrives, and the quiet moves with the travel time. Please cite that page first. We used the same table, every row of which was already used there.

**Within single calls it is not shown.** Over the whole table the quiet moves with distance. Compared only between listeners of the same call, it points the same way but failed the rule we had set first (27 December, [below](#within-one-call)). An earlier version of this page claimed that comparison without having made it. @DenisSergeevitch found the error.

**What is added here:** a delay per kilometre fitted freely, a test inside single calls, the start and the end of the quiet apart, calls that came off the caller's beat, and planted faults of the recorders and their software.

This is about minke whales, not sperm whales. Nobody here has listened to the sound.

@crimeacs with Claude Code · [#3671](https://github.com/DenisSergeevitch/whales2human/pull/3671) · 26 December 2026, corrected 27 December · [plans](../../experiments/minke-arrival/plan.md), written before each score but public only with this pull request · [replay](../../experiments/minke-arrival/README.md)

## The question

A shared mood, hour or season gives the same moment of quiet to near and far listeners. Something carried by sound comes 0.67 s later for each kilometre. So we let the delay per kilometre be free and asked the calls. Caller and listener are slow, at most 7 calls in 640 s, and 10 to 45 km apart. "Due" is the listener's own pace 2 to 5 minutes before and after.

Everything tied to the moment of the call is fitted freely too. The *gain* is twice the log likelihood won by letting the quiet move with distance.

## Results

| | All cases | Pooled part: only calls whose nearest and farthest listeners differ by 10 km or more |
| --- | ---: | ---: |
| Cases | 349,447 | 245,245, from 67,967 calls |
| Days | 321 | 258 |
| **Delay, s per km** (days drawn again) | **0.70** (0.45 to 0.95) | **0.95** (0.35 to 1.00) |
| Gain, and the limit fixed before the score | 354, limit 180 | 266, limit 152 |
| Whale's clock ahead of the recorders' clock, and its limit | 228, limit 11 | 153, limit 9 |

The second column is **not** a comparison within calls. It picks calls and then pools their listeners by day and distance, and 13,493 of its listeners have no partner 10 km nearer or farther. The delay is above 0.33 in all five winters (1.45, 1.50, 0.80, 0.70, 0.90); the first two have 16 and 31 days.

**Would the test notice?** On real tracks moved in time by up to 15 minutes, it found a planted listener 40 times in 40. It passed in 0 of 160 worlds with nothing planted, a quiet at one shared moment, or losses by the recorders' clock.

### Within one call

For each call and each 3-s step after it: which of its own listeners calls? Whatever they share at that moment cancels. [Plan, rule and program](https://github.com/crimeacs/whales2human/blob/fb146b1362/experiments/minke-arrival/plan.md) were public before the score.

| 39,497 calls, 115,273 listeners, 245 days | Found | Asked |
| --- | ---: | ---: |
| Gain over a quiet that does not travel | 68 | above 104 |
| Whale's clock ahead of the recorders' | 46 | above 78 |
| Delay, s per km (days drawn again) | 0.5 (0.3 to 1.4) | all above 0.33 |

**Not passed, on all three.** In 125 made-up worlds without a listener the gain never exceeded 52 and the clock 39, so the real table lies above them. It also lies below all 25 worlds with a planted listener (71 to 151). We had doubled the limits because we expected the real table to be larger than the made-up ones. It is not, so that reason was wrong. With limits not doubled the delay's range would still fail. Listeners that made no call 2 to 5 minutes before or after are left out here, which is why there are fewer than above.

### Four further experiments

Written down first, run on the same rows.

- **Start and end.** The start of the quiet moves 0.71 s per km (0.55 to 0.81), about 12 s after arrival at every distance. The end moves only 0.21 (−0.01 to 0.47): near calls keep the listener quiet for longer.
- **The sound or the beat.** Take calls 60 to 200 s earlier or later than the caller's last three gaps predict. Listeners make 0.59 of their usual calls after the real arrival, against 1.18 at the predicted moment (early calls, 29,451 cases). For late calls 0.63 against 0.87 (28,922).
- **A call nobody could expect:** the first of a track, or the first after 20 minutes. 0.71 (0.64 to 0.79), 12,273 cases.
- **How many tracks?** Of 893 with 5 or more calls due, 86% made fewer. With tracks moved in time, 53%.

### A second program

A second agent wrote its own program from a description, without seeing ours or the result. It pairs the listeners of each call and adds up all nearer and all farther ones: the dip of the nearer comes 9.5 s earlier (7.5 to 11.5), at a mean difference of 16.9 km. Every call counts equally on both sides, but the timing is read from the sums, not call by call. Its delay is **0.51 s per km (0.44 to 0.59), below that of sound.** It times the *middle* of the dip, and the longer quiet after near calls pulls that down; the start does not show it. We thought of this reason after seeing the number, then tested it.

It also looked at what follows a call due in the quiet. If such calls were lost, waits of 200 to 450 s should grow by 3.3 points; they change by −0.2. More calls come 12 to 130 s after the quiet instead. That speaks for calls put off. [#3028](https://github.com/DenisSergeevitch/whales2human/pull/3028) could not decide whether such a delay carries forward, and we do not change that.

## The strongest rival: the recorders

A recorder near the listener hears the neighbour at almost the same moment as the listener. A fault there would also move with distance at the speed of sound. **So the delay alone proves nothing.** What counts is the comparison of the two clocks, first made in [T-2804](minke-then-bryde.md), whose program for tracks, recorders and planted losses we use unchanged.

- **Harsher faults, after the score** (30 worlds with recorders that miss calls, need few or many of their number, or reach only 30 km): some pass the limit on gain, none passes the whale's clock (−1,476 to −311 against +228 in the real table).
- **A 28 s window.** An older chain on this range matched calls between recorders within 28 s ([Martin et al. 2013](https://ir.library.oregonstate.edu/downloads/hx11xf904)). We found no sign that the 2022 chain does, and no statement of its limits. Planted in 30 worlds, such a loss gives a quiet that moves with distance, but on the recorders' clock (−1,513 to −567).
- **One check was weaker than planned.** We expected the start of the quiet, timed from arrival at the whale, to move by −1 s for each second the recorders are ahead if they are the cause. In the real table it is 0.04 (−0.14 to 0.16), as in a listener. But the planted faults gave +0.08 to +1.47, not −1. The lowest lie inside our range, so this check decides little.

## What others have shown

- Minkes call faster near other callers ([Martin et al. 2022](https://doi.org/10.3389/fmars.2022.897298)). Norris et al. (2017) write that boings almost never overlap, as quoted in T-2687; we could not open that paper.
- We found no paper on a baleen whale that times a response by the arrival of the sound. Our search left Norris et al. 2017, Helble et al. 2016 and several older reports unread, so this is not a claim to be first.
- The closest case we found in other animals: duets of magpie-larks slow down as the partners move apart ([Ręk and Magrath 2023](https://doi.org/10.1038/s41598-023-43508-w), who cite earlier work for it).

## What follows, and what does not

- **Follows, for this table as a whole:** the quiet is tied to the arrival of an actual call at the listener better than to the moment of the call, the caller's beat, or arrival at the recorders.
- **Does not follow:** that the quiet travels between the listeners of one call. That test was not passed.
- **Does not follow:** that a boing means anything, or that whales take turns. Waiting may only keep calls from colliding.
- **Does not follow for sperm whales.** The same method needs two placed whales, best some kilometres apart.

## Limits

- All rows were used before. This is the same evidence asked more sharply.
- The plans were kept locally and are public only now. Nobody else can check their order.
- Losses in the sound itself are unchecked. Two calls that reach the recorders within 10 s of each other are about 30% rarer than due ([T-2804](minke-then-bryde.md)), which fits lost calls.
- Calls are already 5 to 44% low before the sound arrives, most at short distances. Only part of the quiet moves with it. T-2687 explains part of this by pairs that keep out of step.
- Recorder positions are read roughly off a published map, as in T-2804.
- A track is not a named whale, and tracks are automatic.
- Planted delays of 0.67 come back as 0.55 on average in our fit, so 0.70 is not a measurement of the speed of sound.
- We know no reason for a wait of about 12 s.
- Program, plans and checks were made by agents of one model. No person has checked the result.

## What would settle it

The rule here, unchanged, on boings of other years; or the sound of the quiet moments, with artificial calls hidden in it to measure what the finder loses.

Data: [S2687M](../../SOURCES.md#s2687m-minke-whale-calls-off-kauai), Guazzo (2022), CC BY-NC 4.0. The table is not copied here.
