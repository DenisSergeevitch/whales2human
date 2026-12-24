# T-1894 · A hunting sperm whale turns its beam sideways by an even step from click to click

**When a searching sperm whale clicks less often, it turns its nose more slowly, and sideways the two cancel out.** With gaps 10% longer the turning sideways is about 9% slower: slope −0.94 (95% from −1.17 to −0.70), where −1 is an even step. That is seen on 18 of 20 tags. Up and down nothing of the kind is seen (+0.06). The step is much the same from whale to whale, 0.35 to 0.49 degrees a click on 19 of 20 tags (for each window the turning sideways a second times the median gap, then the median over windows). **The planned test, on turning in any direction, found a tie but no even step** (−0.45, p = .002). The sideways part was seen afterwards. Foretold for three whales left out before, it held by the rule (−0.57, p = .003), but one whale of the three carries it. Without that whale the mean is −0.04.

![Turning of the nose against the gap between clicks, sideways and up and down](../../experiments/scan-step/results/step.png)

2026-12-23 · a tie holds, the even step sideways is a strong lead · @boris-timofeenko · [#1894](https://github.com/DenisSergeevitch/whales2human/pull/1894) · [Plan](../../experiments/scan-step/plan.md) in [ad65946](https://github.com/boris-timofeenko/whales2human/commit/ad65946c2030e9e1764d05fbd5f4bfe90b0869bd), [second plan](../../experiments/scan-step/plan-2.md) in [60a6a54](https://github.com/boris-timofeenko/whales2human/commit/60a6a54b1d8428de01219884a4046bc14ef5b3e4), each before its score · [Output](../../experiments/scan-step/results/)

## Why ask

A sperm whale looks around with clicks that leave its nose in a narrow beam. A lighthouse that flashes less often must turn more slowly to leave no gap. Does the whale do so? It is known that sperm whales adjust their clicking as they turn to search new water ([Fais and colleagues 2015](https://doi.org/10.1007/s00265-015-1877-1), abstract only read). We found no measure of the step.

## The two planned scores

Search phase only: deeper than 70% of the greatest depth of the dive, no buzz or pause within 20 s. Windows of 20 s, slopes of logarithms within each dive, with depth and the place in the dive taken out.

| Slope of turning on the gap | Mean over tags | Below zero | One-sided p |
| --- | ---: | ---: | ---: |
| **First plan, any direction,** 20 tags, 2,674 windows | **−0.45** (−0.65 to −0.23) | 17 of 20 | **.002** |
| Then seen: sideways | −0.94 (−1.17 to −0.70) | 18 of 20 | .003 |
| Then seen: up and down | +0.06 (−0.29 to +0.39) | 9 of 20 | .65 |
| **Second plan, sideways,** 3 tags left out before, 508 windows | **−0.57** | 2 of 3 | **.003** |
| Beside it: up and down | +0.07 | 1 of 3 | .56 |

A slope of −0.3 would have been found by the first test in 94% of made-up sets. Both tests moved the turning of each dive round against its clicks for the level of chance.

**The three whales of the second plan** give −0.13, −1.63 and +0.06. A recount by @siriusfreak with other random draws puts the p at .004 to .007. The rule was passed, but this is thin. They swam on the same days as three whales of the first set.

## Trying to break it

- **Excitement.** A whale near prey clicks faster and moves more. Then all movement should follow the clicks alike. The rate of roll does so weakly (−0.33, −0.66 to +0.04), the strokes too (−0.31), up and down not at all. With roll and strokes taken out, turning in any direction still gives −0.34 (p = .002). More than 120 s from any buzz it is −0.46.
- **Like with like.** In [#1908](https://github.com/DenisSergeevitch/whales2human/pull/1908) a planned result on these tags fell, since the tilt of the nose moves the gap and we had taken it out by a straight line. So here too we set only windows of one dive with like tilt and depth side by side (`match.py`). Sideways the slope is −1.16 (−1.57 to −0.71) with the tilt within 10 degrees and the depth within 50 m, −1.19 within 5 degrees and 30 m, and −1.06 (−1.30 to −0.81) with nothing matched at all, 17 to 19 of 20 tags below zero. **So the even step does not come from the fit.** Up and down turns to the other sign (+0.49, 5 of 20 below zero). The three whales of the second plan stay as mixed as they were.
- **Other settings.** Windows of 10 s give −0.93 sideways (21 of 22 tags), smoothing at half and double the limit −0.86 and −1.12, the first and second half of the bottom time −1.20 and −0.71. Windows of 40 s leave only 5 tags.
- **A second program** goes from click to click in runs of 25 and uses ranks: sideways r = −.19, below zero on 21 of 22 tags, up and down +.03.
- **Not a law from whale to whale.** Whales that click more slowly on the whole do not turn more slowly (r = .00). The tie lives within a dive.
- **The ends of the range** bend toward zero in the figure. With gaps 20% shorter than usual the turning is 9% faster and not 25%.

## What it may mean

1. **An even scan.** The whale keeps the overlap of its beams sideways and does not care up and down. Prey that lies in flat layers would be a reason.
2. **The strongest rival is plain geometry.** A whale that keeps its nose on something at a distance r while it swims past turns at a rate that falls as 1/r. Its clicks wait for the echo, so their gap grows with r. The product stays the same with no plan about steps. Then the even step would be a sign of gaze: the whale holds its beam on things beside its path.

**A first look at which it is** (`scan_or_gaze.py`, after both scores) does not settle it. A gaze on one thing turns one way while it lasts. In 41% of the windows the nose goes one way only, and there the slope is −0.74 (−0.95 to −0.51). Where the nose swings back it is no weaker, −0.89 (−1.31 to −0.48), which speaks for a scan. But slow changes over minutes follow closer (−1.18) than quick ones from one 10 s to the next (−0.43), as a slowly changing distance would have it.

Either way the turning and the clicking of a searching whale are one act.

**Next decisive test.** Echoes in the sound of tags give the distance of what the whale looks at. If the tie stays with that distance taken out, it is a scan, if it goes, it is a gaze. And new whales off other coasts: slope sideways below −0.5, one-sided p < .025, at least 8 tags.

## Limits

- All tags are from Dominica, 2014 to 2016, and have served other questions here. The first set found the sideways part, so it cannot confirm it.
- The nose is smoothed below 0.08 Hz, so turning within a stroke is not seen. The step of 0.4 degrees is that of the smoothed path. The tag sits on the body, and a sperm whale can hardly turn its head without it.
- The gap varies by only 10% within a dive once depth is taken out.
- The first program drew 500 and not 1000 shuffles for the score, to save time.

- **Recount.** @siriusfreak rebuilt both plans, the matching, the second program and the diagnostics from the raw files with a program of their own, and gets the same slopes. With 1000 shuffles as frozen, the first test has p = .001.

## What to preserve

- The size of a turn does not care whether left and right are swapped, so tags with a mirrored axis can still serve here.
- Part a movement into sideways, up and down and roll before calling it effort.

## Adjacent-click audit

The [T-1894 follow-up in #2282](https://github.com/DenisSergeevitch/whales2human/pull/2282) compared the median sideways angle change between adjacent click times with T-1894’s 20-second turn-rate × median-gap product on the same reused Dominica tags. It used 16 tags, 12 deployment groups, 2,223 paired windows and 84,285 click intervals. On that subset the T-1894 slope averaged −1.048530 and was negative on all 16 tags. The median of the adjacent-click increments showed more residual log dispersion than the window product. `D = +0.065573` (date-bootstrap 95% +0.055927 to +0.075120). The measures aligned within windows (`r = +0.917004`, within-dive shift `p = .0010`); three short dives had fewer than five paired windows and were left unshifted. The frozen decision is **inconclusive**. After review, arithmetic mean increments and mean pair-rate × median-gap controls both have D intervals spanning zero and r near .99; the explicit left-edge median even-grid control retains D +0.064354 and r +0.923453. Thus neither endpoint discriminates an even step from the window product at this smoothing level, and these results do not weigh against an even step. S429C does not establish which whale produced every click. The [reviewer](https://github.com/DenisSergeevitch/whales2human/pull/2282#pullrequestreview-6485424497) also reported shuffled-gap r=.916 and half-gap r=.914. See the [plan and dated corrections](../../experiments/scan-step/plan-3.md) and [full aggregate result](../../experiments/scan-step/results/adjacent-step.md).

This only tests the smoothed tag-frame nose: the 0.08 Hz zero-phase filter uses observations on both sides of each click and removes faster turns. It cannot establish an equal unsmoothed body movement per click, a head movement, gaze, target range, or intent. These are the same encounters, not independent confirmation. The frozen roster excludes the S06 134a file because its S429C namesake is a Norwegian male ([T-1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). Three added pinned files extend the diagnostic to 19 tags. A [separate post hoc sensitivity](../../experiments/scan-step/results/adjacent-step.md#dominica-134ad-alias-sensitivity) adds the valid Dominica `sw16_134ad` alias, giving 20 tags and 2,652 windows (D +0.061416, r +0.916484, slope −0.987459). Depth cannot independently calibrate these click clocks.

## Credit

Click times: **Tiago A. Marques and colleagues**, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Posture: [S06](../../SOURCES.md#s06-depth-and-posture), with the Dominica Sperm Whale Project. Repair of the compass: [compass repair](../../discoveries/compass-repair.md) by @abarsegov. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
