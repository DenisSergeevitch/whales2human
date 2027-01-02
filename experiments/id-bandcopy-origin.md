# The original pair gave an unusually large rejection gap

Every one of 45 alternate calibrations gave a smaller difference between rejection of synthetic mixture offers and loss of correct solo offers than 1360/1381 on the **same four test episodes**. The median paired reduction was 30.98 percentage points, ranging from 0.70 to 51.83. Seven stricter limits removed more of both kinds of offers. The other 38 removed fewer of both. The result depends on valuing the two rates equally.

## Test design

The [plan](id-bandcopy-origin-plan.md) rotates the entire calibration pair, unlike local subset averaging. Each ceiling takes the maximum of the pair's isolated template residuals. The original pair belongs to episode 1370, outside the five transfer episodes. For each alternative, both rules exclude that alternative's episode. Test pairs share no recording component with either calibration pair. Delay templates still use other clicks from each test pair, excluding the two donors. Only the residual ceiling transfers. Rejection requires a residual strictly above the ceiling.

The original 14-click ceiling of 0.032935 ranked eighth lowest among 46. Other ceilings ranged from 0.015720 to 0.899010 with median 0.125361. Of the 45 alternatives, 35 had fewer clicks and ten had more (range 8–40). None had 14, so this rotation cannot isolate sample size from recording conditions.

## Losses among prior offers

The full original run reproduced 29,027 of 35,213 mixture offers rejected, 802 of 3,213 correct solo offers lost and all 31 wrong solo offers rejected. The following percentages first average test pairs within each episode, then episodes equally. The means give each calibration episode equal weight and each pair within it equal weight. For the original ceiling the weights follow the same matched test sets.

| Folds | Calibration | Mixtures rejected | Correct solos lost | Gap in points |
|---|---|---:|---:|---:|
| All | Original | 79.93 | 27.64 | 52.29 |
| All | Rotated | 46.48 | 18.44 | 28.04 |
| Both solos correct | Original | 80.69 | 32.68 | 48.01 |
| Both solos correct | Rotated | 47.12 | 21.93 | 25.20 |

Across individual sources the mixture rejection rate ranged from 0.027% to 98.48% (median 30.78%) and correct solo loss from zero to 59.16% (median 8.93%). Giving all calibration pairs equal weight reduced the gap by 29.89 points on average. Restricting to folds with both solos correct kept all 45 paired differences negative (median −29.69 points).

| Calibration episode | Sources | Mean gap change in points |
|---|---:|---:|
| 1204 | 12 | −38.66 |
| 1252 | 4 | −7.00 |
| 1258 | 5 | −8.06 |
| 1291 | 13 | −34.85 |
| 1404 | 11 | −32.69 |

Omitting test episode 1204 reversed the contrast for five of 33 eligible calibrations (three of 33 with both solos correct). No other additional omission reversed it. Equal calibration episode means stayed negative under every omission, from −28.32 to −21.30 points on all folds. Each omission also removes sources whose episode was already excluded.

The repeated comparisons share outcomes and one deployment. The original example informed earlier development. This is retrospective sensitivity evidence with no independent estimate of field performance, real echoes or caller identity.

## Reproduction

Use the S07 and S19A inputs and the transfer scripts from 3eeb18e32 in the second directory. The [script](id_bandcopy_origin.py) verifies the files and regenerates the original panel in temporary storage.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandcopy_origin.py ../inputs experiments
```

[Source comparisons](id-bandcopy-origin-sources.csv) include counts and matched outcomes. Blank omit means all eligible episodes. [Summary](id-bandcopy-origin-summary.csv) reports differences as alternate minus original in fractional units. Below and above compare limits to the original ceiling and other metrics to zero.

[Plan](id-bandcopy-origin-plan.md) · [Input manifest](stereo-caller-label.sha256). Credit to DSWP, Paradise et al. for S07 and Assayag et al. for S19A. Exploratory check by @alitsvin with Codex.
