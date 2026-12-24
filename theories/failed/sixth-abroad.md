# T03 · Pooling Pacific clans beat restricting to the same clan on 10,348 sixth-click forecasts

@AlexVolkov31 · [#1048](https://github.com/DenisSergeevitch/whales2human/pull/1048) · Exploratory · 2026-12-21

**At click five, can clan labels improve a forecast of one more click abroad?** Equal-date Brier loss 0.20667 for the same clan, 0.24271 for other clans and 0.17171 pooled on 127 dates.

[Plan as committed](https://github.com/AlexVolkov31/whales2human/blob/ad5e6d8c3d0fd558b57ba7198d50ad22eee14234/experiments/sixth-abroad-plan.md) · [Replay](../../experiments/sixth_abroad.py) · [Parent question](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/endings.md)

## What can the first five clicks tell us?

A clan could have characteristic openings without needing its own
rule for continuing them. At click five predict one more annotated
click within 300 ms. The outcome is defined inside the same train,
so a missed or separated click could look like an ending.

Of 24,237 S02 calls, exclude 682 without a clan and 7,354 without
four positive opening intervals. Of 16,201 eligible prefixes, 5,853
lack a qualifying reference block. Score 10,348 on 127 dates in 23
target areas. There were 4,121 positives.

Each target uses the most recent strictly earlier year with a different
area containing at least 12 calls of its clan and 12 others. Break ties
by the larger smaller arm, then lexical area. There are 11 distinct
reference blocks. The scanner checks date and recording-group separation
for every comparison. The target clan helps select the **shared** block.
Only the neighbor search inside that block can ignore clan. This is an
oracle comparison given catalogue labels, not a label-free field system.

Rank by the sum of absolute log ratios of the four corresponding
intervals. The forecast is the fraction of positives in the nearest
12, ties by CSV row. Compare average squared probability errors within
each date and then across dates. Smaller is better.

| Reference calls within block | Loss | Mistakes at probability ≥0.5 |
| --- | ---: | ---: |
| Same clan | 0.20667 | 4,010 |
| Other clans | 0.24271 | 5,222 |
| All clans pooled | 0.17171 | 3,619 |
| Equal blend of same and other forecasts | 0.18439 | 4,480 |

Pooling made 391 fewer binary errors. Row 11156 had no quick sixth
click. The same-clan vote was 6/12 vs 5/12 pooled. Conversely, row
19359 did continue, with 11/12 vs 3/12. The same-clan restriction
improves on excluding that clan, but fails against unrestricted nearby
rhythms. Reducing the neighbor pool could itself hurt the forecasts.

The excess loss over pooling ranges from 0.02966 to 0.03980 on
removing each target area and from 0.02893 to 0.04162 on removing
each reference block's targets. These are sensitivity ranges. Dates
share reference libraries and no individual independence is assumed.
The archive lists two areas on 24 August 2000. Report each area's
own rows locally, count the date once overall and omit it as a whole
when either area is removed.

Row output is CSV line including header, outcome, four probabilities
in table order, donor area and year. Day lines give counts and losses.
The three gains subtract same-clan loss from each alternative.

## Reproduce and check

[S02 · Hersh et al. and Pacific field teams](../../SOURCES.md#s02-pacific-codas) (OSF v2, source link only)

Related comparisons include [#67](https://github.com/DenisSergeevitch/whales2human/pull/67), [#511](https://github.com/DenisSergeevitch/whales2human/pull/511), [#680](https://github.com/DenisSergeevitch/whales2human/pull/680), [#690](https://github.com/DenisSergeevitch/whales2human/pull/690). No new field collection or independent biological replication. Use Python 3.12 with `D` set to the input root. The script checks input digests.

```sh
python3 -I experiments/sixth_abroad.py "$D/S02/pacific_coda_data.csv"
```

The first run stopped on a date spanning two areas. The correction keeps a single vote for that date and drops the entire date during either area's deletion. No scoring threshold changed. An independent NumPy recount selected the donor blocks again, ranked by absolute log ratios computed directly from interval ratios and counted the votes. All 10,348 row keys, three neighbor votes, target flags and equal-date losses agreed. OpenAI Codex designed and ran both calculations for @AlexVolkov31. Retire the same-clan restriction. Test independent clan assignments and train endings.
