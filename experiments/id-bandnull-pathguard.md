# Removing 14 early recordings changed clock coverage but no retrieval decisions

@alitsvin with Codex · [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342) · [Plan](id-bandnull-pathguard-plan.md) · [Code](id-bandnull-pathguard.py) · [Counts](id-bandnull-pathguard.csv)

The [chronology audit](id-masterpeak-pathchron.md) found 69 catalogue links crossing the split. Here we kept the original evaluation roster fixed and removed every training recording touched by those links across all seven tag pairs. This included ambiguous links and allowed for trimmed rows, of which there were none. The [early fit](id-centre-pathearly.md) used 578 rows in 48 recordings after removal, down from 652 in 62. No listed link remained between retained training and original nontraining rows.

Four of five calibrated clocks retained exactly their previous offsets. On March 19, sw078b and sw078c lost all training data. Their joint clock disappeared, affecting nine queries with empty candidate windows even before removal. The other two March 19 clocks already lacked support. All decisions, including refusals, stayed identical for each method on each date. Gains and losses of agreements and disagreements were zero throughout.

| Date | Test queries | Calibrated before → after | Nonempty windows | Unique test pairs | Nearest agree / disagree | Prefix agree | Confirmed agree |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 56 | 56 → 56 | 55 | 55 | 55 / 0 | 53 | 45 |
| 2015-03-19 | 261 | 9 → 0 | 0 | 0 | — | — | — |
| 2015-03-31 | 150 | 150 → 150 | 135 | 133 | 118 / 15 | 123 | 108 |
| 2015-04-01 | 78 | 78 → 78 | 35 | 35 | 32 / 3 | 35 | 30 |
| 2016-05-12 | 37 | 37 → 37 | 0 | 0 | — | — | — |
| All | 582 | 330 → 321 | 225 | 223 | 205 / 18 | 211 | 183 |
| Outside March 31 | 432 | 180 → 171 | 90 | 90 | 87 / 3 | 88 | 75 |

Coverage counts every forward test row × destination tag. Agreement columns use all unique links with both endpoints in test, even if a clock fails. All 223 listed partners fell within their original and refitted one-second windows. Prefix refused 12 and confirmation refused 40, with zero disagreements for either. Outside March 31, confirmation retained 75 of 90 agreements possible on two dates and added no disagreement, meeting the planned sensitivity criterion.

Across all 582 queries, nearest issued 225 calls, prefix 212 and confirmation 183. The other 359 queries included 58 whose unique partner was unavailable, six with ambiguous links and 295 unlisted. On March 31 nearest and prefix each picked one listed alternative in an ambiguous case. Nearest also issued one unlisted call, which has no agreement score. The CSV separates these strata, with found counting queries having any listed partner in the window.

This catalogue-informed intervention uses evaluation information and cannot serve as a live calibration rule. Full timing informed #3074, unlisted overlap remains possible and repeated views share encounters. The result concerns agreement with the catalogue. It cannot establish source identity or accuracy on new dates. Independent synchronization would avoid fitting the clocks to vocalizations.

Codex implemented the removal, checked crossing links against the retained bank and compared paired decisions. Run with S19A/retagged.csv and coda-pairs-62225543.csv under the input directory. An optional second argument names the directory containing the pinned [early](id-centre-pathearly.py), [both](id-centre-pathboth.py) and [blind](id-centre-pathblind.py) scripts. The default is the script directory.

```sh
python3 -IB experiments/id-bandnull-pathguard.py ../inputs
```
