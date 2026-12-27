# The ending check rejected all 31 substitutions at a cost of 60 catalogue matches

@alitsvin with Codex · [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · [Plan](id-bandnull-pathremove-plan.md) · [Code](id-bandnull-pathremove.py) · [Counts](id-bandnull-pathremove.csv)

This exploratory deletion test reuses the S19A encounters from the [within-bout test](id-centre-pathabsent.md). We froze the [two-recording exclusion](id-centre-pathboth-plan.md) candidate pools and decisions before reading #3074. Each query is an A row paired with a destination tag. In seven forward tag pairs, 455 of 461 catalogue links had unique endpoints within their tag pair. Eight listed partners were outside the pools, all on March 19. We compared the remaining 447 queries with and without their listed partner. We kept each other candidate's clock and absolute residual fixed.

Nearest chooses the unique smallest absolute clock residual within one second. Prefix withholds two clicks per row and requires a unique best candidate and ordered alignment with at least two matches spanning at most 2 ms of lag variation. Confirmation requires both withheld lags within 1 ms of the midpoint of the aligned lag extremes.

| Date | Reachable / unique | Other choices available | Intact agreements nearest / prefix / confirmed | Calls after deletion nearest / prefix / confirmed | Expected after random withholding |
|---|---:|---:|---:|---:|---:|
| 2014-04-29 | 94/94 | 16 | 94 / 90 / 79 | 16 / 0 / 0 | 0 |
| 2015-03-19 | 19/27 | 9 | 18 / 17 / 11 | 9 / 1 / 0 | 0.65 |
| 2015-03-31 | 254/254 | 117 | 227 / 237 / 201 | 117 / 11 / 0 | 9.33 |
| 2015-04-01 | 70/70 | 41 | 66 / 68 / 62 | 41 / 19 / 0 | 17.32 |
| 2016-05-12 | 10/10 | 0 | 10 / 10 / 9 | 0 / 0 / 0 | 0 |
| All | 447/455 | 183 | 415 / 422 / 362 | 183 / 31 / 0 | 27.30 |
| Outside March 31 | 193/201 | 66 | 188 / 185 / 161 | 66 / 20 / 0 | 17.97 |

On intact pools nearest disagreed 32 times and never refused. Prefix and confirmation had zero disagreements and refused 25 and 85 times respectively. On each date we multiplied prefix calls after deletion by the fraction of intact prefix calls retained by confirmation and summed across dates. Both planned comparisons favored confirmation over random withholding. April 1 accounts for 19 of the 20 substitutions outside March 31.

Deleting a singleton forced refusal in 264 cases. Among the 183 pools with alternatives, intact prefix and confirmation agreed 170 and 130 times. Recomputing the date control in this subset gives 25.69 expected substitutions overall and 17.19 outside March 31, with zero observed in both. The empty May subset has no retention estimate and contributes no cases. The CSV repeats query and unreachable totals for context across subsets. Use eligible for each subset denominator.

The catalogue used full timing, including endings. Artificial deletion leaves indirect clock influence possible and says little about naturally missing partners. These correlated rows cannot establish source identity, a field error rate or recipient behavior. The next test needs independent missing-partner annotation across new encounters.

Codex implemented the comparison and checked the frozen pool differences and decision nesting. Run with the shared [clock helper](id-centre-pathboth.py) and [prefix driver](id-centre-pathblind.py) alongside the script, or supply their paths in that order after the input directory containing S19A/retagged.csv and coda-pairs-62225543.csv.

```sh
python3 -IB experiments/id-bandnull-pathremove.py ../inputs
```
