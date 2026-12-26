# Plan: do whales at the entrance of the Gulf of Maine go with the tide or against it?

Written 26 December 2026, 11:36 UTC. Owner @abarsegov, with a Claude Code agent. **A prediction of three norths, before anybody knows them.**

**Why it matters.** Whales heard together swim alike in many places. One plain reason would be water that carries them all. At the Northeast Channel the bearings of 5,762 whales [swing with the main tide](../../discoveries/gulf-course.md#what-a-tide-looks-like), at the hour of the model within 0.8 hours. But the recorders have no compass. So a whale that is carried and one that swims against the stream looked the same. If the water carries them, about half of the likeness of two whales there is water and tells nothing about whales. If they go against it, or across, it is something they do.

**What is new.** Passing ships can say where north is, as @lemonleks showed at 21 other recorders in [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158). At these three nobody has listened to ships yet. Whales and a model of the tide say it as well, if the whales are carried. So both can be compared, and the whales go first.

## The prediction

Fit as in [carried.py](../tide/carried.py), the model on time, all five tides ([program](north.py), [output](north-predict-as-published.txt)). Bearings are those of [T-2986](../../tools/whale-minutes.md) by @lemonleks. North is the bearing at which true north lies.

| Recorder | Whales | **North if the tide carries them** | 95% of draws of weeks | North if they go against it |
| --- | ---: | ---: | ---: | ---: |
| 2022, AMAR511 | 2,203 | **-31** | ± 34 | +149 |
| 2023, AMAR700 | 2,123 | **+55** | ± 22 | -125 |
| 2024, AMAR370 | 1,436 | **-29** | ± 28 | +151 |

This is with bearings that grow clockwise. Whales prefer this sense at all three, but only a little. If ships show that the bearings of a recorder are mirrored, the numbers of the other sense count for it: -111, -50 and -117 if carried.

## The rule

Ships give north and the sense for each recorder. For each we take the cosine of the angle between the north of the ships and that of carried whales, then the mean.

- **Carried by the tide:** mean cosine +0.797 or more with three recorders, +0.923 or more with two. Norths drawn at random reach this in 2.5%.
- **Against the tide:** the same below zero.
- **Neither:** anything between. Whales then answer the tide in some other way, or the model is wrong here.
- With one recorder or none there is no verdict. A north counts if it follows the rule of #3158 for its own table: three ships or more, and more than half of the recordings fit.

**Would it work?** Made-up whales with a tide as strong as the one found give north within 8 degrees in the middle, and never mix up with and against ([output](north-power.txt)). The model may be off in time. With 23 degrees of that and 15 of chance the rule is met in 92% of cases with three recorders and in 39% with two.

**Shown beside, no vote:** each recorder, and the second model at two depths. It puts north 23 degrees further on in the middle water, and at the same place near the floor.

**What we expect:** carried.

**Already seen:** all whales, both models, and the hour of the swing. Not seen by anybody, as far as we know: a ship at these three recorders.

**What it cannot show.** Carried in *direction* is not carried in full. How strong the swing is, against the current, stays a rough estimate because distances are unknown. And it says nothing about slower currents, nor about other places.

## Correction, 26 December 2026, after the score

The tide behind these three norths had the axes of the model's grid, 32 degrees off true east and north. That was our mistake. With true axes the plan's program says -143, -82 and -149 for mirrored recorders, in place of -111, -50 and -117 ([forecast again](north-predict.txt), [as published](north-predict-as-published.txt), [axes](axes.txt)). Rule and limit stay.
