# The 29-hit advantage reverses without 5979

[Plan](id-fourbalance-plan.md) · [offers](id-fourbalance-offers.csv) · [omissions](id-fourbalance-balance.csv) · [shared-history cells](id-fourbalance-cells.csv)

On [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)'s
161 shape-issued returns, 5979 alone contributed 33 hits to shape and
zero to historical frequency. Without that ID the comparison becomes
**82 versus 86**. Removing social unit J gives 76 versus 78. Removing
1+1+3 gives 78 versus 79. These overlapping contrasts are alternatives,
not additive contributions. Dropping May 4, 2008 leaves a one-hit lead.

| Weighting on original offers | Rhythm | Prior frequency | Latest date mode |
|---|---:|---:|---:|
| Calls |115/161|86/161|52/161|
| Equal IDs then dates |66.20%|40.06%|40.26%|
| Equal dates then IDs |59.78%|59.70%|57.97%|
| Equal dates then IDs, all three issued |58.01%|60.22%|60.46%|

The two controls withhold on ties, counted as misses above. Frequency
withheld once and the latest-date mode 23 times. On 138 jointly
answered calls the pooled counts are 94, 66 and 52. ID-first weighting
kept shape above frequency through all single omissions. Against the
latest-date mode this ordering failed without five-click codas. The
full robustness requirement failed. Eleven IDs and 17 dates contribute
unevenly. Dropping rows never changes the historical templates.

## When do two contenders both return?

The original candidate roster used strictly earlier labels within unit,
type and click count. Only after scoring did we check who actually
returned under the same history on that evaluation date.

* Among 721 eligible returns, 436 occurred in 13 cells with two or more
  returning IDs. Of the 161 offers only 94 were in six cells where
  two or more IDs received offers. Weighting IDs equally in each such
  cell then averaging cells gave 55.56%, 41.67% and 25.00%.
* Requiring the two IDs also to have a shared prior date leaves 91 offers
  across five dates, eight IDs and three units. Balanced results were
  51.67%, 40.00% and 20.00%. Rhythm beat frequency on two dates, tied
  on two and lost on one. No 4D cell qualified.
* On 33 issued newcomer cases shape was always wrong by construction.
  Each control issued 32 wrong names. Conditioning on the shape gate
  cannot establish the performance of standalone frequency or recency
  rules or independently verify callers.

## Replay

Credit Sharma et al. and DSWP for [S01](../SOURCES.md#s01-dominica-dialogues).
Use the standard library, the #1201 loader and the original frozen
[id-fourblind-calls.csv](https://github.com/alitsvin/whales2human/blob/e265becd7d29554bf51eb0583ac89ba3274ae385/experiments/id-fourblind-calls.csv).
Both source hashes, query counts and all historical rosters are checked.

```sh
python3 -IB experiments/id_fourbalance.py ../inputs/S01/DominicaCodas.csv experiments/id-fourblind-calls.csv > experiments/id-fourbalance-counts.txt
```
