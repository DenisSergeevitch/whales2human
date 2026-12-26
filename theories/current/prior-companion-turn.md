# T-2868 follow-up · A companion's preceding turn did not improve this two-minute forecast

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3073](https://github.com/DenisSergeevitch/whales2human/pull/3073) · [Frozen plan](../../experiments/recheck-prior-companion-turn/plan.md) · [Aggregate replay output](../../experiments/recheck-prior-companion-turn/result.json)

The past companion turn raised mean absolute error to **42.26°**, from **40.42°** with the target's movement history and the pair's older headings. An offline comparator using the companion's strictly later turn had **41.26°** error on the same 50 directed forecasts. The earlier turn lost to both on each of two previously studied Dominica dates. This fixed forecast failed. [T-2868's shared-heading result](https://github.com/DenisSergeevitch/whales2human/pull/2868) stays in place.

## What the forecast used

T-2868's exploratory forecast used the compass heading of one whale to help forecast a second whale's heading. A long-lived course can make one heading informative about another even when the next turn is unpredictable. [T-2421](course-again.md) also found that testing signed turns separately narrowed a result about course agreement. Here the score asks whether the companion's current change adds to a fixed two-minute forecast of the target's *change*. We compared it with the same update from a later, symmetrically placed companion turn after the target outcome. The later measurements were used only for comparison and for declaring the common evaluation support. Neither the target outcome nor the mirror contributes to the actual forecast score's predictors.

We measured each wearer's body heading from its own tag and kept both directions of every pair together. The baseline extrapolates half of the target's previous signed heading change and allows a quarter of the older difference between its heading and the companion's. The update adds half of the companion's latest signed turn, ending ten seconds before the prediction. Both attached tags had to stay below 100 m across the matched forecast and comparison windows. The outcome is the change from the last two-minute mean heading to the next two-minute mean heading. The forecast and weighting were fixed in plan commit [7708310b65b9e0fc0701b1e44247f5328b961f7f](https://github.com/SeiOkami/whales2human/commit/7708310b65b9e0fc0701b1e44247f5328b961f7f).

## Results

Mean absolute circular error in degrees, lower is better. Directions have equal weight within a date and dates have equal weight overall.

| Spent date | Directed forecasts | Pair opportunities | Distinct grid times | No change | Own turn | Baseline | Past companion turn | Later companion turn |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 March 2015 | 14 | 7 | 4 | 38.96° | 47.85° | 45.30° | 46.52° | 45.82° |
| 31 March 2015 | 36 | 18 | 11 | 26.17° | 32.27° | 35.53° | 37.99° | 36.70° |
| Equal dates | 50 | 25 | 15 | 32.56° | 40.06° | 40.42° | 42.26° | 41.26° |

On the 50 forecasts the past turn tied or lost to the baseline 25 times and to the later turn 26 times, with 32 losing or tying at least one. Both directions improved against both comparators for the 061a/b pair alone. Neither date passed when its two pairs were weighted equally. The direction-level scores are in the aggregate output.

Of 146 pair grid slots, 110 failed issue screens, mostly because one tag was at 100 m or shallower. Three more failed outcome coverage. Keeping all 66 directed forecasts with covered outcomes gives **49.02°** with the past companion turn and **42.25°** without it. The later-turn check excludes eight of the 33 pair opportunities, leaving 25. The third-tag check loses two more.

- **Another measure of shared movement.** On 46 directed forecasts with a third tag's prior turn, the common-movement baseline gave **42.53°**, the past-turn update **44.11°**, and the later comparator **41.74°**. The prior update improved on the common-movement baseline by 0.72° on 31 March only, and was still 2.35° worse than the later comparator there. We used only the third tag's guarded past.
- **Clock uncertainty.** All nine shifts of the two nonfocal clocks by −5, 0 or +5 seconds retained the same 50 matched forecasts. The past-turn update was worse than the baseline at all shifts on both dates. The comparison with the later turn ranged from 0.32° better to 1.86° worse on 2 March and from 0.53° to 2.13° worse on 31 March.
- **Sensor orientation.** On 48 common-support forecasts, applying the published T-2647 offline repair gave **46.71°** for past, **41.56°** for baseline and **39.72°** for later. With the released headings on those same opportunities the three losses were **44.94°**, **41.68°** and **40.86°**. We excluded spans crossing a selected calibration edge in both runs.
- **Influence of a dive.** Removing both 061a dives that bracket the reorientation known from T-2868 leaves one forecast per direction. All four forecasts together favor the past-turn update by 2.06° over baseline and 4.35° over the later comparator, but fall below the frozen support rule. On 31 March, dropping one of five represented deep bouts changes the prior update from a loss to a win against both comparators. Across those five omissions the past-versus-later advantage ranges from −4.98° to +4.42°.

The two dates include different views of the same encounters, and a single bout can change the verdict for one date. A small lead or a lead detectable by another forecast remains open. Heading measures which way a whale's body points. The records do not identify a sound, direct arrival, or interaction that could account for a turn. A next test would use new paired tags with independently checked clocks and frames, several deep bouts per date, and a prior-movement baseline tested before examining the held-out turns.

## Replay

From the repository root with Python 3.11+, NumPy, SciPy and the six original [S06 v2](../../SOURCES.md#s06-depth-and-posture) MAT files named and pinned in the plan. This run used Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. Keep the source directory and any optional misses file outside the worktree. The scorer uses the published S06 depth and tag-off reader and reads the published frame calibration table from pinned Git history. The checker shares these input calibrations, then independently reconstructs opportunity windows and all circular forecast losses. It checks the aggregate file and prints 66 outcome-covered, 50 matched and 46 trio forecasts.

```sh
python -I experiments/recheck-prior-companion-turn/score.py "$D/S06"
python -I experiments/recheck-prior-companion-turn/check.py "$D/S06"
```

To recover local case locators and misses, add --misses with a private output filename to the score command. The checked-in output has only aggregate results. S06 is credited to Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, with field work by the Dominica Sperm Whale Project. The dataset is CC BY 4.0. The clock offsets come from @vectorvp's photo alignment in [#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858).
