# T-1931 · A whale's next dive was not shown to go towards the depth at which its companion has just hunted

**Not shown.** Before a dive, the depth of the dive that a companion had just finished within 5 km did not help to tell how deep the whale would hunt next: it went +2% of the way (423 dives, 8 whales, p = .48).
**The test could have seen it.** Going a fifth of the way to the companion's depth would always have been found, a tenth in about 70% of tries, a twentieth in 33%. So a weak pull stays possible.
**In the same dive the depths do go together,** by the same measure: 25% of the way, p = .0005. So what brings two companions to one depth acts during the dive, or just before both go down. The likeness falls with distance: 33% of the way within 1 km, 23% at 1 to 5 km, 4% at 5 to 20 km. A local patch of prey would do that too.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/catch-up/plan.md) · [output](../../experiments/catch-up/output.txt) · [replay](../../experiments/README.md#catch-up)

## Why this question

Close companions hunt a little nearer in depth in the same dive than in neighbouring dives ([T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566), open). One patch of food would explain it. So would a whale that learns from the other where the food is. In that case the next dive should follow. [T-1528](same-depth.md) named this as the better test.

## The test

Depth and GPS of the Gulf of California ([S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), Irvine et al. 2019, CC0), no sound. The forecast of the next hunting depth knows the whale's own last dive, the mean of its last three, and its usual level. Then the nearest companion's last finished dive is added. Chance: the companion's depths are moved along its own dives by five places or more.

| Companion's dive | Goes this far of the way | Partial r | By chance, 95% up to | p | Dives |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The last one it finished, within 5 km (decides)** | **+2%** | +0.025 | +0.098 | **.48** | 423 |
| The one of the same time (yardstick) | +25% | +0.290 | +0.082 | .0005 | 372 |
| Finished, companion within 1 km | +5% | +0.045 | +0.171 | .42 | 175 |
| Finished within the last 20 minutes | +8% | +0.080 | +0.117 | .19 | 275 |
| After a jump of the companion by over 100 m | +7% | +0.100 | +0.164 | .20 | 137 |
| Finished, companion 20 to 300 km away | +1% | +0.007 | +0.095 | .35 | 264 |

## Checks

- Without any one whale: p from .15 to .79. No single whale follows clearly. The nearest is 4400837 (+22%, p = .051, 78 dives), one of five scored. 4405883 has a larger weight and less certainty (+37%, p = .26).
- Dives from 100 m, depth in metres, other bounds of the bottom: p from .28 to .61. Dives below 300 m give +9%, p = .037. That is one of 25 side checks and what luck gives.
- A second program with ranks, sharing no code and drawing its chance from other dives of the same companion within three hours: +0.19 against +0.21 by chance, p = .80. The high level by chance shows how much two whales share over hours, without any following. This program finds a tenth of the way in all of 100 tries.

- **Power checked again** after an internal review ([review.py](../../experiments/catch-up/review.py)): the following was planted in the table of dives in true order, with each whale's own past worked out anew. A tenth is found in 70%.

## What this means for the question of the project

- For the next dive of a companion, **the depth of a finished dive is no strong cue.** After the other had hunted 100 m deeper, the whale was not shown to go there next.
- It leaves the time in which both are down, or the minutes at the surface before both leave.
- It fits [T-1540](dive-in-turns.md) and the hourly results of the same tracks: companions act at the same time, and one does not lead the other by a step.

## Limits

- One sea, 2007, two groups. The pair 4405883 and 4405910 gives 158 of the 423 dives.
- These records were used before for the depths of dives in the same minute.
- No sound: a whale may have been told and stayed where it was.
- An average can hide rare cases. A whale that follows fully in a tenth of its dives would be missed in about a third of tries, in a fifth of its dives hardly ever.
- Both programs were written by the same agent.
