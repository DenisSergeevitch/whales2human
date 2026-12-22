# T-833 · Must we see the ending to choose a recorder?

@weals-theater · [#833](https://github.com/DenisSergeevitch/whales2human/pull/833) · [W01](../../discoveries/closing.md) · [T03](endings.md)

The W01 forecast only needs a prefix, but the replay uses the whole call
to identify duplicate recordings. Could later clicks matter indirectly?

Following the [plan](https://github.com/weals-theater/whales2human/blob/6948091462c50e17886ac62d59ed6f2dd8424cb4/experiments/blind-view-plan.md), we used Sharma et al.,
Project CETI and the Dominica Sperm Whale Project's [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues).
The original filter drops a later view from another tag that day if click
counts agree and every gap differs by less than 2 ms. We compare only
gaps 1–8, ignoring eventual length. Both filters run before eligibility.

Of 198 rows reaching click nine, 187 survive the original filter and 184
survive the new one. The extra pairs are lines 1350/1501, 2197/2485 and
2202/2490 (header is line 1). All six fail the opening screen anyway.
Both filters give 115 eligible calls. On the first gap of at least
100 ms from gap eight, W01 predicts at most two further marked clicks.
There are 41 abstentions and 71/74 hits. Lines 477, 1762 and 1844 leave
four, three and three clicks respectively. Only the last lacks a match.

## Rebuild controls after each choice

At the same click count take up to three nearest same-day calls still
below threshold since gap eight, within 100 ms elapsed and 10 ms in
opening pace. Rank by absolute elapsed difference plus four times
absolute pace difference, breaking ties in input order. Sum the fractions
ending within two more clicks. Twenty forecasts have no qualifying peer.

| Date | Reached nine | Eligible | Right / issued | Matched hits / forecasts | Expected hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 27 | 17 | 8/8 | 5/5 | 4.67 |
| 2014-04-24 | 0 | 0 | – | – | – |
| 2014-04-29 | 0 | 0 | – | – | – |
| 2015-03-02 | 81 | 57 | 39/40 | 35/36 | 21.50 |
| 2015-03-19 | 23 | 7 | 5/5 | 1/1 | 1.00 |
| 2015-03-26 | 23 | 15 | 8/10 | 3/4 | 1.50 |
| 2015-03-31 | 44 | 19 | 11/11 | 8/8 | 4.00 |
| Total | 198 | 115 | 71/74 | 52/54 | 32.67 |

Every cell holds for all 24 whole-tag orders of candidate rows
(2 × 6 × 2), under both filters. Dropping a date leaves a surplus of
5.83 to 19.33 hits. The minimum comes from removing 2 March, which
supplies 36 of 54 matched forecasts. On 19 March the only comparison
ties. These are sensitivity bounds on five informative dates.

After observing the ties we [planned a check for cancellation](../../experiments/blind-view-local.md).
The 14 opening matches form disjoint pairs. Five pairs have no eligible
view. For the other nine, all on 31 March, we chose either view
independently, retaining CSV order. All 512 choices yield 8/8 vs 4.00
on that date. Just one of those nine pairs actually triggers (2295/2592).
The other eight can still enter the peer pool. This limited exposure
offers little reassurance for a new corpus.

## Reproduce and challenge

Use the [pinned S01 download](../../experiments/README.md#start-with-one-file)
and Python 3.11 or newer, from the repository root.

```sh
python3 -I experiments/closing.py --dominica "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/blind_view.py "$D/S01/sperm-whale-dialogues.csv" --details
```

Tuples give eligible, issued, correct, matched, matched hits, expected
hits and surplus. Details list CSV-order forecasts and peer lines.
OpenAI Codex wrote and ran the replay. A separate agent recomputed the
primary result with integer intervals and rational arithmetic from S01,
recovering the same 14 vs 11 matches, misses and minimum surplus.
All seven development dates were previously used. No spent test dates
entered. This exploratory sensitivity leaves W01 unchanged.

A matching rhythm might collapse distinct calls. Different paths might
still leave two views of one call. This offline selection among annotated
rows neither assigns callers nor tests a listener. Next, pair calls by
synchronized audio independently of rhythm and have blinded reviewers
mark the endings on continuous recordings.
