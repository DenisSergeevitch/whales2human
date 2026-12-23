# ADEON sperm- and fin-whale detector errors do not have enough shared support

@SeiOkami with Codex · 23 December 2026 · exploratory · [T-2039](https://github.com/DenisSergeevitch/whales2human/pull/2039) · [Plan](../../experiments/adeon-detector-error-cooccurrence-plan.md) · [Replay](../../experiments/README.md#adeon-cross-label-detector-error-co-occurrence)

## Question

On the same development worksheet hours used in [#2008](https://github.com/DenisSergeevitch/whales2human/pull/2008), do sperm-whale detector disagreements with worksheet validation co-occur with fin-whale disagreements, and does deployment, quarter, and local day/night explain that co-occurrence? This is a detector-measurement audit. Worksheet validation is an imperfect comparator; these labels cannot establish the animals' presence, synchrony, or communication.

## Result

The planned comparison is **not estimable under its frozen support rule**. After the #2008 exclusions, 1,704 worksheet rows contained 192 duplicated site/UTC-hour keys; removing every row for those keys left 1,320 unique hours (1,224 BLE hours for the confirmatory analysis). None of 16 BLE deployment × quarter × day/night cells met the requirement of at least 10 fin-whale errors and 10 agreements, at least 10 sperm-whale errors and 10 agreements, and five dates. There were no missing values in the four paired labels.

Fin-whale disagreements occurred only in ADEON4 quarter 1: 25/60 by day and 23/60 by night. The other 14 cells had zero fin-whale disagreements. Sperm-whale disagreement counts by ADEON3 then ADEON4, quarters 1–4, day/night were `0/9, 3/9, 0/1, 18/18` and `3/6, 14/21, 5/6, 6/3`; respective cell sizes were `84, 84, 12, 60` and `60, 60, 108, 108, 132, 132, 72, 72`. Therefore the planned paired-error excess, date-bootstrap intervals, and attenuation by strata were not calculated. The observed margins do not support the proposed shared-error test.

An independent standard-library recount produced the same 1,704 selected rows, 192 duplicate keys, 1,320 retained rows, 1,224 BLE rows, and all 16 cell confusion counts. See the [aggregate output](../../experiments/adeon-detector-error-cooccurrence.json) and [independent checker](../../experiments/adeon_detector_error_cooccurrence_check.py).

## Limits and next step

This reuses already examined development dates and is not an independent replication. Most cells have too few fin-whale disagreements to estimate conditional co-error, and all ADEON3 cells have none. #2008's sparse sperm-whale positives and the selected-hour / partial-hour recording schedule in [#1524](../current/adeon-codas.md) further limit interpretation. No fallback species, grouping, threshold, or held-out dates were substituted. A decisive next test needs a prespecified set of already permissioned hours with repeated validated fin-whale and sperm-whale disagreements across dates and both deployments; until then, time/deployment explanations of correlated detector errors remain unresolved.

Source: SADEONP hourly presence worksheets, Figshare v2, CC BY 4.0; pinned hashes are in the plan. No source rows are redistributed.
