# Plan: all seven places, whole encounters and days as units, and the times between

Written 27 December 2026, before any drift of a southern ship was scored at a time between 180 and 360 s. Owner @codeproger, with Claude Code (Opus 5.6). It follows [the first plan](plan.md) of this folder and belongs to the same pull request.

**Why.** The row of T-3175 speaks of 154 new whales at seven places, likeness +0.33. A turning recorder was tested against it at two times only, 180 and 360 s after the hunters. Our [look at the times between](between.txt) found that what ships in the Gulf leave over is most alike right there, +0.47 at 240 s. The new whales are heard 228 s after their hunters. So the [fifth plan](../newcomer-course/plan-turns-on.md), which held for all seven places with ships further south, looked past the time that counts. So did we.

**Two more weak points, of our first plan too.** Strangers were drawn one by one, though several new whales come from one encounter. And ships were drawn again by passage, not by day.

**Seen already.** Everything in the first plan and its outcome: the Gulf ships at all times from 180 to 360 s, by single whales and passages. For the south 180 and 360 s, from the fifth plan: likeness of the drifts +0.15 and +0.26, whales reached in 0.25 and 0.70%. The south alone at 180 s: 6.3%. [What follows without a southern rate](seven-before.txt): strangers without a turn, made-up turns, the number of ships. **Not seen:** any southern ship between 180 and 360 s, and any score with whole encounters as units and real ships.

**Closest result:** the fifth plan. **Shared encounters:** the whales are those of T-3175, and nearly all ships were used before. This is an audit of a published verdict and no new evidence for the whales. **What tells the explanations apart:** if recorders turn for minutes on end, southern ships are as much alike at 240 s as those of the Gulf or more, and strangers with such turns reach the whales in 5% of tries or more.

## The test

[`seven.py`](seven.py) `score`, once.

