# T-1540 · Companions did not take turns at the surface, and what brought them up together was strongest just after tagging

**Taking turns is not supported.** Four sperm whales hunted close together in the Gulf of California. They were up at the same time more than chance predicts, not less: +1.23 minutes per joint hour (chance +.05, −.47 to +.66, p = .0008). By the rule fixed before scoring this reads "together".

**That is not yet a finding about natural behaviour.** Most of the excess lies in the first six hours of the window, which opened 0.4 to 1.6 hours after the whales were tagged. Without those hours it falls to +.50 and is no longer shown (two-sided p = .17).
A shared reaction to the boat and the tags would leave the same pattern.

@Danikanik · [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/dive-in-turns/plan.md)
· [output](../../experiments/dive-in-turns/output.txt) · [replay](../../experiments/README.md#dive-in-turns)

## Why we asked

[Irvine et al. (2017)](https://doi.org/10.1002/ece3.3322) followed three of these whales for two days within about 1 km of each other. They describe the dives as staggered and show nine hours as a figure. If whales take turns, one whale's stay at the surface predicts the other's next move.
But whales that each keep their own rhythm also look staggered much of the time. So we compared with chance.

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett, CC0: depth every second, times in UTC, no sound. The whales are the three of the paper and a fourth tagged the same day that stayed near them for 14 hours. The window is 53 hours from 27 March 2007, 19:00 UTC, with 252 deep dives. Their starts and ends are in [dives.csv](../../experiments/dive-in-turns/dives.csv) (from Irvine et al. 2019, CC0), and `table.py --check` gives the score from that table alone.
For each pair, the score is the time both are up between deep dives, less what their two shares of time up predict. For chance, every hunting bout of every whale is moved as a whole by up to 40 minutes. That keeps each whale's rhythm and breaks the fit between whales.

| Part of the record | Minutes up together beyond the prediction, per joint hour | p, two-sided |
| --- | ---: | ---: |
| **Whole window (decides)** | **+1.23** | **.0008** |
| First six hours (after the score) | +3.87 | .002 |
| From hour 6 on (planned check) | +.50 | .17 |
| From hour 24 on (after the score) | +.40 | .49 |

## Attempts to turn it round

- **Turns would have been seen.** If a whale due up waited below for a companion to leave in 30% of cases, the planned test finds it in 87% of tries, and from hour 6 on in 72%. This holds for the simulated kind of waiting.
- **No planned variant points to turns.** Without the hours 09:00–18:00 UTC on either day, without any one whale, with dives from 200 m, the surface at 5 or 20 m, other rests or other shifts the score stays between +1.01 and +1.52, p ≤ .014. All six pairs are above zero, one by one mostly not beyond chance.
- **All three whales of the paper were up at once** for 3.2% of the time they all hunted, against 1.1% by chance, on 17 occasions of 1 to 9 minutes. "Up" here means between two deep dives and above 10 m, so this need not contradict what the paper says of its figure.
- **Control.** 4405963 against four whales over 20 km away shows no link (−.81 to +.52, p ≥ .23 two-sided).
- **A second group, after the score.** Four whales tagged on 2 April, mostly kilometres apart, show nothing in their first 16 hours (−.14, p = .82). So tagging alone does not line up whales that far apart. It may still line up close ones.
- **A second program** sharing no code gives +1.24, p = .003.

## What had run before the plan was public

The plan reached the fork at 16:26:41 UTC on 22 December 2026. By our session log the score, `checks.py` and `recount.py` first ran at 16:27:06, and `after.py` at 16:27:33. GitHub alone cannot show this order.
Before the plan, two things had run on these data: a count of each whale's own dives with GPS distances between whales, and `dive_in_turns.py --plan`, which prints bouts, rests, hours of joint hunting and the power on made-up whales. **Neither compared the surface times of two real whales.**

## Limits

One group on one occasion, so the p-values speak about these hours, not about sperm whales. The split by time was looked at because a planned check weakened, and the boundary of six hours came from that check.
From hour 6 on, whales that leave together half the time would be found in only 20% of tries. Being together later is **not shown, not excluded**. Without sound nothing here says how a whale knows where the others are.

## What would settle it

Groups with several close whales and records of days, scored only from 12 hours after the last tagging. For any pair test on short tags this is a warning: **repeat it without the first hours after tagging.**
