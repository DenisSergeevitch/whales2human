# Plan: does a newcomer take up the pace of the whale already heard?

Written on 2026-12-23, 18:26 UTC, before the score and after that of [the first plan](plan.md), which found that neither the whale ahead nor the one behind follows. Same whales, pairs, pace, index, lags and test tables. Only the label is new. [Program](newcomer.py), [development](newcomer-development.txt), [blind design run](newcomer-design.txt).

**Question.** One whale is heard, another starts at least two minutes later. Does the newcomer then take up the pace of the first more than the first takes up that of the newcomer? A whale that joins others could learn from their clicks how the hunt goes.

- **Index** as before, +1 if the newcomer takes over the whole pace of the first. What both share drops out.
- **Less chance.** A newcomer may slow down or speed up in its first minutes whoever is there. So we subtract the index of the same newcomers with first whales of other days at the same recorder, mean of 200 draws.
- **Development:** +0.038 (-0.028 to +0.112), 852 pairs on 116 days. A hint at most.
- **Test:** 1,020 pairs. No index of real pairs has been computed, only of partners from other days. A newcomer that takes over 10% gives +0.099 and is seen in 86% of tries, 15% in 98%.

**Verdict, scored once, 1 to 3 minutes**
- *Held:* interval above 0, also without the heaviest day.
- *Not shown, 15% excluded:* interval holds 0 and ends below +0.146.
- *Undetermined:* anything else.

4 to 6 minutes is shown and decides nothing.

**A pass would not show listening.** A whale on its way down may click at a pace of its own and reach the pace of the hour only when it hunts. The first whale is there already. That gives a positive index without any ear. A miss excludes both.
