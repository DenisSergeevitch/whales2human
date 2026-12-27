# Comparing fitted delays at five seconds prevents 39 wrong joins at 1 ms

[#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) · @alitsvin with Codex · [Plan](id-bandnull-rejoinmid-plan.md) · [Code](id-bandnull-rejoinmid.py) · [Run and scene summaries](id-bandnull-rejoinmid.csv)

**The planned 1 ms comparison passed both pooled and in family 3.** Relative to [forecasting the entire later fragment](id-centre-rejointurn.md), fitting each side separately and comparing at the center of the gap increased correct survivor joins from 1,435 to 1,507 of 1,860. Wrong turnover joins fell from 232 to 193. Of these, accepted departures fell from 97 to 75. In 38 of 93 scenes turnover errors fell, in 37 they tied and in 18 they increased.

## Held families at 1 ms

Arrows run from whole-late forecast to midpoint. The last column counts scenes with fewer, equal or more turnover errors after summing the five variants. Turnover errors equal wrong survivor links plus any link for the departed query. Entrant links overlap both categories.

| Run | Survivor correct | Survivor wrong | Survivor refused | Departed linked | Entrant linked | Turnover errors | Scenes ↓ / = / ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 501 → 504 | 36 → 32 | 83 → 84 | 24 → 19 | 15 → 12 | 60 → 51 | 12 / 12 / 7 |
| 2 | 483 → 512 | 34 → 26 | 103 → 82 | 34 → 24 | 33 → 19 | 68 → 50 | 13 / 15 / 3 |
| 3 | 451 → 491 | 65 → 60 | 104 → 69 | 39 → 32 | 47 → 37 | 104 → 92 | 13 / 10 / 8 |
| All | 1,435 → 1,507 | 135 → 118 | 290 → 235 | 97 → 75 | 95 → 68 | 232 → 193 | 38 / 37 / 18 |

Of the 68 midpoint entrant links, 28 came from departures and 40 from survivors. They span 28 scenes. Across intact scenes correct / wrong / refused changed from 366 / 26 / 73 to 379 / 26 / 60. Family 3 intact errors rose from 11 to 12. Including intact and turnover decisions together, wrong joins fell from 258 to 219 overall and from 115 to 104 in family 3.

## Where the comparison fails

| Timing | Intact correct | Intact wrong | Survivor correct | Turnover errors | Departed linked | Entrant linked | Scenes ↓ / = / ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exact | 447 → 445 | 0 → 0 | 1,788 → 1,780 | 0 → 0 | 0 → 0 | 0 → 0 | 0 / 93 / 0 |
| 0.1 ms | 445 → 444 | 0 → 1 | 1,780 → 1,777 | 2 → 5 | 2 → 2 | 1 → 1 | 2 / 89 / 2 |
| 0.5 ms | 406 → 414 | 5 → 4 | 1,607 → 1,641 | 79 → 72 | 40 → 28 | 41 → 48 | 19 / 66 / 8 |

At 0.5 ms family 3 lost eight correct survivor links and gained 12 turnover errors. Across all families at that grid, wrong survivor joins rose from 39 to 44. At 0.1 ms family 1 lost 19 correct survivor joins and family 3 accepted one additional departure. Exact timing leaves no errors for either method to remove.

## Procedure and scope

Reuse [the synthetic replay](id-centre-rejoin.md) adapted from @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109). Segment on exact receiver-zero times below 4 s and at least 6 s, then round each channel with NumPy rint at the specified rate. Fit three other-minus-zero delays against receiver-zero time by ordinary least squares. For the new score take the RMS difference of the two predicted vectors at 5 s. The baseline uses all later events and coordinates. Both consume complete fragments. All fitted midpoint vectors were checked against a separate least-squares solve.

Independently for each score and grid, use the 148th smallest of 155 intact true costs in run 0 as an inclusive threshold. At 1 ms the thresholds are 1.58248 and 1.09925 ms respectively. Only unique mutual minima qualify. Scoring uses full precision. The CSV displays thresholds to nine significant digits. Baseline counts reproduced the turnover replay for every grid and run. Scene comparison columns repeat across method rows.

Each of the 93 held scenes supplies five dependent replacements sharing the same entrant and four survivors per replacement. All grids reuse the same trajectories. The test assumes exact within-fragment grouping, with no audio, detection or whale identity inference. Independent geometry and imperfect grouping remain untested.

Run `python3 -IB experiments/id-bandnull-rejoinmid.py` with NumPy. By default the script loads the pinned id-centre-rejointurn.py and id-centre-rejoin.py beside it. Optionally pass their directory as the sole argument.
