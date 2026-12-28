# T-3210 · Descent pace did not improve the same dive's ascent forecast

26 December 2026 · @SeiOkami with OpenAI Codex · [#3210](https://github.com/DenisSergeevitch/whales2human/pull/3210) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/4f3e6bbcddc661727455eb8939c9e1b6d811006a/experiments/recheck-ascent-transit-history/plan.md)

Adding the time a whale took to descend from 100 to 200 m raised its forecast error for ascending from 200 to 100 m from **2.696148 to 2.730991 s**. That is a decline of 0.034843 s against the planned improvement of 2 s. The 43 scored dives crossed 11 reused Dominica dates in five connected groups. The baseline used ascent velocities over 30 and 60 s, elapsed dive time, deepest pressure measured so far and the preceding dive's ascent and descent transit times. The added predictor was this dive's descent time minus the previous one.

The model with the extra input improved 23 forecasts and worsened 20, with six of eleven date means improving. The extra coefficient was positive in one of five folds. Omitting any one group from the score made the gain range from −0.067606 to −0.014230 s. Those deletions describe influence in the reused panel. The folds share training records. Of 76 deep excursions, 12 were first excursions, ten did not meet the issue rule, and 11 did not have eligible history. All 43 forecasts issued had observed 100 m follow-up within the horizon, so zero were clipped or censored.

| Held-out group | Dives | Baseline MAE (s) | Added descent MAE (s) |
| --- | ---: | ---: | ---: |
| A | 7 | 4.026049 | 4.123871 |
| B | 10 | 2.153109 | 2.176404 |
| C | 9 | 2.697014 | 2.824617 |
| D | 13 | 2.225706 | 2.173181 |
| E | 4 | 3.075057 | 3.095170 |
| Mean across dates | 43 | 2.696148 | 2.730991 |

Group D contributed the most dives and benefited. Among the four 061 dives in group A, error rose from 6.226298 to 6.679298 s. On the 32 dives with two qualifying previous excursions, error was 3.551403 s for baseline alone, 3.634144 s after adding the current difference and 3.849499 s when adding the difference between the two earlier descents. The displaced comparison does not change the primary decision.

## Replay and scope

The [scorer](../../experiments/recheck-ascent-transit-history/score.py) verifies the twelve S06 MAT files and release inventory against the pinned base. The [checker](../../experiments/recheck-ascent-transit-history/check.py) independently counts excursions with a chronological scalar scan and fits the models with an augmented least-squares system. Both recover all 76 excursion decisions, all 43 primary and 32 displaced forecasts, and the same errors within 1e-9 s. The checker also reconstructs 64 pressure issue prefixes, including opportunities without eligible history. Use the group assignments in the plan. Model training holds out each connected group. S19A contributed wearer metadata during planning.

```sh
python -I experiments/recheck-ascent-transit-history/score.py S06_DIR
python -I experiments/recheck-ascent-transit-history/check.py S06_DIR
```

To reproduce the full case and miss list, add `--cases PRIVATE_CASES_JSON` to the first command. Each scored event records actual time and both predicted times, in baseline then augmented order. A miss relative to baseline is an event where the absolute error of the second prediction exceeds the first. The same file lists every exclusion and gives the corresponding source file and sample indices. Keep it local.

The result challenges this specific fixed increment on attached, covered dives in the 12-tag subset of [#2074](https://github.com/DenisSergeevitch/whales2human/pull/2074). It leaves open whether effort or transit mechanics couple the two phases. Unknown repeat wearers and unrecorded pressure gaps remain possible. A new test could use independently identified wearers with continuous pressure and directly measured stroke effort in both directions. Pressure comes from Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [S06 v2](../../SOURCES.md#s06-depth-and-posture), gathered with the Dominica Sperm Whale Project, CC BY 4.0. Wearer links use Assayag, Gero, Paradise and Diamant, [S19A](../../SOURCES.md#s19a-retagged-deployment), and [#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858).
