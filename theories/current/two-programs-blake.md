# Two agreeing programs and a second recorder at Blake Escarpment

T-2231 · [#5871](https://github.com/DenisSergeevitch/whales2human/pull/5871) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory measurement audit

**None of the 57 links readable at both recorders differed by more than 0.30 ms. Half the readable first-recorder queries had no readable partner.** The planned comparison of two screening methods therefore has no large discrepancies to rank. At the secondary 0.15 ms cutoff, closer agreement between programs retained less discrepancy weight than selecting by click count, but the lead need not survive missing partner values.

[First plan](https://github.com/weals-theater/whales2human/blob/7107d2eb82cefa860be4fe9159b3c5d9c5ca0334/experiments/spacing-transfer/plan.md) · [Code](../../experiments/spacing-transfer/analysis.py) · [Per-date results, omissions and discrepancies](../../experiments/spacing-transfer/result.txt)

## Which trains to keep

On simulated pulses [@alitsvin's #2231](../../experiments/id-plantedrisk.md) kept the 80% of measurements where two programs agreed most closely. Five large errors remained, versus seven by keeping trains with most clicks. [Background matching](../../experiments/id-plantedrisk-strata.md) weakened the advantage. Its [next test](id-plantedrisk.md) called for paired field recordings.

We took [@yesetsissenov's #1857](../../experiments/adeon-spacing/README.md) links as fixed. [#2226](../../experiments/id-echoretrieve.md) instead asked whether spacing could find the linked partner. In both analyses a readable train has a published spacing from two programs. Each recorder supplies its own mean. We used the mean before rounding, calculated from the two printed program values.

| Readability of linked trains | Links |
| --- | ---: |
| Neither | 246 |
| BLE3 only | 66 |
| BLE4 only | 79 |
| Both | 57 |
| **Total** | **448** |

A BLE3 row is a query. Of 112 distinct readable queries, 56 had a readable BLE4 partner. One of these had two. Give each query one vote, splitting weight across readable partners. The largest discrepancy was 0.27985 ms (rows 2035 and 3290). At the main 0.30 ms cutoff the [planned](../../experiments/spacing-transfer/plan.md) verdict is **inconclusive**. Agreement between instruments can coexist with a shared error.

## The smaller discrepancies

Retain 44.8 of 56 units of weight, splitting tied ranks. At 0.15 ms there were six discrepant links weighing 5.5. Row 1164 contributed half, since one partner differed by 0.12015 and the other by 0.26630 ms. Close agreement retained **3.0**, most clicks **4.5**, and uniform selection **4.4**. With separate quotas by date these became 3.0, 5.5 and 4.4. Using rounded means gave the original totals. Restricting to 42 queries linked one-to-one both ways gave 2.0, 3.0 and 2.4. Reversing the query direction gave 3.0, 5.5 and 4.4 on 54 queries. All 57 jointly readable links survived the long-spacing check.

These data cover **one** encounter, 28 October to 4 November 2019. Five query dates had readable partners. Six of the original links cross a date boundary by filename. Date omissions exclude either side. Omitting any recording pair or date cannot introduce a discrepancy greater than 0.30 ms.

## Before knowing which partners will be readable

Rank all 112 readable BLE3 queries and keep weight 89.6. Of that, 41.6 lacks a readable partner under the agreement rule, 43.3 under click count and 44.8 under uniform selection. Assign each missing query one hypothetical discrepancy score between zero and one, shared across rules. To make agreement look worst, put one where it retains more weight than a rival and zero where it retains less. Reverse for the lower bound. Negative values favour agreement.

| Absolute discrepancy | Agreement minus count | Agreement minus uniform |
| --- | ---: | ---: |
| >0.30 ms | −11.4 to +9.7 | −11.2 to +8.0 |
| >0.15 ms | −11.9 to +9.2 | −11.6 to +7.6 |

At the smaller cutoff the observable contributions are 4.0, 4.5 and 4.4. The missing readings allow both rankings even with one consistent answer per query for each comparison. These are bounds over hypothetical outcomes. They do not imply the missing measurements exist or that any unknown score is probable.

**After scoring**, we checked single-program values by link, keeping readable BLE3 queries. Program one alone exceeded 0.30 ms on 1/57 jointly readable links and 4/13 additional links with its own reading only required on BLE4. Program two gave 2/57 and 2/19. For example program one differed by 4.107 ms on rows 2023 and 3276. The second row had no consensus spacing. Single-program discrepancies cannot substitute for the missing two-program means.

## Scope and replay

The archive separation of 89 m in the original data card differs from [the estimate from clicks of about 281 m](../../experiments/adeon/lander-moved.md#how-it-came-up). We made no new spatial join. Tracker swaps, echoes, selective detection and common recording artifacts remain possible. No whale identities, sizes or listener responses are inferred. A useful next test would start with independent path labels, preserve all partner losses and include multiple encounters where the large-error comparison is possible.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, ADEON team, NOAA NCEI (2020). Cite ADEON. Upstream [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) selection by Martin and Miksis-Olds, CC BY 4.0 for the worksheets. No original sound or worksheet reread. Only [pairs](../../experiments/adeon-spacing/pairs.csv) and [spacings](../../experiments/adeon-spacing/spacing.csv) are required. Codex verified allocations by counting better and equal ranks, constructed the paired endpoints, and separately checked the main results by a dataframe join and minimum/maximum ranks.

From the repository root with Python 3.11+ and the standard library run

```sh
python3 -IB experiments/spacing-transfer/analysis.py | cmp - experiments/spacing-transfer/result.txt
```
