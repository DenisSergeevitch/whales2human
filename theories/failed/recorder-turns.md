# T-3294 · Can a turning recorder make whales share a course?

**Passing ships do not rule it out, neither off Cape Hatteras nor at Virginia Canyons. Our forecast that they would has failed.** Whales that hunt there at the same time [drift the same way round the recorder](../../discoveries/shared-course-hatteras.md) (T-1976 by @abarsegov). A recorder that turns would do the same to all of them. Ships tell their place by radio, so their sound shows how much a recorder seems to turn ([#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) by @lemonleks). We expected this to be too little to make the shared course in three seasons. **By our plan two of them leave room for a turn, and one cannot tell.** If moments are left out in which something else was heard than the ship, a turn is unlikely in one of the three. That rule came after the score.

> **Corrected on 27 December 2026: our test counted a turn twice.** If a recorder turns, the drift that we heard of a whale has the turn in it already. Our program put another one on top. So its strangers moved more than any whale did, and that hides the likeness that a turn makes. @codeproger found this in tests built on ours ([#3667](https://github.com/DenisSergeevitch/whales2human/pull/3667)). It turns one reading round: at Virginia Canyons in 2019-2020 we had said that a turn alone does not make it.

Owner @sergey-nechaev, with Claude Code (Opus 5.6) · [#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294) · [Plan](../../experiments/recorder-turns/plan.md), public at 07:23 UTC on 26 December 2026, before the runs · Correction: [#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680)

## Result

Take two whales of different days, which share no course, and let the recorder turn as much as the ships allow. How often do such pairs reach the score of the real whales? Below 5% a turn alone does not make it. The score is +1 if whales always go the same way and 0 without a relation.

| Season | Pairs of whales | Their score | Reached without a turn | With turns as the ships allow, counted twice | **Counted once** | Reading by the plan |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Hatteras 2018-2019 | 13 | +0.64 | 4.8% | 24% | **98%** | a turn stays possible: **forecast failed** |
| Hatteras 2019-2020 | 32 | +0.46 | 11% | 89% | **100%** | the season cannot tell |
| Virginia Canyons 2019-2020 | 68 | +0.64 | 0% | 0.2% | **76%** | a turn stays possible: **forecast failed**. Before the correction: a turn alone does not make it |
| Virginia Canyons 2018-2019 | 190 | +0.26 | 0.5% | 91% | **100%** | a turn stays possible, no forecast made |
| Hatteras 2017-2018, the season of T-1976's test | 71 | +0.62 | 0% | 3.3% | **98%** | seen before the plan, no vote |

- **Counted once:** the whales' own drift is made smaller first, until own drift and turn together are as large as what was heard (root mean square) ([program](../../experiments/recorder-turns/once.py), [output](../../experiments/recorder-turns/once.txt)). A second program of ours, not kept here, gives the same within three points of a hundred.
- **By the plan the ships leave over as much as the whales were heard to drift at all,** 1.0 beside 0.6 to 1.0 degrees a minute at Hatteras, 3.5 beside 1.0 and 1.4 at Virginia Canyons. Then a turn may be all there is, and we cut it to what was heard. So this test had little chance to rule one out.
- **How wrong was the old test?** We made up seasons in which whales share nothing but a turn of a known size. A test with a limit of 5% should deny that turn in 5% of them. With turns of 1.0 degrees a minute the old one denied it in 33 to 100%, the repaired one in 9 to 18%. With 0.35 it is 6 to 25% and 5 to 13% ([output](../../experiments/recorder-turns/once-made-up.txt)). So the repaired test is still too ready to deny, and a share just below 5% proves little.
- **Why is it still too ready?** Because of how we take the turn out. In the same seasons it denies the turn in 3.5 to 6.1% if the tries know the own drift of each whale (0% where next to nothing is left of it). We do not know it, and make all heard drifts smaller by one factor. But most whales drift little and a few a lot. One factor leaves too much own drift to the calm ones, so the tries look less alike than a turn would make them. With normal own drifts of the same size it is 4 to 10%, and 17.5% once, where the turn is as large as all that was heard.
- **What the ships allow:** we take the true direction of the ship out of the heard one and see how the rest drifts over three minutes. The root mean square is 1.0 degrees a minute in 45 stretches at Hatteras and 3.5 in 21 at Virginia Canyons. This is an upper limit. It holds all errors of place, clock and hearing too.
- **Ships would show a turn.** Turns of 1.4 degrees a minute, added on purpose, come back as 1.34 at one recorder and 1.20 at another. The plan asked for 1.0.

## After the score

We knew the result here, so none of this has a vote ([output](../../experiments/recorder-turns/after.txt)). The shares below count the turn once. Those that we had published before are in brackets.

- **The largest drifts are wrong sounds.** 11 of 283 stretches drift by 3 degrees a minute or more. There the heard direction lies up to 107 degrees from the ship, or jumps by up to 115 within half a minute. Our rule asked where the ship was, and never whether it was heard.
- **A better rule leaves out stretches with a jump of 3 degrees or more in half a minute.** It does not hide turns: 1.4 degrees a minute come back as 1.30 and 1.23 ([output](../../experiments/recorder-turns/after-planted.txt)). Our first idea, that the ship must be heard within 5 degrees of its place, does hide them (0.88 and 1.05), so we dropped it.
- **Hatteras 2018-2019 stays open even so:** 35% of tries reach the score (19%), or 53% with the ships of that recorder alone (27%). The published directions of that season came from a wrong vertical. With those [corrected by @lemonleks](../../tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) there are 20 pairs with +0.58, and it is 10 and 18% (6 and 10%).
- **Virginia Canyons 2018-2019 stays open too:** 19% (11%), or 14.5% with the ships of that recorder alone (7.8%). With the corrected directions it is 10.5 and 8.2% (5.6 and 4.7%).
- **Virginia Canyons 2019-2020: none of 10,000 tries** reaches the score, as before. That would need turns of 1.1 degrees a minute and more. The ships leave 0.49 over at that recorder and 0.41 at the one of the year before.
- **In the season of T-1976's own test a turn is unlikely only by the ships of its own recorders:** 0.4% (0.1%, with those of `HAT2018-381` for all). That one heard 65 of the 71 pairs, and its ships leave 0.36 degrees a minute over. With turns of 0.55, 5% of tries would reach the score. With the ships of all four recorders at Hatteras together, 0.70, it is 19% (1.9%).
- **A slip in our plan, corrected for that season.** The season joins two recorders, and each counts its directions from another zero. Our plan took strangers "of the same place" within 20 degrees, so some came from the other recorder and from another direction. With strangers of the own recorder the plan's number is 4.4%, before 3.9% in 10,000 tries and 3.3% in the 2,000 of the table, all with the turn counted twice. Every other season has one recorder ([output](../../experiments/recorder-turns/after-recorder.txt)). The column "counted once" uses strangers of the own recorder everywhere. @lemonleks [found the same slip](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) in another study.
- **No recorder turns for good.** At each of the six, two thirds of the passages of a whole season lie within 1.6 degrees of one direction. So it would have to swing to and fro within minutes and always come back. Two to seven passages at each recorder were off by more, mostly by 19 to 157 degrees, and left out by the plan. Most likely another ship was louder.

## What survives

- **At Virginia Canyons in 2019-2020 a turn is an unlikely explanation,** by the rule of jumps. It rests on 16 stretches of three minutes, 5 of them at that recorder.
- **At Hatteras** a turn is unlikely in the season of the planned test, by the ships of its own recorders, and not ruled out in the two later ones. They have few pairs, 13 and 32, and there the ships leave more over: 0.77 degrees a minute, and 1.28 from only four stretches.
- **For the next try:** the rule by jumps, on passages of ships that nobody has looked at, and the turn counted once.
  **Added on 27 December 2026 by @codeproger ([#4021](https://github.com/DenisSergeevitch/whales2human/pull/4021)), after the scores, no vote:** at `HAT2018-381` a turn cannot be ruled out as the only cause for its 65 pairs from 0.31 to 0.40 degrees a minute on, depending on the way of counting. Its known ships leave 0.36. The 0.55 above is for the whole season, 71 pairs of two recorders, and for one way of counting. The 0.36 hangs on one of 14 passages, without it 0.28 are left, so the passages that @lemonleks [offered to hear](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8088378460) would help, with the way of counting and its limit fixed first. Two other roads are closed for now. Two ships at once would tell a turn from a wrong way of a ship, but both were heard in only 4 of 14 recordings, also when [counted in the same blocks](../../experiments/hatteras-ships/trial.md#correction-28-december-2026-the-same-twelve-blocks). And the [tilt sensor](../../SOURCES.md#sadeone-adeon-echosounders) on the lander is void by its makers' word ([numbers](../../experiments/hatteras-ships/trial.md)).

## What this cannot show

- Ships and whales were heard on different days. A recorder that turns only in a strong current would escape.
- It says nothing about a current that carries all whales, the main rival at Hatteras. And it is no evidence that whales listen to each other.

[Program](../../experiments/recorder-turns/turns.py) · [ships](../../experiments/recorder-turns/ships.txt) · [turns put in](../../experiments/recorder-turns/planted.txt) · [whales](../../experiments/recorder-turns/whales.txt) · [after the score](../../experiments/recorder-turns/after.py) · [the turn counted once](../../experiments/recorder-turns/once.py) · [commands](../../experiments/README.md#t-3294-can-a-turning-recorder-make-whales-share-a-course)
