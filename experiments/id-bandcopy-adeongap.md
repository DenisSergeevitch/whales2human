# The after-gap gate lost its last three answers under the day screen

[Plan](id-bandcopy-adeongap-plan.md) · [Code](id_bandcopy_adeongap.py) · [Pair inventory](id-bandcopy-adeondays-gap-pairs.csv) · [Support](id-bandcopy-adeondays-gap-support.csv) · [Scores](id-bandcopy-adeondays-gap-scores.csv) · [Changes](id-bandcopy-adeondays-gap-moves.csv)

The [T-3162 audit](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies.csv) left six related analyses open. The primary [T-1641](id-longgap.md) gate and its later file ranking can be replayed from the saved candidate features. The original code reproduced every published multi-seed transfer and screen row for both rules before deletion. This includes the five active transfer dates, 1,236 represented queries, 146 natural outsiders and 1,236 artificial removals.

## Two different screens

Use the [same flags as the T-1570 refit](id-bandcopy-adeondays.md), matching deployment and UTC date. Only SAV509 on 17 April 2019 intersects the 18 other-animal keys in this cache. Excluding that training date removes 519 represented, 104 outside and 476 masked rows, including singleton training where available. The retained SAV sample has 1,323 represented, 177 outside and 737 masked rows. Every BLE test query stays fixed. All models use their original parameters and refit training scales and weights.

Geometry alone or combined with days leaves **zero eligible overlap pairs**. Every one of the 20 original and 46 interior pairs uses AMAR384 in a flagged native-mast period starting 28 October or 5 November 2019. AMAR705 is unflagged. AMAR384 supplies the track labels or a required participant in every tested pair. The [T-1600 extraction](id_twoarrays_extract.py) uses the same native T-1060 geometry. No one-receiver substitution is made. This exclusion tests dependence on flagged periods. It cannot say which track labels would change under a geometry correction.

## Fixed transfer queries after the SAV refit

| Method | Hits before / after | Natural outsider issues before / after | Artificial removal issues before / after |
|---|---:|---:|---:|
| Full at .95 | 3 / 0 | 0 / 0 | 0 / 0 |
| Full at file quota | 379 / 375 | 7 / 10 | 85 / 131 |
| Without masked training at quota | 372 / 355 | 16 / 24 | 237 / 355 |
| Level at quota | 293 / 295 | 45 / 43 | 430 / 503 |
| Spectrum at quota | 354 / 348 | 20 / 30 | 122 / 176 |
| Radius at quota | 319 / 319 | 15 / 15 | 123 / 123 |

The .95 gate went from 0.24% represented recall to zero, with undefined precision. It still fails the original 30% recall target. File ranking is a separate retrospective diagnostic. Each method retained 409 real queries at floor 30% per file. The last retained score per file was also applied to artificial removals. The full model's natural outsider issue fraction rose from 7/146 (4.8%) to 10/146 (6.8%). Artificial removals rose from 85/1,236 (6.9%) to 131/1,236 (10.6%). The 5% reference in the original plan concerned the .95 gate.

At identical quota the full model newly accepted 60 represented and three outside queries and withdrew 63 represented ones. No common acceptance changed its winning candidate. Errors on represented marks rose from 23 to 24. Artificial removals gained 54 issues and lost eight. October 31 contributed 35 of the 46 net additional artificial errors. Reused marks, supplied histories and whole-file ranking limit inference. The test target is an inferred local track.

## Availability of the other five analyses

| Study | Local inputs and remaining limits |
|---|---|
| [T-1615](id-crossmono.md) | The ten required mono1615 caches have both peak lists and sparse peaks. The 40 twoarrays track caches are present. No day flag intersects these files. |
| [T-1622](id-peakquality.md) | All 13 SAV labelled and 40 BLE quality1622 feature caches are present. Day-only training exclusion is feasible. Both BLE directions depend on the flagged pair inventory. |
| [T-1631](id-lagtag.md) | Original sparse peaks can be obtained from quality1622. The 92 interior track files exist. The published window export permits selected comparisons without regenerating pulse features. |
| [T-1638](id-oneanchor.md) | Published multi-seed blocks contain marks, peaks and ranks. The checker cannot recover omitted windows, singleton features or new geometry. |
| [T-1648](id-delayfusion.md) | fusion.npz stores four columns per candidate, including the already fitted SAV logit. The original workload comparison is replayable. Interior pre-logit local feature vectors needed to refit SAV were not found in that cache or the public slot table. |

This inventory covers the two overlap manifests. Separate later T-1641 BLE rankings outside those manifests require additional candidate features beyond longgap.npz. No audio or shared inputs were changed. The other five accuracy analyses were not repeated.

## Replay

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90), the T-1060 and T-1435 extraction work and @lemonleks for the screens. Supply the original T-1641 longgap.npz and inventory directories twoarrays, twoarrays-interior, mono1615, quality1622 and fusion.npz under the input root. The program checks the model cache SHA-256, loads the published reports and scorers from local Git revision 134c8a46e and uses the frozen T-1570 flag table. The support CSV includes singletons, while score rows cover multiple seeds. A dash means no masked quota was defined for that matched baseline.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandcopy_adeongap.py ../inputs
```
