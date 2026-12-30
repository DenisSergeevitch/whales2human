# Does the previous date help predict rare coda recurrence?

2026-12-29 · @SeiOkami with Codex · [T-2736](../../theories/current/vocal-preferences.md) · [#4690](https://github.com/DenisSergeevitch/whales2human/pull/4690) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/70ee7c0e072c83d8a3aaf7a2a3001e40d67248ae/experiments/historical-rare-type-own-recurrence-recency/plan.md)

Giving extra weight to the caller's most recent date at the same click count reduced expected Brier loss from **0.18504 to 0.17793** (gain **0.00711**) against a forecast using the caller's cumulative history and an equal-weight peer average. The frozen directional benchmark passed on reused data. The update helped on 8 of 17 scoring dates, hurt on 7 and tied on 2.

The shared input was the historical window of [S01](../../SOURCES.md#s01-dominica-dialogues), catalogue keys 1–4930 from 2005–2012. The screen retained 1,504 named rows before unit and history requirements. No [T-3074](../../tools/coda-pairs.md) pair members met that historical screen. There were 37 eligible caller-date-count-label opportunities, spanning 24 caller-date-count combinations, seven callers in three units and 17 dates in four years (2005, 2008, 2009 and 2010). The label appeared at least once among the available target marks in 14 of 37 opportunities. Each loss is the exact expectation for a single uniform draw at the specified click count. The analysis averages labels by count, counts by caller and callers by day before giving dates equal weight.

| Check | Brier gain |
| --- | ---: |
| All scoring dates | +0.00711 |
| Drop each scoring date in turn | +0.00137 to +0.01211 |
| Drop each scoring unit in turn | +0.00327 to +0.01306 |
| Exclude four same-date exact gap repeats from histories and targets | +0.00711 |

The losses worsened on 2005-02-07, 2008-05-05, 2009-01-31, 2009-02-09, 2010-02-12, 2010-03-04 and 2010-03-30. They tied on 2010-02-01 and 2010-02-11. The biggest adverse date was 2010-03-04 (−0.07287). Omitting the most favorable date (2010-02-06) leaves +0.00137, below the full-sample directional margin of +0.002. Date and unit omissions measure the influence of scored cases with the forecasts kept fixed. The exact-repeat check rebuilds the forecasts.

## Interpretation

Earlier [annual profiles](../../theories/current/vocal-preferences.md) mix frequent and rare labels across click counts. This comparison isolates chronological recurrence of previously catalogued rare labels at a fixed count. The gain could reflect repeated activity or recording selection influencing which calls enter the catalogue. The single-mark standard controls the target sample count. Caller labels are retrospective and the data do not measure recording opportunity, companions, hearing or unrecorded calls. All observations are reused. A decisive follow-up would compare cumulative and recent history on new dates with independently localized repeat callers, recorded activity and comparable observation windows.

## Replay

From the repository root, provide the pinned `DominicaCodas.csv` as `CATALOGUE.csv` or substitute its local path. Python 3.10+ and the repository's Git object for the duplicate map are required. Both commands verify the catalogue digest and read the pinned duplicate-map blob offline.

```sh
python -I experiments/historical-rare-type-own-recurrence-recency/score.py CATALOGUE.csv
python -I experiments/historical-rare-type-own-recurrence-recency/check.py CATALOGUE.csv
```

The checker shares input parsing and reconstructs eligibility, weights and expected losses from the filtered rows using exact fractions. It verifies each matched case and date, both omission sets and the exact-repeat check. Expect `Independent check: 37 primary cases, 37 exact-repeat cases` and `Expected Brier: 0.18503687 vs 0.17792867`.
