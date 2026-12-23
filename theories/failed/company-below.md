# T-1642 · Does a hunting whale stay down longer once a companion starts to click below?

**Not shown, and the lead did not repeat on whales of another sea.** On 11 dates a hunt lasted 1.25 minutes longer once a companion began to click below (76 cases, p = .006). By the rule we wrote down that was no lead on the clicks: compared from ten minutes *before* them, the hunt was already long (+0.68 minutes, p = .048).

**A sharper look, chosen after the score, raised a hope.** Few hunts ended in the ten minutes after the companion's first click, 20 against 28.7 expected, and the usual number in the ten minutes before.
**We froze that and tried it on four whales of the Gulf of California.** There 100 hunts ended in the ten minutes after, against 95.0 expected (p = .70). The test would have found an effect of the first size in 97% of tries. The lead is withdrawn.

@kateryna-che · [#1642](https://github.com/DenisSergeevitch/whales2human/pull/1642) · 22 December 2026 · exploratory, on reused dates. Question, plan, scoring and recount by Claude (Opus 5.6) through Claude Code
· [plan, public before the score](../../experiments/company-below/plan.md) · [output](../../experiments/company-below/output.txt) · [second plan, public before its score](../../experiments/company-below/plan-other-sea.md) · [its output](../../experiments/company-below/other-sea-output.txt) · [replay](../../experiments/README.md#company-below)

## Why we asked

[T-1229](../current/companion-stop.md) looked at the moment a companion falls silent and found a weak hint that the other whale then ends its hunt sooner. If company matters, its beginning should matter as well.

## The planned test

The caller is a tagged whale whose hunt begins with a first click after eight silent minutes. The listener is a second tagged whale, at least five minutes into its own hunt. Its hunt is compared with its *other* hunts of that day that lasted at least as long,
because a long hunt has more room for a companion to begin. Chance deals each whale's hunts out again over its own start times.

| | Cases | Longer by | Chance, 5 to 95% | One-sided p |
| --- | ---: | ---: | ---: | ---: |
| **Planned score** | 76 | **+1.25 min** | −0.77 to +0.82 | **.006** |
| From 10 min before the companion's start | 61 | +0.68 min | −0.64 to +0.67 | .048 |
| Measured clocks only | 55 | +1.33 min | −0.95 to +1.04 | .018 |
| Own hunts rotated, not dealt | 76 | +1.25 min | −0.80 to +0.83 | .005 |
| Doubtful starts kept | 84 | +0.93 min | −0.73 to +0.79 | .027 |

Without any one date it stays between +0.70 and +1.55 minutes, p at most .043. The largest share comes from 11 September 2002, with 4 cases at +11 minutes.
**No single date is clear by itself.** Eight of eleven lean to longer.

**Our second row was a poor judge.** A hunt that is prolonged by the companion is also long when measured from ten minutes earlier. So this row can be positive in both explanations. We saw that only after the score, and keep the verdict of the rule.

## Before and after, chosen after the score

Here a hunt counts only if it *ends* inside the window. Nothing that happens later can leak back.

| Window around the companion's first click | Hunts that ended | Expected from the whale's own hunts | p for fewer |
| --- | ---: | ---: | ---: |
| −20 to −10 min | 21 | 15.8 | .96 |
| −10 to 0 min | 17 | 16.2 | .59 |
| **0 to +10 min** | **20** | **28.7** | **.005** |
| +10 to +20 min | 27 | 26.7 | .53 |
| +20 to +40 min | 25 | 30.4 | .08 |

The step from before to after has p = .02 to .03. With windows of 5, 15 and 20 minutes it has p = .14, .006 and .014. Without any one date it lies between .012 and .092.
It is seen on the measured clocks (13 against 21.4 after, p = .005) and not on the two Azores dates of 2010, whose clocks are printed to the minute (7 against 7.3).

## Trying to break it

- **The companion's clicks on the listener's tag** could make its hunt look longer. If each hunt ends at the last click below 200 or 300 m instead, the result is +1.37 and +1.40 minutes (p = .002, .001). Hunts that end beside clicks listed on both tags were left out from the start.
- **Another kind of chance.** With the companion's clock moved by 10 to 120 minutes, as in T-1229, the mean is −0.10 minutes and p = .004.
- **Every date the same.** +2.77 minutes, p = .02 when the sign of whole dates is turned.
- **Separate recount.** A second program that shares no code gives 76 cases, +1.25 minutes (p = .004), +0.68 (p = .043), and the same 17 against 16.2 and 20 against 28.7.

## The lead on other whales: not repeated

[Irvine, Mate, Palacios and Follett](https://doi.org/10.5441/001/1.rj857167) tagged four sperm whales in the Gulf of California on 27 March 2007. Three travelled within about 1 km of each other for two days. We used the [table of their 252 deep dives](../../experiments/company-below/dives.csv) that @Danikanik made in [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540).
There is no sound, so the first and last click are placed by the usual delay after leaving and before reaching the surface.

| 10 minutes around the start of a companion's hunt | Hunts that ended | Expected from the whale's own hunts | One-sided p for fewer |
| --- | ---: | ---: | ---: |
| First data, before | 17 | 16.2 | .59 |
| First data, after | **20** | **28.7** | .005 |
| New whales, before | 101 | 88.8 | |
| **New whales, after (decides)** | **100** | **95.0** | **.70** |
| **New whales, drop from before to after (decides)** | | | **.31** |

- **No planned variant brings it back.** Windows of 5 and 7.5 minutes, from hour 3, 12 or 24, other delays, the clock from leaving the surface, without any one whale: p for fewer after between .42 and .85. Whole records slid by up to 40 minutes give .56.
- **A separate recount** that shares no code gives the same 101 against 88.8 and 100 against 95.0.
- **A real difference between the seas is not excluded.** These hunts are shorter, 14 to 30 minutes in the middle case. It is one group on one occasion, and without sound we test the timing only. But a lead picked after the score that fails its first fresh test has nothing left to stand on.

## What this cannot say

- **Who adjusts to whom.** The companion chose when to go down, minutes before its first click. If whales wait at the surface for one that is about to come up, few hunts end just after a companion's start, and no listener has to react. We cannot separate this here.
- **That the clicks were heard,** or that they mean anything. Seeing or meeting the companion would look the same.
- The before and after table was chosen after the score, on dates used many times here. Its p values are too kind.

**Depth on the first dates could not separate the two readings** of the lead, a listener that stays or a companion that waits. Between leaving the surface and the first click 1 hunt ended where 0.6 was expected ([output](../../experiments/company-below/departure-output.txt)).

## What is left

The planned result, hunts 1.25 minutes longer, stands on its 11 dates as it was scored. It needs no answer to the clicks, and nothing here makes it a signal. We would not spend new tags on it.

Data: click times and depths from [Marques et al., S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), and the original tag teams named there, including the Dominica Sperm Whale Project. Dives of the second test from Irvine et al. 2019 (CC0). Depth from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0). No source rows published.
