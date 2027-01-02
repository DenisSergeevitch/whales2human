# Plan: would we have seen a whale that follows its companion all the time?

Written on 1 January 2027 and brought up to date on 2 January, both before the steady follower was put on any real track. Owner @evendontask, with Claude Code (Claude Opus 5.6), which chose the question and wrote the programs. An audit of one claim of [T-2331](../../discoveries/neighbour-forecast.md) by @abarsegov ([#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)).

**Exploratory.** Every recording and every published number of T-2331 was seen before. No new whale, and no check of the progress bar can pass.

## The question

T-2331 asks what the clicks of one hunting whale tell about the next minutes of another. Beside the whale's own past the companion adds next to nothing, and the page concludes that a whale that closes a fifth of the gap to its companion is **excluded** for depth, click pace and speed up or down. To know what such a whale would look like, it planted one. Its program changes only what comes *after* the forecast is made: `y + share * (companion - own)` in [`forecast.py`](../forecast/forecast.py), `y + size * gap` in [`learn.py`](../forecast/learn.py). The whale's own last minutes stay as recorded.

So the planted whale ignores its companion until the moment of the forecast and then reacts, afresh at every forecast. **A whale that follows all the time has been closing the gap already.** Its own depth and its own speed show it, the forecast credits them to the whale itself, and the gap that is left is smaller. Then the companion adds less, and "the companion adds nothing beside the own past" may be just what a follower looks like.

**If the whale has followed since both were first heard, does the companion still add more than was found?**

## Closest work, shared encounters, and what tells the explanations apart

- **Closest result:** T-2331, rule 2 of its [first plan](../forecast/plan.md) and rule 2 of its [second](../forecast/learn-plan.md). Found in the test seasons, upper ends of the 95% intervals as [corrected](../forecast/corrected/): straight lines 3.9% (sideways speed), 2.4% (depth), 0.1% (speed up or down), 0.7% (click pace). Learner 0.1% (depth) and 1.0% (pace). The learner leaves both speeds open already, so they are not asked here.
- **The correction of 1 January:** [T-5544](../../theories/current/true-gap.md) by @rashevskiivv ([#5544](https://github.com/DenisSergeevitch/whales2human/pull/5544)) found that the planted whale followed the *errors of the ruler* too. With them taken out the sideways speed is no longer excluded, nor is a tenth for the speed up or down. The rest "stays excluded". T-5544 keeps the reaction in the outcome alone. We keep the errors in and let the reaction into the past. The two faults add up, and neither study answers the other.
- **The same question elsewhere:** [#5598](https://github.com/DenisSergeevitch/whales2human/pull/5598) by @rashevskiivv, a draft without a score, puts an answer into the depth track itself for [T-1667](../../theories/current/listener-map.md), six dates of tagged whales off Dominica. [T-1791](../../theories/current/restart-dose.md) by @ormeilu had named that check. We ask it of another study, other whales and another ocean floor. We share the idea with #5598 and came to it separately.
- **Who planted this way before:** [T-1931](../../theories/failed/catch-up.md) by @Danikanik worked out each whale's own past anew after planting. We found no one who asked it of T-2331 in the pages of `main`, its log, or the titles of the open pull requests of 1 and 2 January. Plans and comments were not all read.
- **Shared encounters:** all of them, with T-2331 and its audits T-4486, T-5544, #5065 and the open #5575. Development seasons: 2018-2019 off Blake Escarpment, Savannah Deep and Wilmington, for the pace 2018 to 2020 off Virginia to Florida and 2022 at the Northeast Channel.
- **Two explanations of the small number that T-2331 found.** (1) Whales do not follow. (2) They follow all the time, and their own past already says so. **What separates them is what a steady follower would have given in the same table.** More than was found: (1) stands, and on firmer ground. No more than was found: the table cannot tell them apart.

## The steady follower

Everything is that of T-2331: tables, 15 degrees, 30 days, minutes m-2, m-1 and m+1, m+2, weights, weeks left out, 4,000 draws of whole days. Only the planted whale differs.

- **Lines.** Own value x and companion's value z by minute, less what is usual at the place for depth and pace. Between measured minutes a straight line, nothing before the first or after the last. The sideways speed of the companion is turned to the bearing of the follower in that minute.
- **Following.** u starts at 0. In each minute in which both lines exist, u grows by r times (z - x - u), the gap that is left. Otherwise u stays. The follower's value is x + u in **all** minutes, those before the forecast and those after. Missing minutes stay missing. The companion stays as recorded.
- **Strength.** r = 1 - (1 - share)^(1/3), so that a companion that stays put is approached by exactly the share in the 3 minutes from the middle of m-2, m-1 to the middle of m+1, m+2. That is the same strength as the published plant. For the learner, whose plant takes the gap at m-1, 2.5 minutes.
- **Own speed.** Where a forecast knows the own speed up or down beside the depth, it gets the speed that belongs to u: the change of u from minute m-1 to minute m+1, halved, in m/s.
- **Learner.** As published: 20% of the gap to the nearest companion always, 40% only if it is within 40 degrees, 40% only if its value is higher. Asked in each minute. Same seeds, strangers and folds.

This favours the published exclusions in three ways. Following begins only when both are heard, not hours before. The companion does not follow back. And the follower goes by the measured value, errors included.

Programs: [`follow.py`](follow.py) for the straight lines, written from the text of the plan without `forecast.py`, and [`learner.py`](learner.py), which imports the published learner and changes the planted whale alone.

## Rule, scored once

**Seven exclusions that the page still makes on 2 January.** With straight lines: a tenth and a fifth of the gap for the depth and for the pace, a fifth for the speed up or down. With the learner: depth and pace, where the lowest of the three plants counts as in the published rule. For each, with the steady follower in the development seasons:

- **LOST:** it gives no more than the upper end found in the test seasons. The table cannot exclude such a whale.
- **HELD BY THE LETTER:** it gives more, which is the published rule, but the lower end of its own 95% interval does not.
- **HELD FIRMLY:** the lower end does as well.

The published plant is graded in the same way beside it. The three that T-5544 took back (sideways speed, and a tenth for the speed up or down) are shown without a vote. **Our idea fails if none of the seven is LOST.** Then the page's exclusions hold for steady followers too, and we say so there.

**Depth beside the own speed, its own line.** The page names what would refute it: a forecast that takes away more than a twentieth of the error beside the own two minutes *with the own speed*. We score whether a steady follower of a tenth or a fifth would give more than 5% there ([rule of `depth.py`](../forecast/depth.py), weeks left out). If not, that criterion could not be met even by whales that follow.

**We expect** depth by the learner to be LOST, since the learner sees the own speed, a tenth of the depth to be near the edge, and the pace to hold.

**Without a vote:** other strengths from 5 to 80%, to find the weakest follower that the table does exclude. Ten minutes of following before the first shared minute. Two whales that follow each other. A whale that follows a stranger of another day while the companion is asked, which must give what no following gives. Every day alike. And what the test seasons would have given if their whales followed, with strengths from development seasons that follow too, less what was found, on the same days drawn.

## What could this study detect?

It measures how much another test could detect, and says nothing about what whales do. A LOST exclusion is no sign that whales follow. If a claim is LOST by a margin smaller than the spread between development and test seasons, we say that too. The smallest useful change is one that moves a published sentence from "excluded" to "open". All seven can be reached either way: the plant is a fixed calculation, and its size on real tracks is not known to us.

## Seen before this plan

- All published outputs, which our replay of the five programs reproduced to the last byte (`forecast.py test` and `plant`, `depth.py`, `learn.py test` and `development`).
- [Our own program against them](check.txt): all 12 numbers of the published plants that it repeats, and the four of the test seasons, are the same as printed. The own speed gives +0.061%, as in #5065. So **plan 1 of T-2331 is checked by a second person's program**, without `forecast.py`.
- `learner.py` makes the same rows as `learn.py` for depth and pace, without a plant and with each published one, to the last digit. A steady follower of 0% gives the rows without a plant.
- [Made-up whales](world.txt) in which the truth is known ([`world.py`](world.py)). Whales that do close a fifth of the gap in three minutes, always, give +0.55% beside the own depth and +0.07% beside depth and speed. These worlds are ours and prove only that it can happen.

**No steady follower above 0% was computed on a real track before this plan was committed.**

Python 3.13.1, NumPy 2.6.0, scikit-learn 1.10.0. Sources: [S2576](../../SOURCES.md#s2576-adeon-minute-tables), [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), through the tables of @abarsegov in `experiments/forecast` and `experiments/leaders` ([checksums](inputs.sha256)).
