# Complete peak coverage differs by Focal more than exact recovery does

On channel 1 all nominal peaks had counterparts in **106/107 Focal 1** crops and **71/108 Focal 0** crops. Channel 2 gave 106/107 and 73/108. The pooled difference in exact recovery was much smaller. After the timing screen its direction reversed when comparing the same recording and click count on reduced support. None of the 215 eligible rows had an unknown Focal flag.

[Plan](id-bandnull-linebias-plan.md) · [Code](id-bandnull-linebias.py) · [REC totals](id-bandnull-linebias.csv) · [Mixed cells](id-bandnull-linebias-cells.csv) · [Contrasts and omissions](id-bandnull-linebias-controls.csv)

## Denominators

Each cell gives exact matches among any proposals before → after the #579 screen. The final column requires the only surviving proposal to match. Both channels reuse the same crops.

| Nominal eligibility | Focal | Crops | Channel 1 | Channel 2 | Sole after, channels 1 / 2 |
|---|---:|---:|---:|---:|---:|
| All |1|107|41 → 28|43 → 30|20 / 24|
| All |0|108|30 → 21|28 → 19|18 / 17|
| 4–7 clicks |1|87|34 → 28|36 → 30|20 / 24|
| 4–7 clicks |0|89|24 → 21|22 → 19|18 / 17|
| All timing limits |1|75|28 → 28|30 → 30|20 / 24|
| All timing limits |0|71|21 → 21|19 → 19|18 / 17|

Each channel lost 13 Focal 1 and nine Focal 0 matches. All losses fell outside nominal eligibility. We checked nominal length, 60–450 ms successive intervals and at most 2 s total on the target only for reporting. The actual filter always uses detected times. A 2 ms matching allowance could in principle move a proposal across a cutoff.

## Matched comparisons

Differences are Focal 1 minus Focal 0 in percentage points, weighting each mixed cell equally. Omission ranges remove one REC at a time from the after-screen comparison.

| Cells | Crops 1 / 0 | Before, channels 1 / 2 | After, channels 1 / 2 | Omission ranges 1 / 2 |
|---|---:|---:|---:|---:|
| 7 REC |107 / 104|+7.0 / +9.1|+6.6 / +9.0|+1.9 to +13.3 / +3.4 to +15.3|
| 10 REC × count cells in 5 REC |59 / 42|+5.1 / +10.4|−7.8 / −3.3|−15.6 to +7.3 / −11.3 to +8.9|

Restricting further to nominally eligible timings leaves **10 Focal 1 and 25 Focal 0 crops** in four mixed cells, five or six clicks in REC suffixes 7071 and 7223 only. Differences are −46.7 and −38.3 points there. Three cells contain only one crop on one side. This changes both support and weighting. With the first eligible crop per nominal component and no timing restriction, eight mixed REC × count cells give −1.6 and +2.5 points after screening. The comparison does not isolate a stable role effect.

## Interpretation and replay

[#748](https://github.com/DenisSergeevitch/whales2human/pull/748) linked the flag with level. [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) measured local delays. Here the label enters after the [linear extension replay](id-centre-strictedge.md), with all parent pooled and first-component counts verified. The inferred S19A join and waveform quality can both affect agreement. Three incomplete rows outside the 215 were excluded upstream. This is one March 2, 2015 deployment, without independent caller verification.

Use the parent Python environment and verified S07/S19A inputs from Paradise et al., DSWP and Assayag et al. Pass all three pinned scripts explicitly, with the original strictedge CSV beside its script. Run from the repository root with Git object 134c8a46e.

```sh
python3 -IB experiments/id-bandnull-linebias.py ../inputs experiments/id-centre-strictedge.py experiments/id-bandnull-strictstereo.py experiments/id-centre-strictagree.py
git diff --exit-code -- experiments/id-bandnull-linebias*.csv
```
