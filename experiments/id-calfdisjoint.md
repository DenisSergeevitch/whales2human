# Removing same-count context loses the name advantage

[Plan 286b3d8ae](id-calfdisjoint-plan.md) · [Days](id-calfdisjoint-days.csv) · [Counts, omissions and thinning draws](id-calfdisjoint-summary.csv) · [Code](id_calfdisjoint.py)

The planned comparison fails. Using only peers with a different
click count gives **39 correct names versus 65 globally**. Every
single-date omission leaves a deficit of 19–44. Wrong named answers
also fall by 48–64 under omissions. The lower error count comes
with sharply reduced coverage.

| Unit input | Equal-day unit accuracy | All offers | Named hits | Named errors | Pooled errors | Unscored |
|---|---:|---:|---:|---:|---:|---:|
| Original batch |38.26%|315|125|83|0|107|
| Different counts |24.48%|146|39|53|2|52|
| Equal-size random thinning |28.94%|215.12|72.21|56.65|0.004|86.25|
| Global roster |—|403|65|111|8|219|

For each query, remove its count from both the other calls that day
and each historical unit-day profile. The random comparison keeps
the same numbers in each place while ignoring count. Across 512
draws the central 95% spans 36–104.2 named hits and 24.64–32.81%
unit accuracy. The hit count of 39 is near the lower end of that
broad range. These are simulation quantiles on fixed data. The
global row has no unit decision, coded zero in the CSV.

## Support and dependence

* For 169 calls on 12 dates no different-count peer remains. All
  abstain. Original context gives 14 hits there, global gives 15.
  Even among the remaining 3,947 calls on 66 dates, different counts
  give 39 hits versus 111 original and 50 global.
* Eight mixed dates give 20 hits and 12 named errors versus 11
  and 12 globally. All 20 hits come from February 11, 2010. The
  70 single-unit dates give 19 hits versus 54 globally.
* The 242 first-day named queries produce 17 false offers versus
  13 original and 20 global. Of 160 pooled queries two receive a
  wrong name and only seven get the correct unit. Five-click queries
  account for 25 of the 39 hits and both pooled errors.

The original batch advantage depends on which counts are present.
This does not identify a source. Removing a count also alters type
composition and historical availability. Calls of different lengths
may come from the same whale. The batch can include later calls.
The next diagnostic is to keep all peers and remove only type
distinctions within each count.

## Replay

Use the Gero, Whitehead & Rendell [S24G](../SOURCES.md#s24g-identity-cues)
workbook, Python 3.11, openpyxl and NumPy 2.3.5. An initial run
mistakenly filed historical name templates under inferred types,
giving 129 original and 149 global hits. Restoring the planned
historical manual types reproduces 125 and 65 from local calfcontext
(7a6e7225b). The script checks those totals and independently
reconstructs different-count hits by date and count.

```sh
python3 -IB experiments/id_calfdisjoint.py ../inputs
git diff --exit-code -- 'experiments/id-calfdisjoint-*.csv'
```
