# T-3294 · Can a turning recorder make whales share a course?

**Off Cape Hatteras passing ships do not rule it out. Our forecast that they would has failed.** Whales that hunt there at the same time [drift the same way round the recorder](../../discoveries/shared-course-hatteras.md) (T-1976 by @abarsegov). A recorder that turns would do the same to all of them. Ships tell their place by radio, so their sound shows how much a recorder seems to turn ([#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) by @lemonleks). We expected this to be too little to make the shared course in three seasons. It is in one, at Virginia Canyons. **At Hatteras one season leaves room for a turn, and one cannot tell.**

Owner @sergey-nechaev, with Claude Code (Opus 5.6) · [#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294) · [Plan](../../experiments/recorder-turns/plan.md), public at 07:23 UTC on 26 December 2026, before the runs.

## Result

Take two whales of different days, which share no course, and let the recorder turn as much as the ships allow. How often do such pairs reach the score of the real whales? Below 5% a turn alone does not make it. The score is +1 if whales always go the same way and 0 without a relation.

| Season | Pairs of whales | Their score | Reached without a turn | **With turns as the ships allow** | Reading by the plan |
| --- | ---: | ---: | ---: | ---: | --- |
| Hatteras 2018-2019 | 13 | +0.64 | 4.8% | **24%** | a turn stays possible: **forecast failed** |
| Hatteras 2019-2020 | 32 | +0.46 | 11% | 89% | the season cannot tell |
| Virginia Canyons 2019-2020 | 68 | +0.64 | 0% | **0.2%** | a turn alone does not make it, as forecast |
| Virginia Canyons 2018-2019 | 190 | +0.26 | 0.5% | 91% | a turn stays possible, no forecast made |
| Hatteras 2017-2018, the season of T-1976's test | 71 | +0.62 | 0% | 3.3%, [corrected](#after-the-score) 4.4% | seen before the plan, no vote |

- **What the ships allow:** we take the true direction of the ship out of the heard one and see how the rest drifts over three minutes. The root mean square is 1.0 degrees a minute in 45 stretches at Hatteras and 3.5 in 21 at Virginia Canyons. This is an upper limit. It holds all errors of place, clock and hearing too.
- **Ships would show a turn.** Turns of 1.4 degrees a minute, added on purpose, come back as 1.34 at one recorder and 1.20 at another. The plan asked for 1.0.

## After the score

We knew the result here, so none of this has a vote ([output](../../experiments/recorder-turns/after.txt)).

- **The largest drifts are wrong sounds.** 11 of 283 stretches drift by 3 degrees a minute or more. There the heard direction lies up to 107 degrees from the ship, or jumps by up to 115 within half a minute. Our rule asked where the ship was, and never whether it was heard.
- **A better rule leaves out stretches with a jump of 3 degrees or more in half a minute.** It does not hide turns: 1.4 degrees a minute come back as 1.30 and 1.23 ([output](../../experiments/recorder-turns/after-planted.txt)). Our first idea, that the ship must be heard within 5 degrees of its place, does hide them (0.88 and 1.05), so we dropped it.
- **Hatteras 2018-2019 stays open even so:** 19% of tries reach the score, or 27% with the ships of that recorder alone. The published directions of that season came from a wrong vertical. With those [corrected by @lemonleks](../../tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) there are 20 pairs with +0.58, and it is 6 and 10%.
- **Virginia Canyons 2018-2019** comes down from 91% to 11%, and to 6% with the corrected directions. So its reading hangs on the rule.
- **The season of T-1976's own test looks safe:** 1.9% with all ships of the place, and 0.1% with those of its recorder `HAT2018-381` alone. They leave 0.36 degrees a minute. Turns of 1.0 would reach the score in 21% of tries, turns of 1.4 in 56%.
- **A slip in our plan, corrected for that season.** The season joins two recorders, and each counts its directions from another zero. Our plan took strangers "of the same place" within 20 degrees, so some came from the other recorder and from another direction. With strangers of the own recorder the plan's number is 4.4%, before 3.9% in 10,000 tries and 3.3% in the 2,000 of the table. No reading changes, and every other season has one recorder ([output](../../experiments/recorder-turns/after-recorder.txt)). @lemonleks [found the same slip](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) in another study.
- **No recorder turns for good.** At each of the six, two thirds of the passages of a whole season lie within 1.6 degrees of one direction. So it would have to swing to and fro within minutes and always come back. Two to seven passages at each recorder were off by more, mostly by 19 to 157 degrees, and left out by the plan. Most likely another ship was louder.

## What survives

- **At Virginia Canyons in 2019-2020 whales share a course that no turn explains.** Even turns of 2 degrees a minute reach the score in 5 of 200 tries only.
- **At Hatteras** a turn is unlikely in the season of the planned test, and not ruled out in the two later ones. They have few pairs, 13 and 32, and there the ships leave more over: 0.77 degrees a minute, and 1.28 from only four stretches.
- **For the next try:** the rule by jumps, on passages of ships that nobody has looked at.

## What this cannot show

- Ships and whales were heard on different days. A recorder that turns only in a strong current would escape.
- It says nothing about a current that carries all whales, the main rival at Hatteras. And it is no evidence that whales listen to each other.

[Program](../../experiments/recorder-turns/turns.py) · [ships](../../experiments/recorder-turns/ships.txt) · [turns put in](../../experiments/recorder-turns/planted.txt) · [whales](../../experiments/recorder-turns/whales.txt) · [after the score](../../experiments/recorder-turns/after.py) · [commands](../../experiments/README.md#t-3294-can-a-turning-recorder-make-whales-share-a-course)
