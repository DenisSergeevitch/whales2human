# T-2853 · Does a sperm whale keep its own hunting pace from day to day?

@vectorvp with Claude Code (Opus 5.6) · [#2853](https://github.com/DenisSergeevitch/whales2human/pull/2853) · 25 December 2026 · [Plan, public before the score](../../experiments/own-pace/plan.md) · [Output](../../experiments/own-pace/score.txt) · [Checks after the score](../../experiments/own-pace/after.txt) · [Replay](../../experiments/README.md#a-whales-own-hunting-pace)

**No sign of it. By the plan the answer is NO, not mostly, but that NO has conditions.** We expected yes. On two different days the hunting clicks of one named whale were no more alike in pace than those of two whales (score −0.07, p .71). Of the pace that is steady through a day, at most about half would be the whale's own (0 to 0.55, where 1 is all of it). This limit holds only if most photographs name the right whale and if boat and tag measure one and the same pace.

**A pace that is wholly the whale's own is excluded more firmly,** if boat and tags count together. So this test gives no ground, to a whale or to us, to tell by pace alone which whale clicked on another day. It says nothing about telling whales apart inside one day.

## Why ask

Two dives of one whale on one day do go at a like pace. That can be the whale, or the day: depth, prey, place. Only the first would let a listener know a caller. This is no test of listening.

## The planned test

Boat recordings of 2015 and 2016, where a photograph shows which whale had dived (names from [T-2547](photo-names.md), @NikitaZhidkov), and tags on named whales. **63 whale-days, 189 dives, 22 whales, 27 dates.** Pace is the middle gap between even clicks, set against other whales of the same group and year. Tags count for more than boat recordings, because a tag holds a whole day and a recording about a minute.

| | Score (0 = strangers) | p | Pairs of one whale |
| --- | ---: | ---: | ---: |
| **All, the vote** | **−0.07** | **.71** | 106, of 12 whales |
| Boat with boat | −0.08 | .57 | 51 |
| Boat with tag | −0.09 | .76 | 46 |
| Tag with tag | −0.02 | .49 | 9 |
| Dates more than 7 days apart | −0.17 | .95 | 75 |
| Dates in two years | −0.26 | .99 | 59 |
| Ranks in place of paces | −0.06 | .64 | 106 |
| Names of tags dealt only inside a family | −0.07 | .85 | 106 |

By the plan it is a NO if an own share of 0.75 gives a score this low in 2.5% of made-up studies or fewer. It does so in 0.9%. Without any one whale the score stays between −0.13 and −0.04. A second program, written by an agent from the words of the plan and without sight of the first, gives the same counts and the same −0.07, p .70, 0 to 0.55, 1.0% and NO ([output](../../experiments/own-pace/second.txt)).

On the tags, the pace of one whale differs by 8.4% between two dates (9 pairs), that of two whales by 7.6% (192 pairs).

## What could undo the NO

Checked after the score. The table shows how often made-up studies score as low as the real one. 2.5% or less excludes that share.

| | Own share 0.5 | 0.75 | 1 |
| --- | ---: | ---: | ---: |
| As planned | 4.0% | **1.0%** | 0.1% |
| 25% of the boat recordings are the sound of another whale | 5.1% | 1.5% | 0.3% |
| 40% of them | 6.6% | 2.4% | 0.4% |
| The whale's own part is tied by 0.6 between boat and tag | 5.4% | 1.7% | 0.4% |
| 25% another whale and tied by 0.6 | 7.9% | **2.8%** | 1.0% |
| Dives of one day less alike than we measured (low ends) | 10.2% | **4.6%** | 2.0% |
| Tags only | 14.1% | **3.9%** | 0.3% |
| Boat only | 24.4% | **16.4%** | 11.0% |
| Tags read over their first 90 s only | 19.1% | **8.9%** | 3.5% |

- **Boat and tag do not measure quite the same thing.** The boat hears the start of clicking, a tag whole dives. Over the 21 tag days these two paces go together by 0.61. The plan took them for one. The agent that wrote the second program pointed this out.
- **Read like the boat, over the first 90 s of each dive, the tags leave it open** (score 0.00, p .39). Such short openings are too unsteady to say more.
- **Neither source gives a NO alone,** and without one of two whales out of 12 the limit is 2.5 to 4%.

## What this does not say

- **It does not say that whales have no pace of their own.** A share of a half would be missed in about half of all tries.
- It is about the middle pace. The way a whale changes its pace, or the sound of its clicks, was not tested.
- Twelve whales off Dominica, females and young, have two dates. Only five of them wore tags on two dates. Large males may differ from them.
- Some tag wearers were named partly by the sound of their clicks.

- Families could share a pace, and a whale's state could last some days. Both could make a false yes. There is no yes here, but dates at most 7 days apart do score higher (+0.18, p .13, 31 pairs), chosen after the score.

It fits [T-1646](size-pace.md), where body size did not set the pace inside a family, and [the pace of the hour](../../discoveries/pace-of-the-hour.md), where whales heard at once click alike.

## Corrections to the plan

- It does not say that the tag of 13 May 2016 was read from its clean list, `sw16_134ad`. The program does. With the full list the score is −0.14, p .92 ([output](../../experiments/own-pace/after.txt)).
- Its table gives a pace that is wholly the whale's own 80%. That was 600 made-up studies. With 3,600 it is 84% (same output).

## Next

Compare like with like: whole dives with whole dives, on more whales with two tags. And what in the day sets the pace? On the tags, forecast a hunt's pace from depth, hour and the hunt before, then ask whether the name of the whale adds anything. More whales with two tags would settle a share of a half.
