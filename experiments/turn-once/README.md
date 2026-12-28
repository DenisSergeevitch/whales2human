# A recorder that turns must be counted once

**Our check of a turning recorder off Cape Hatteras was too kind to our own finding. Put right, ships no longer make a turn unlikely in the season of the test, unless one trusts the few ships of that recorder alone.** At Virginia canyons in 2019-2020 a turn stays out by the same ships. Inside the Gulf of Maine it is unlikely by all pairs at the entrance, up to 2%, and not excluded by the close ones alone: there the largest share goes from 6% to 20%.

Owner @abarsegov, with a Claude Code agent. The error was found by @codeproger, with Claude Code, in [#3667](https://github.com/DenisSergeevitch/whales2human/pull/3667) for the [course of a newcomer](../../discoveries/newcomer-course.md). @sergey-nechaev corrected their own test of the same seasons in [#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680), apart from us and before this page was public. Here the same correction goes to the two other places where our programs did this. All of it came after the scores, on known recordings, without a vote. Program: [once.py](once.py).

## The error

Whales that hunt at the same time [share a course off Cape Hatteras](../../discoveries/shared-course-hatteras.md) (T-1976) and [inside the Gulf of Maine](../../discoveries/gulf-course.md) (T-2233). A recorder that turns would make them look so. To see how often it would, our programs took whales of other days, added one common turn to both drifts, as large as passing ships leave over, and asked how often they are as much alike as the real ones.

But **if a recorder turns, the drift heard from any whale has such a turn in it already.** With another one on top, the strangers move more than our whales did. The common part is then too small beside the rest, and strangers look less alike than a turning recorder would make them. Now the whales' own part is made smaller first, by one factor for all, until own part and turn together are as large as what was heard: in the root mean square, as in #3667, or in the middle size, which a few very fast drifts do not move.

Two smaller slips of our recount are put right too. It gave each *pair* a turn of its own, though two pairs of one recording get the same. And it took strangers from both recorders of 2017-2018, whose bearings cannot be compared. The program of [T-3294](../../theories/failed/recorder-turns.md) by @sergey-nechaev has neither of these two, but it counts the turn twice as well.

## Whales that share nothing, at a recorder that turns

A made-up world where the turn makes *all* the likeness: each whale gets the drift of a stranger, made smaller, either way round, and each recording one turn from the ships. A fair way of counting would say in 5% of such worlds that a turn does not make it. 400 worlds each ([output](worlds.txt)):

| Season, ships | As we had it | Counted once |
| --- | ---: | ---: |
| Hatteras 2017-2018, ships of all four recorders | **49%** | 15 to 18% |
| the same, ships of `HAT2018-381` | 17% | 9 to 13% |
| Hatteras 2018-2019, all four | 25% | 11 to 12% |
| Hatteras 2019-2020, all four | 100% | 36 to 48% |
| Virginia canyons 2018-2019 | 14% | 1% |
| Virginia canyons 2019-2020 | 8% | 4 to 5% |

So the old way cleared the recorder wrongly 1.6 to 20 times as often as it should. **Counted once is better and still not safe at Hatteras.** Few recordings carry the likeness there, and a few fast turns decide it. A result just below 5% proves nothing there.

## The seasons again

How often strangers with a turn are as much alike as our whales. Below 5% a turn alone does not make it ([output](pairs.txt)).

| Season | Pairs | Likeness | As published | **Counted once** | Passages of ships drawn again: 95% below |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Hatteras 2017-2018, the test of T-1976**, ships of all four recorders | 71 | +0.62 | 1.3% | **17 to 18%** | 90% |
| Hatteras 2018-2019 | 13 | +0.64 | 22% | 47 to 52% | 99% |
| Hatteras 2019-2020 | 32 | +0.46 | 93% | 100% | 100% |
| Virginia canyons 2018-2019 | 190 | +0.26 | 46% | 78 to 99% | 100% |
| **Virginia canyons 2019-2020** | 68 | +0.64 | 0.0% | **0.0%** | **1.4%** |

- **The season of the test hangs on whose ships one takes.** 65 of its 71 pairs were heard by one recorder, `HAT2018-381`. With the ships of that recorder alone, 20 stretches of 14 passages, strangers reach its +0.57 in 1.2 to 1.6%, and in up to 8.4% when the passages are drawn again. These ships leave little over, 0.36 degrees a minute against 0.73 for all four. With the ships of all four it is 43 to 50% ([output](recorders.txt)). Its own ships are the better witness, but few.
- **If only a part of what ships leave over is a turn,** the rest being errors of ships and hearing, then with all four recorders strangers reach the season of the test in 2.7% for three quarters and 0.3% for half. We do not know the part.
- **If the recorders stand as still as those at the Northeast Channel,** 0.19 to 0.26 degrees a minute, nothing changes: 0.0% to 0.1% in the season of the test, 1 to 3% and 0% at Virginia canyons, and 6 to 100% in the two later seasons at Hatteras.

**@sergey-nechaev gets nearly the same with another program** ([#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680)), by the same rule for ships: 19, 35, 100, 19 and 0% for the five seasons from the top. The first is 0.4% with the ships of its own two recorders. This rule leaves out moments when something else than the ship was heard, and **it was found after the score.** By the rule that was fixed before, they get 98, 98, 100, 100 and 76%. So by a rule fixed beforehand ships rule a turn out nowhere, Virginia canyons in 2019-2020 included.

## Inside the Gulf of Maine

There ships allow a turn, and that does not change: strangers with their turns were as much alike as our whales in 94.5% of tries. The argument against a turn is [another one](../../discoveries/gulf-course.md#could-the-recorders-turn). Whales at the entrance hardly drift alike. A kind of turn that made our likeness inside should have shown there. We tried 108 kinds: 5 to 100% of the recordings turn, at 0.1 to 2.5 degrees a minute. This, too, put the turn on top of what was heard. Now it is counted once ([output](gulf.txt)):

| Pairs at the entrance | Our likeness reached in at most, as published | **Counted once** (root mean square, middle size) |
| --- | ---: | ---: |
| All, less than 90 degrees apart | 0.8% | **0.9%, 2.0%** |
| Only those less than 30 degrees apart | 6.4% | **4.6%, 10.1%** |
| A common way hides the turn in half of the lone pairs | 6.4% | **4.6%, 8.1%** |

- **What stays hidden** is judged here by the mean of all pairs at the entrance alone, the stricter of our two ways. If the strong pairs may speak too, it is 0.9 and 1.1%, 4.6 and 8.1%, 2.6 and 6.4%.
- **23 to 30 of the 108 kinds are now left out,** because such turns alone would be larger than what we heard. With the turn on top they had been tried as well.

**Steady turns of all sizes give more.** We had missed them: `allowed.py` takes one rate for every recording, drawn from a bell curve, and that is not among the 108 kinds. @codeproger [counted them once](https://github.com/DenisSergeevitch/whales2human/pull/3667#issuecomment-8108732390) and got up to 19.4%. Our own program gives the same ([output](steady.txt)). It also keeps the *shape* of the heard drifts, most small and a few large, where one factor makes all of them smaller alike:

| Pairs at the entrance | As published | Counted once, one factor | **Counted once, shape kept** |
| --- | ---: | ---: | ---: |
| All, less than 90 degrees apart: a turn of up to | 0.19 | 0.17 to 0.18 | 0.17 |
| and our likeness is reached in | 0.5% | 0.3 to 0.4% | **1.3%** |
| Less than 45 degrees apart | | 1.0 to 1.1% | 3.6% |
| Less than 30 degrees apart: a turn of up to | 0.26 | 0.22 to 0.24 | 0.22 |
| and our likeness is reached in | 3% | 5.0 to 8.8% | **20.0%** |
| A common way hides the turn in half of the lone pairs | | 1.8 to 3.0% | 5.5% |

The 108 kinds with the shape kept: 0.9%, 10.2% and 6.1% in the order of the table before ([output](kinds.txt), the run gave no errors). Turns are in degrees a minute, root mean square.

- **So a turn is unlikely there by all pairs, and not excluded by the close ones alone.** Which of the two counts depends on something nobody has measured: how often a common way leads between two whales on different sides of a recorder at the entrance and hides its turn. The page had said "unlikely and not excluded" with 6.4% at most. The second half of that weighs more now.
- **The step from "hidden there" to "made here" is steep.** With 0.2 degrees a minute strangers reach our likeness in 7%, with 0.25 in 46%. A small error in the limit moves the answer a lot.

## What this does not touch

- [The course of a newcomer](../../discoveries/newcomer-course.md) is the matter of #3667.
- We looked through our other programs. At Blake Escarpment, in [the two landers side by side](https://github.com/DenisSergeevitch/whales2human/pull/3512) and in [whales with the tide](https://github.com/DenisSergeevitch/whales2human/pull/3410) none puts a turn on a heard drift.
- The tide and the likeness themselves stay as they are. Only what a turning recorder could do is counted again.

## Limits

- All of it came after the scores, on known whales, without a vote.
- **One factor makes all drifts smaller, and that is why the new way still clears a recorder too often.** Most whales drift little and a few a lot, so one factor leaves too much own drift to the calm ones ([@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3667#issuecomment-8107923778)). With each whale's own drift known, their made-up seasons come out right, 4.7 to 5.5%. Drawing a likely turn out of each single drift does better than one factor, 5.6 to 13.3% for 9.2 to 18.4%, and is not right either.
- **A fair test needs to know how the recorder turns.** Codex, working for @abarsegov, wrote [one that keeps to 5%](https://github.com/abarsegov/whales2human/blob/feaf57b485e045c7c942e5eecd633d18fa7a4c6a/experiments/turn-swap.md) in made-up seasons, if the size of the turns is known. If they are twice as large as thought, it clears the recorder in 33%, and it notices even a strong common course only in 16%. So it cannot settle this either. Only a compass at the recorder would.
- What ships leave over is a turn *or* an error of ship and hearing. We take it all for a turn, which is too much.

Sources: the tables of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings) whales in this repository, ships as measured by @sergey-nechaev in [`recorder-turns`](../recorder-turns/plan.md) and by @lemonleks in [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). [Commands](../README.md).
