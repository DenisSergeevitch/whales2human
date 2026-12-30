# T-1613 · Ten-second turns after both S06 repairs

@SeiOkami with Codex · 29 December 2026 · [#4836](https://github.com/DenisSergeevitch/whales2human/pull/4836) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b953f7377cfb5ffc6962d14d63cc1916389269fd/experiments/compass-stay-turns/plan.md)

After the compass repair, adding a fixed posture frame changed whether the measured turn exceeded 10° in 388/1,307 windows (29.7%) on 16 April 2014 and 262/1,540 (17.0%) on 24 April. Both cross the planned 5% sensitivity threshold. The published-to-compass-only comparison switched 575/1,307 (44.0%) and 742/1,540 (48.2%), respectively.

| Date and tag | Eligible | Median degrees, published / posture / compass / both | Over 10°, published / posture / compass / both | Compass to both, removed / added |
| --- | ---: | --- | --- | --- |
| 16 April 2014 · 106b | 1,307 | 20.93 / 19.32 / 9.59 / 7.33 | 969 / 929 / 630 / 482 | 268 / 120 |
| 24 April 2014 · 114b | 1,540 | 20.50 / 22.45 / 9.03 / 7.60 | 1,133 / 1,169 / 709 / 599 | 186 / 76 |

The 10 Hz start grid gave 38,365/131,013 (29.3%) and 26,954/154,897 (17.4%). These windows overlap. Blaming either sensor gave identical absolute-turn counts on both grids. The principal grid excluded 316 and 99 windows by stay, 1,380 and 289 by depth and 208 and 407 by pitch, in date order. No eligible window was lost for nonfinite heading. Each date individually exceeds the tolerance. The 196 switches toward larger turns across the two dates show why the drop in medians cannot account for every window.

The smaller turns after compass repair in [#1613](../../discoveries/compass-repair.md) persist in the narrower within-stay sample. Both calibrations can change the turn label, and the audit cannot determine which label corresponds to the whale's actual heading. [#2647](../../discoveries/drifting-posture.md) supplies the fixed frames. The two dates are reused and their windows do not support a population interval. An independent heading reference over stable stays, such as synchronized external tracking with body-axis observations, could identify which calibration is closer.

## Replay

Use Git with the plan's base object available, Python 3.11, NumPy 1.26 and SciPy 1.16. Put the two pinned .mat files from [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0) in a directory called S06_DIR. Replace S06_DIR below with its path. The scorer uses the project reader's repair functions. The checker separately constructs the sensor bases, projects onto the horizontal plane and uses the dot product to recover absolute turns. It checks screening totals, median angles, threshold counts and paired switches for each date and grid.

```sh
python -I experiments/compass-stay-turns/score.py S06_DIR
python -I experiments/compass-stay-turns/check.py S06_DIR
```

Expect the four checks to agree, with 388 and 262 switches on the primary grid and 38,365 and 26,954 on the 10 Hz grid. The first scorer launch stopped before reading movement values because the stay table was absent from the sparse checkout. The fix reads that same pinned table directly from Git.
