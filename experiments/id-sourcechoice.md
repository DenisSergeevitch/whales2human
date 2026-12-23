# Six of seven returning sessions retain photo-compatible alternatives

[Plan](id-sourcechoice-plan.md) · [Session decisions](id-sourcechoice-decisions.csv) · [Counts and date omissions](id-sourcechoice-summary.csv) · [Photo censoring](id-sourcechoice-stress.csv)

The S19A/S58B/S01 agreement screen from [the deployment ledger](id-sourceledger.md) supplies 20 named deployments. No sound feature or true unit enters the choice rule. Hold all deployments of a date together. Thirteen targets are absent from earlier history, including two at cold start. Seven are returning catalogue names. The same-day photographs are available only retrospectively at day end. This is a label-availability audit on common field data, not a test of per-event identity.

## Strictly earlier gallery

| Candidate set | Expected correct under uniform choice, 7 returns | Correct singletons | Wrong singletons on returns | Wrong singletons on 13 first appearances |
|---|---:|---:|---:|---:|
| All earlier labels | 0.658 | 0 | 0 | 0 |
| Latest eligible deployment date | 1.833 | 1 | 3 | 6 |
| Photographed on previous survey day | 0.333 | 0 | 1 | 1 |
| Photographed on query day | 3.500 | 1 | 0 | 2 |

The previous survey day is the last earlier date with an eligible photograph. Empty sets receive zero expected credit. Singletons abstain otherwise. The most frequent earlier ID by distinct days with ties withheld makes five calls with one hit. Restricting that mode to photographed candidates makes seven calls with three hits.

| Held date | IDN | Prior labels | Also photographed |
|---|---|---:|---:|
| 2015-03-26 | 5151 | 9 | 2 |
| 2015-03-31 | 5151 | 9 | 2 |
| 2015-04-01 | 5759 | 10 | 1 |
| 2015-04-07 | 5759 | 11 | 2 |
| 2015-04-10 | 5979 | 11 | 3 |
| 2016-05-12 | 5987 | 13 | 3 |
| 2016-05-13 | 5981 | 13 | 3 |

The sole correct singleton is 5759 on April 1. The same rule assigns 5759 incorrectly to the other deployment that day, 5726. The other wrong issue comes on April 24, 2016. Removing one return date leaves five or six of six contested. These competitors are compatible with day-level photographs, without evidence of source position or acoustic quality.

## Sensitivity

All 20 named sessions have eligible images of the target on that date under either date convention. Withhold the actual image ID from each of seven returning sessions and three acquire a false singleton. Withholding another candidate in turn across 22 perturbations gives eleven singleton issues, three correct. These are hypothetical repeated omissions. Missing images do not establish absence. Outside the scored panel, sw103a lacks an eligible visual date and sw133b has a date but no corroborated focal ID. Including SALLY (sw119a) in the wider named S19A history changes the roster. All seven returns now retain competition, with 2.833 expected uniform hits.

A retrospective gallery using every other deployment date gives one correct photo singleton in 12 returning sessions and two false issues on eight absent labels. Restricting to the five IDs known after inspection to recur creates six correct singletons on twelve sessions and five errors on eight others. This future-informed restriction is unavailable chronologically.

Unlike #2129 and #2131, no historical unit is supplied. The remaining limitation is source attribution. Day-level visual presence identifies no particular call. An independent comparison would require synchronized localization and repeated sessions with similar competitor coverage.

## Replay

Python 3.11 and openpyxl 3.1.5. Use [S1663B](https://zenodo.org/records/4937636) under ../inputs/independentset/photo.xlsx as in #2129 and the frozen sourceledger session table. Both digests are checked. The mode column applies only to the past schedule on roster and photo subsets.

```
python -IB experiments/id_sourcechoice.py ../inputs experiments/id-sourceledger-sessions.csv
git diff --exit-code -- 'experiments/id-sourcechoice-*.csv'
```
