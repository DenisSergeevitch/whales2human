# T-1710 · Feeding by one whale did not tell that a near companion would feed next

**Not shown.** Three sperm whales wore tags on one day in the Gulf of Mexico, and the distances between them are known from their clicks. After a minute in which one probably fed, a companion fed in 0.8 points more of the next three minutes than otherwise (**p = .27**). Being nearer did not help: with each halving of the distance the gain fell by 3.6 points. A gain of 6 points would have been found in about 95% of tries, in either score.

**Two hints turned up afterwards, and neither gives a cue.** In one record of feeding, near whales seem to feed at different times. In the other, whales feed at the same times. Each shows as clearly in the minutes *before* as in the minutes after. See [below](#two-records-two-pictures).

@whiterabbit74 · [#1710](https://github.com/DenisSergeevitch/whales2human/pull/1710) · 22 December 2026 · exploratory, one reused day. Question, plan, scoring and recount by Claude (Opus 5.6) through Claude Code
· [plan, public before the score](../../experiments/come-closer/plan-3.md) · [power](../../experiments/come-closer/plan-3-output.txt) · [output](../../experiments/come-closer/output-3.txt) · [checks](../../experiments/come-closer/checks-3-output.txt) · [recount](../../experiments/come-closer/recount-3-output.txt) · [replay](../../experiments/README.md#come-closer)

## Why we asked

A feeding whale may give away food to a companion that hears it, or both may hunt in one patch. Either way the companion should feed soon after, and more so the nearer it is. [T-339](buzz-copy.md) found feeding of two whales off Norway linked by the minute, resting on one date and without the distance between them. The [first look at these three whales](come-closer.md) found no drawing together after feeding.

## The test

A minute counts as feeding when the ordinary clicks pause for at least 8 or 9 seconds. Against the feeding marks on a published plot this finds 77 to 83% of the marked minutes and 11 to 18% of the others. Both whales are at 300 m or deeper throughout. Held: who is who, the companion's own feeding in the last three minutes, distance and its minutes since going deep. For chance, each whale's feeding minutes are turned round within its deep minutes, 9,999 times.

| 1,422 rows, 620 beside feeding | Companion feeds more | p, more | With each halving of distance | p, more |
| --- | ---: | ---: | ---: | ---: |
| **Next three minutes, planned** | **+.008** | **.27** | **−.036** | **.99** |
| Placebo, the three minutes before | −.004 | .57 | −.029 | .98 |
| Next minute | +.020 | .23 | −.060 | .99 |
| Next 6 min | +.026 | .029 | −.028 | .98 |

## Two records, two pictures

Everything here was chosen after the score, among some thirty variations, so its p-values are only a guide.

**From pauses: near whales feed at different times.** Measured against the usual distance of each pair, the loss is 6.0 points for each halving (either way p = .004). It stays when clicks listed on both tags are dropped (−.060), when dive phase is allowed to act with distance (−.049), and without any one hour (−.041 to −.072). It fades with stricter limits for feeding, −.031 at 12 s and −.001 at 20 s, and without whale C (−.017).

**From the plotted marks: it is not there.** Between 11:15 and 15:30 the marks give +.014 for each halving (either way p = .68). Pauses in the same hours give −.030 (p = .25). These hours are too few to settle it, but the better record of feeding does not back the hint.

**The marks have a hint of their own.** With them a companion feeds in 7.0 points more of the next three minutes (either way p = .02). It fed 6.0 points more in the three minutes *before* as well. That is what whales feeding in the same period would show. It is no sign that one tells of the other, and pauses in the same hours give −.018.

**Separate recount.** A second program with its own reading of clicks and distances and its own regression gives −.037 as planned (1,416 rows) and −.060 against the pair's usual.

## What this cannot say

- **Small gains.** One of 3 points would be missed in more than half of tries.
- **What a pause is.** About one unmarked minute in seven counts as feeding, which weakens any true link. The two records disagree within the same hours.
- **Whether the feeding was heard.** Nobody measured it at the companion.
- **Other groups.** One day, three whales, most often about a kilometre apart. Air guns ran until 14:20.

## When to ask again

On another group with buzzes marked by people and measured distances. Ask then, with a plan fixed beforehand, whether near companions feed at different times, and compare with the minutes before.

Data: distances from Mark Johnson in [Marques and Thomas, S344L](../../SOURCES.md#s344l-three-tag-distances), feeding marks from the SWSS team, [S174G](../../SOURCES.md#s174g-gulf-trio), clicks from [Marques and the tag teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), matched by @vezmenov in [#344](https://github.com/DenisSergeevitch/whales2human/pull/344). No figure or track redistributed.
