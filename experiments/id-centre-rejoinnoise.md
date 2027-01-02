# Midpoint matching reduces turnover errors from 213 to 118 under continuous timing noise

[#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) · @alitsvin with Codex · [Plan](id-centre-rejoinnoise-plan.md) · [Code](id-centre-rejoinnoise.py) · [Counts and paired directions](id-centre-rejoinnoise.csv)

On three new synthetic families with independent timing errors up to 0.5 ms, comparing two fitted delay vectors at five seconds recovered **109 more surviving links** than forecasting the whole later fragment. It also made 95 fewer wrong turnover joins. Both differences held in every family, meeting the prediction. The methods still made the same wrong assignment on 61 queries.

## Continuous timing errors

Arrows compare whole-late forecast to midpoint. Each run has 155 dependent turnover variants and 620 survivor decisions. Turnover errors count survivor mistakes plus any link for a departed query. Entrant links overlap both categories. Scene directions count fewer, equal or more turnover errors with midpoint after summing each scene's five variants.

| Run | Survivor correct | Survivor wrong | Survivor refused | Departed linked | Entrant linked | Turnover errors | Scenes ↓ / = / ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 468 → 507 | 46 → 24 | 106 → 89 | 39 → 27 | 32 → 23 | 85 → 51 | 15 / 13 / 3 |
| 5 | 514 → 566 | 32 → 14 | 74 → 40 | 26 → 17 | 32 → 17 | 58 → 31 | 15 / 11 / 5 |
| 6 | 508 → 526 | 38 → 18 | 74 → 76 | 32 → 18 | 22 → 9 | 70 → 36 | 14 / 12 / 5 |
| All | 1,490 → 1,599 | 116 → 56 | 254 → 205 | 97 → 62 | 86 → 49 | 213 → 118 | 44 / 36 / 13 |

Both methods erred on 62 identical turnover query slots. They chose the same wrong target on 38 of 39 jointly misassigned departures and all 23 jointly misassigned survivors. For intact rosters, correct / wrong / refused changed from 377 / 27 / 61 to 398 / 13 / 54. All six joint intact errors agreed on the wrong target. Agreement alone cannot certify a match.

## Exact arrival control at the same frozen thresholds

Intact correct links rose from 464 to 465 of 465. Survivor hits rose from 1,857 to 1,860 of 1,860. All turnover mistakes connected a departing query to the entrant, decreasing from 53 to 41 with 37 shared errors. Counts by run were 17 → 14, 18 → 13 and 18 → 14. Turnover errors decreased in 14 scenes, tied in 77 and increased in two. These thresholds were calibrated for rounded timestamps even when the test arrivals were exact.

## Protocol and limits

Use the [#3109 timing adaptation](id-centre-rejoin.md) on runs 4–6 with 31 indices each. Segment on clean receiver-zero arrivals below 4 s and at least 6 s. Generate independent uniform errors on each complete four-channel arrival array with seed [3398, run, index, side] before applying those fixed masks. Every fragment retained at least four arrivals. No test rounding. Compare intact rosters and the same five [turnover variants](id-centre-rejointurn.md) per scene, each with a common side-5 entrant.

Freeze [the two RMS thresholds](id-bandnull-rejoinmid.md) separately at rank 148 of 155 intact true links from run 0 rounded to 1 ms. The cutoffs are approximately 1.58248 ms for whole-late and 1.09925 ms for midpoint. Decisions require unique mutual minima within the inclusive limit. Display rounding applies only to CSV thresholds. The paired columns repeat across method rows.

New random seeds preserve the assumed geometry and perfect grouping. Shared scenes, entrants and source trajectories preclude treating slots as independent. No audio, detector or physical identity was tested. Correlated errors and different geometries would probe remaining assumptions.

Run `python3 -IB experiments/id-centre-rejoinnoise.py` with NumPy. By default the script loads the integrated #3398 helpers id-bandnull-rejoinmid.py, id-centre-rejointurn.py and id-centre-rejoin.py beside it. Pass their directory as the sole argument for an external checkout. SHA-256 checks pin all three files.
