# T-1643 · Does a whale go down again sooner when its companion has been feeding a lot?

**Not supported.** A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. Between hunts it falls silent, comes up and breathes.
We asked if a whale cuts that pause short when the companion tagged near it has just made more buzzes than usual.

- With the listener's own buzzes and the length of its own hunt in the model, the pause did not change: **−0.5%** per usual spread of the companion's buzzes.
  Shuffling the listener's hunts gives −6% to +6% in 90% of cases, p = .47.
- **Pauses 7% shorter or more, about a minute of 14, are excluded** at 5% one-sided. This is not only a lack of data.
- The companion's buzzes made **after** the listener had gone down again did no worse (−3%).

@kateryna-che · [#1643](https://github.com/DenisSergeevitch/whales2human/pull/1643) · 22 December 2026 · exploratory: every date was used in this project before. Question, plan, both programs and the attempts to break the result by Claude (Opus 5.6) through Claude Code.
[Plan, pushed before the score](../../experiments/down-again/plan.md) (`fafa00a41`) · [full output](../../experiments/down-again/output.txt) · [replay](../../experiments/README.md#down-again). Parent: [T01](../current/dive-intention.md).

## Why we asked

[T-1445](stay-for-food.md) found that a companion's buzzes do not keep a listener **down** longer. A whale that is down has its own prey to go by.
At the end of a hunt it has to choose when to go again, and news of food next door could matter more there. The cue, the dates and the reader are those of T-1445. The outcome is new.

## The score

57 hunts of 9 listeners on four dates, from click times ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). The pause runs from the last usual click of a hunt to the first of the next, 14.2 min as a rule.
A companion's buzzes are counted against what is usual for it at the same phase of its other hunts.

| Dates | Hunts | Pause, per usual spread of the news | By chance, middle 90% | p, shorter |
| --- | ---: | ---: | ---: | ---: |
| **Four near dates, which decide** | 57 | **−0%** | −6% to +6% | **.47** |
| 2003-09-10 Mediterranean | 14 | +2% | −5% to +5% | .76 |
| 2018-05-20 Dominica | 14 | −12% | −18% to +19% | .18 |
| 2019-08-29 Norway, no sonar | 19 | −2% | −6% to +7% | .35 |
| 2021-08-03 Azores | 10 | −15% | −22% to +28% | .26 |
| Companion's buzzes after the next start, not yet heard | 56 | −3% | −7% to +8% | .24 |
| Sonar hunts kept | 67 | −2% | −5% to +5% | .30 |
| Next starts not beside clicks listed twice | 48 | +2% | −7% to +8% | .66 |
| Last 20 min of the hunt only | 41 | +0% | −5% to +5% | .49 |
| Eight other dates, by gaps in clicking instead of buzzes | 83 | −0% | −6% to +7% | .50 |

All three planned conditions failed: p, the sign without any one date (+1% without Dominica), and beating the unheard buzzes.
For a hunt left out, the listener's own history misses the log pause by .219 and by .225 with the news added.
The far pair kept 8 hunts, too few to score. The plan said a pause 10% shorter would be found in 84% of made-up worlds.

## Trying to break the "no"

Chosen after the score, in [checks.py](../../experiments/down-again/checks.py).

- **Other choices.** Without the two pauses cut at an hour −1%, without hunt length −1%, without the listener's own buzzes +1%, plain buzz rates −2%, the whole hunt −1%. Ranks lean furthest: −4%, p .23.
- **Without any one listener:** −2% to +1%, p .36 to .55.
- **One whale leans our way.** 140b alone gives −33% on eight hunts, its companion 140a −1%. Eight hunts and three slopes cannot carry a claim.
- **Companion's clock moved by 1 to 4 hours:** 26 worlds, middle 90% −5% to +7%. The true clock is an ordinary one.
- **Recount.** [recount.py](../../experiments/down-again/recount.py) was written from the plan and shares no code with the scorer. Same 57 hunts, same slope (−0.0034 log units per buzz in ten minutes), p .46. The same agent wrote both.

## A lead, not a finding

After more buzzes of its **own**, a listener paused **9% longer** (two-sided p .043, a planned side row, one of about twenty). Without Norway it is +6%, one-sided p .16. It concerns one whale and says nothing about listening.

## Dropped before scoring

We first wanted to test if a whale moves its next hunt **toward the depth** of a companion that fed well. Companions already hunt within 8% of each other's depth (median), so there is little distance to close.
[A run on dealt counts](../../experiments/down-again/depth_first_try.py) showed that even full copying would be found in 19% of worlds. It was never scored. Whoever takes it up needs pairs that hunt at different depths.

## What this does not say

- **Nobody measured that a buzz reached the listener.** Buzzes are fainter than usual clicks. A whale may ignore the news or never hear it.
- The limit of 7% holds for one steady shift across these nine whales. A reaction of a few whales, or only to a rare rich hunt, could hide.
- The pause starts at the last click and not at the surface. It includes the way up and the silent start of the way down.
- Buzzes that the companion makes while the listener is already at the surface are not the cue here.
- A buzz is an attempt, not a catch.

## What would settle it

New near pairs whose tags carry sound, with the companion's buzzes marked as received or not on the listener's own tag. Then compare pauses after heard and unheard buzzes of the same companion.

Data: click times from [Marques et al., S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), baseline minutes from [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) and [Isojunno et al., S148M](../../SOURCES.md#s148m-norwegian-minute-records). No source rows published.