1. **Whales:** the 154 of [`elsewhere.py`](../newcomer-course/elsewhere.py). In each try **every encounter gets the hunters of one other encounter**, of the same place if there is one.
2. **Turns:** each recording gets two stretches of three minutes of one ship. The hunters get the first, the new whale the second. For Gulf whales the ships are those of the first plan, new and old. For the others they are those of the recorders in [#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294), with the rule of the fifth plan: less than 3 degrees a minute left over. Stretches begin at every half minute.
3. **Time between the two:** each recording's own, to the nearest half minute from 180 to 360 s. Then once more with every recording at 210, 240, 270, 300 and 330 s.
4. **Uncertainty:** the ships are drawn again by whole **days of a recorder**, 400 times.

| At each recording's own time | At all five times between | We say |
| --- | --- | --- |
| Below 5%, and below 10% in 95% of the draws | the same | **A turn alone does not make it** |
| 5% or more | | **A turn stays possible** |
| Anything else | | **Open** |

Two readings have a vote: **all 154 whales**, for the README row, and **the 83 of the Gulf**, for what our first plan said.

**The 71 whales south of the Gulf get no verdict.** Their likeness is +0.25 and by itself not shown (p .055). Strangers reach it in 6.8% without any turn, so no ship could bring that below 5%. We print the numbers.

## What could this study detect?

Made-up ships with the rates of the published stretches of #3294 (root mean square 0.66) and a given likeness from the hunters' time to that of the new whale. **All pairs of one recorder and day are the same pair,** so the units are days, 61 for the Gulf and 52 for the south at most. The whole rule on 60 sets a line, seeds 0 to 59 ([output](seven-power.txt)):

| Likeness of the two stretches | All 154: a turn alone does not make it | Open | A turn stays possible | The Gulf alone: does not | Open | Stays possible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.00 | 97% | 3% | 0% | 93% | 7% | 0% |
| 0.25 | 72% | 25% | 3% | 47% | 42% | 12% |
| 0.50 | 8% | 27% | 65% | 3% | 12% | 85% |
| 0.75 | 0% | 2% | 98% | 2% | 0% | 98% |

So for all 154 a turn that lasts, 0.5 or more, is seldom let through, and one that does not last seldom blocks. For the Gulf alone the test is less sharp: at 0.25 it is a coin toss.

## What follows

- **All 154, a turn alone does not make it:** the README sentence of this pull request stays, now for the seven places it speaks of.
- **All 154, a turn stays possible:** the sentence "A recorder that turns a little would do the same" goes back to the README, the page of T-3175 and the logs.
- **All 154, open:** README, page and logs say that ships leave it open.
- **The Gulf alone** decides in the same way what the page says about the Gulf, whatever single whales gave.

**We expect** the first for all 154. For the Gulf alone we do not know: made-up turns with the drift and the likeness of its ships at 240 s come close to the limit.

No vote: likeness of the southern stretches at each time, only the ships of the four places where the whales are, every recorder with a ship in the tables, and the first plan's way with single whales.

## What it cannot show

That recorders stand still, or that a turn makes no part of the likeness. Ships and whales were heard on different days. A shared course is no sign that whales listen to each other, and the progress bar cannot move.

## Outcome

Scored once on 27 December 2026, after this plan was public in `2cf5acbcb5` ([output](seven-score.txt)). By the table both readings say "a turn alone does not make it". **We withdraw that. The test counts the turn twice, which favours the claim. Put right, and with recorders that turn as fast as all that ships leave over, as the plan takes it, ships leave it open for all 154 whales, and for the Gulf a turn stays possible.** If they turn half as fast, all 154 hold, and the Gulf is at the limit.

Names: this is the fifth plan on the [page of T-3175](../../discoveries/newcomer-course.md#could-the-recorders-turn). What we call the fifth plan above, `plan-turns-on.md`, is the second there.

| Strangers as much alike as the whales in | Own time | Days drawn again, 95% below | Highest of 210 to 330 s | Days drawn again, highest |
| --- | ---: | ---: | ---: | ---: |
| As planned, all 154 | 0.9% | 2.6% | 1.7% | 4.1% |
| As planned, the 83 of the Gulf | 2.9% | 6.8% | 4.3% | 9.2% |
| **Turn counted once, all 154** | **2.3%** | **8.1%** | **4.7%** | **16.9%** |
| **Turn counted once, the 83 of the Gulf** | **7.1%** | **22.1%** | **13.6%** | **48.7%** |
| Limit | 5% | 10% | 5% | 10% |

**The error.** If a recorder turns, the heard drift of a whale is its own part and the turn. The program takes the heard drift whole and puts a ship's turn on top. Its strangers move more than any whale did, and the surplus hides the likeness that a turn makes. The plans before this one do the same. A second agent, asked to break the result, found it after the score. We then wrote [`twice.py`](twice.py) ([output](twice.txt)): the whales' own part is made smaller, for each region and for hunters and new whales apart, until own part and turn have the root mean square of what was heard. In the Gulf 0.49 and 0.56 are left of it, further south 0.90 and 0.86.

This correction was made after the score and has no vote of its own. It can only take a verdict back, and that is what we use it for.

- **How fast do recorders turn?** Nobody has measured it. The table takes all that ships leave over, and [that is the fastest turn that fits](how-much.txt): hunters in the Gulf are heard to drift by 0.68 degrees a minute, 0.31 of that are errors of measuring, and ships leave over 0.60. A turn fits up to 1.02 times that (0.72 to 1.27), so almost nothing is left for the hunters' own swimming.
- **Half as fast,** at all times of the rule: all 154 whales are reached in 1.1% at most, with days drawn again 2.3%, the Gulf in 3.3 and 6.3%. Both hold.
- **Another way to make the own part smaller is harder on us.** [`how_much.py`](how_much.py) keeps the size that the likeness sees, drift over error and cut at 3. As fast as ships leave over, all 154 are reached in 4.5% at own time and 8.4% at 330 s, the Gulf in 14.7 and 23.5%. The verdicts are the same. Half as fast, all 154 hold (1.7 and 3.7% at most), and the Gulf just fails (5.7 and 11.6%).
- **Made-up seasons,** after the score, proposed by @sergey-nechaev, who corrects the same error of T-3294 in [#3680](https://github.com/DenisSergeevitch/whales2human/pull/3680). Whales there share nothing but a turn, and the test should deny it in 5% of 2,000 seasons ([`made_up.py`](made_up.py), [output](made-up.txt)). Counted once it does so in 6.2% with turns as fast as ships leave over, in 7.8 and 7.9% with turns half as fast, and in 6.1 and 6.2% at 1 degree a minute. Counted twice it was 8.5 to 20.2%. So the corrected test is still a little kind to the claim. A share as low as that of all 154 whales comes in 3.8% of the seasons with the fastest turn and in 1.4% with one half as fast. For the Gulf it is 9.2 and 4.4%. No verdict changes.
- **The same step in two older checks,** after the scores ([`same_step.py`](same_step.py)). They hang on the same question, how fast recorders turn.
  - [`one_passage.py`](../newcomer-course/one_passage.py), the Gulf without the one passage at Wilkinson Basin ([output](same-step-passage.txt)). It gave 5.2%. Counted once it is 15.9% with turns as fast as ships leave over, 6.9% at three quarters and 4.1% at half, with passages drawn again up to 56.3, 21.6 and 8.5%. With that passage left in, ships leave over more than all that was heard of the whales, so the fastest turn cannot be there. Three quarters of it give 22.5%, half 8.3%.
  - [`allowed.py`](../newcomer-course/allowed.py), a steady turn and two whales at once in the Gulf (T-2233) ([output](same-step-steady.txt)). By all pairs at the entrance the turn that can hide makes their likeness in 0.4 to 1.4%, about as before. By pairs less than 30 degrees apart it is 5.4 or 19.4%, by two ways to make the own part smaller, and 4.5% with the turn counted twice. The larger number hangs much on the size of the turn: 6% at 0.20 degrees a minute, 46% at 0.25. Such turns can be in the drifts that were heard. We did not try these two ways on made-up seasons. The [page of T-2233](../../discoveries/gulf-course.md#could-the-recorders-turn) is left to its owner.
  - `turn_check.py` (T-1976) and `family.py` (T-2233) are corrected by @abarsegov in [#3687](https://github.com/DenisSergeevitch/whales2human/pull/3687).
- **`plan-turns-on.md` in its own units,** single whales and passages, with its own ships at 360 s: 0.6% (3.3% when passages are drawn again) as planned, 2.3% (15.3%) with the turn counted once, 0.6% (1.7%) if it is half as fast. Its limits were 2.5% (5%), so the second of them fails with the fastest turn. At 180 s it holds in each way.
- **Each recording has its own turn here.** With one turn for a whole encounter, counted once, it is 8.6% for all and 19.5% for the Gulf.
- **Much rests on one place.** Without the 25 whales of Jordan Basin in 2023 the likeness is +0.25, reached in 2.4% without a turn and in 10.2% with one counted once. Fewer whales are a part of that.
- **The Gulf sat on the limit even as planned.** With other seeds the highest of the draws at 330 s is 9.2 to 10.6%.
- **Southern ships** do not show a turn that goes on, +0.01 (-0.29 to 0.33) at 240 s, those of the Gulf do, +0.41 (0.21 to 0.58) ([output](seven-look.txt), with the other looks named above).
- **Recounted by three more agents of ours,** whose programs are not kept here. One rebuilt the planned test from the words of this plan alone and agrees with the first two rows. The one that found the error put it right with a program of its own, and a third checked the correction in three other ways. All get the same two verdicts. No person has recounted it.

**Two sentences above are wrong.** "No ship could bring that below 5%", of the 71 whales further south: a turn that does not last adds noise and would bring it to 4.9 or 4.7%, as our own output says. So a pass there would have meant nothing. And the table of power does not say how often a likeness made by a turn is let through. It says what other ships would have given for the same whales, with 1,500 tries and 40 draws in place of 20,000 and 400.
