# T-1656 · Is a whale's rest shorter while its companion hunts below?

**Not repeated on four new whales.** [T-1326](companion-wait.md) found that a whale rests 1.2 minutes *less* at the surface when its companion still clicks below, and called it a lead.
Four close companions in the Gulf of California rested **0.2 minutes more** (95% range −0.5 to +0.9, p = .58 in both comparisons). A rest is about six to nine minutes long.

- **This test could have seen it.** With 222 rests and three times the weight of T-1326, a change of −1.2 minutes is found in 85% of made-up worlds. It lies outside our range.
- **It does not refute the old numbers.** T-1326 gave −2.0 to −0.3. The two ranges still share −0.5 to −0.3, so a very small shortening stays possible.
- **There is no sound in this archive.** We read from depth when a companion was in the part of a dive where such whales click. On T-1326's own dates that rule gives back its lead ([below](#did-we-lose-it-by-reading-depth)).

@kateryna-che · [#1656](https://github.com/DenisSergeevitch/whales2human/pull/1656) · 22 December 2026. Question, plan, programs and attempts to break the result by Claude (Opus 5.6) through Claude Code.
[Plan, pushed before the score](../../experiments/shorter-rest/plan.md) (`642bd7d5c`) · [full output](../../experiments/shorter-rest/output.txt) · [replay](../../experiments/README.md#shorter-rest). Parent: [T01](../current/dive-intention.md).

## Why we asked

If hearing a companion hunt sends a whale down sooner, that is a sound that predicts another whale's next move. T-1326 wrote that its ten dates are used up for this question and asked for new dates with a depth record on both whales.
[Irvine et al. 2019](https://doi.org/10.5441/001/1.rj857167) has them: depth once a second from four whales tagged close together on 27 March 2007. The scorer of T-1326 is called unchanged.

## The score

Take two rests by one whale, begun with different shares of its three companions hunting. How often is the one with more hunting the longer?

| | Rests | Share | Chance | p, own rests turned / clock moved | Minutes added by hunting companions |
| --- | ---: | ---: | ---: | ---: | ---: |
| T-1326, ten dates | 165 | .35 | .52 | .009 / .018 | −1.2 (−2.0 to −0.3) |
| **Four new whales** | **222** | **.52** | **.50** | **.58 / .58** | **+0.2 (−0.5 to +0.9)** |

| Whale | Rests | Share alone | p | Share without it |
| --- | ---: | ---: | ---: | ---: |
| 4400837 | 72 | .49 | .80 / .89 | .53 |
| 4405841 | 75 | .53 | .68 / .70 | .52 |
| 4405843 | 21 | .31 | .14 / .057 | .54 |
| 4405963 | 54 | .64 | .078 / .059 | .48 |

**The whales do not agree.** 4405843 leans the way of T-1326, 4405963 the other way. Neither is clear on its own.

**A companion hunting against one climbing.** The sound stops at once when a whale starts up, while the timing changes only by minutes. This was the check in T-1326 that spoke for the clicks (.33). Here it is .52 (chance .50, p = .70).

All other planned checks lie between .48 and .53, with p at least .26: rests after hunts of like length, up to 18.2 minutes, from hour 6, any companion against none, and other limits for hunting and for the surface.

## Did we lose it by reading depth?

This is the strongest objection, so we put the same depth rule to T-1326's own dates, with its rests left as they were.

| Companion on the ten old dates read from | Share (chance) | p | Minutes |
| --- | ---: | ---: | ---: |
| its clicks, as T-1326 | .35 (.52) | .009 / .020 | −1.2 (−2.0 to −0.4) |
| the depth rule used here | .37 (.53) | .016 / .042 | −1.1 (−1.8 to −0.1) |

The two readings agree in 108 of 114 rests. **So the rule for the companion did not hide the lead.**

**What may have made it.** T-1326 timed the *listener's* rests from its clicks and noted that this makes rests beside clicking companions 0.7 minutes too short.
With depth for both whales it had +0.3 minutes (−1.5 to +1.6), on 43 pairs of rests. We read all rests from depth and find +0.2 with a range half as wide. This fits an error of the click lists. It does not prove one: these are other whales in another sea.

## Trying to break the "no"

Chosen after the score, in [checks.py](../../experiments/shorter-rest/checks.py).

- **A planted lead comes out.** With 1.2 minutes taken from the real rests beside hunting companions the same program says −1.0 (p = .008 in both).
- **Each companion alone:** twelve pairs from −1.7 to +1.2 minutes. One of 12 has p ≤ .05 in both comparisons (.039 and .014), and it points *against* the lead.
- **Without rests begun within 1, 2 or 5 minutes of another whale's:** +0.2, +0.4 and −0.4, p at least .34.
- **Recount.** [recount.py](../../experiments/shorter-rest/recount.py) reads the archive in its own way and shares no code with either scorer. Same 222 rests, same share (.519), p = .53 with the clock moved. The same agent wrote both.

## What this does not say

- **Not that clicks do nothing.** Nobody recorded what these whales heard. We tested the situation in which T-1326 found its difference.
- One group on three days, and the four whales are each other's companions. Think of it as one encounter.
- Distances between the whales at each rest were not used. [Irvine et al. (2017)](https://doi.org/10.1002/ece3.3322) write that three of them travelled within about 1 km of each other for two days, as quoted in #1540.
- These whales are new to this question, not to the project. [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) and [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565) found them up together and leaving within two minutes of each other more than by chance. That leaned towards a yes, and we still got a no.

## Dropped before scoring

Click lists that T-1326 did not use (sw14_106, 114, sw15_100, sw19_241, 259) weigh 7.8 together against its 24.6. Only their counts were looked at.

## What would settle it

The lead should not be carried further on click lists alone. A new test needs tags with depth *and* sound on both whales, rests timed from depth, and clicks marked as received by the listener.

Data: Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. Click times from [Marques et al., S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) for the limits of hunting and the old dates. No source rows published.
