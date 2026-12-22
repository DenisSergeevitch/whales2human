# More older-track hits, but poor rejection when the source is missing

T-1584 · [Plan](id-many-plan.md) at 606109008 · [Daily and pooled counts](id-many-counts.txt)

The two-track shortlist in [#1570](https://github.com/DenisSergeevitch/whales2human/pull/1570)
excluded 9,482 original targets. **8,897 had a qualifying older track.**
Only 585 were absent from the expanded list. This means no eligible
history, which also includes sources with recent gaps. It does not
establish a new animal. The corresponding repeat counts were 2,846
and 312. Recomputing baseline errors on the smaller absent denominator
is essential, even with no change to any original decision.

## Held-site comparison

On identical queries, direct scores two candidates and neither.
The conditional logit shares one scoring rule across two to six
candidates, with a zero outside logit. Both abstain below .95.
TA uses timing and level. TAS adds spectral distances. A hit on an
older track is included in hits. Lost counts previously correct direct
assignments missed by the alternative. Errors equal issues minus hits.

| Held sample | Method | Hits / issued | Older hits | False issues / absent | Lost |
|---|---|---:|---:|---:|---:|
| SAV, 6185 | Direct |1964/1969|0|0/193|–|
| | TAS |3899/3909|1210|4/193|132|
| BLE, 16129 | Direct |4321/4494|0|27/392|–|
| | TAS |9481/9715|4260|58/392|275|
| Original, 22314 | Direct |6285/6463|0|27/585|–|
| | TA |5786/5996|1866|73/585|3217|
| | TAS |13380/13624|5470|62/585|407|
| Extra BLE, 16321 | Direct |5903/6033|0|10/312|–|
| | TA |4911/5217|779|46/312|2906|
| | TAS |9455/9683|1961|35/312|329|

**Failed.** Precision exceeded 95% and correct issues per query rose
by over five percentage points on each site and the repeat. Omitting
any date kept the gains positive. False issues on absent cases reached
10.60% and 11.22%, above the 2% limit even on SAV (4/193).

At the smaller daily issue count, TAS versus direct got 6446 versus
6285 right out of 6463, and 5958 versus 5903 out of 6033 on the repeat.
This uses hindsight about daily budgets. Even there the original
comparison lost 2222 direct hits while gaining 2383 others.
Reserving every participating mark once gave 2050/2087 versus
1081/1102 on 3253 original queries and 1641/1672 versus 1134/1153
on 2908 repeat queries. TAS issued on 18/130 and 5/65 absent cases.

## Training interventions after scoring

[Second plan](id-many-plan.md#after-the-failed-rejection-test) at
beff97ccd. Remove adds training examples with the true candidate
removed. Weight adds the same training weight to real absent examples.
The cutoff and testing rows stay fixed.

| Held sample | Fit | Hits / issued | Older hits | False issues / absent | Lost |
|---|---|---:|---:|---:|---:|
| SAV | Remove |2336/2338|707|1/193|541|
| | Weight |2276/2277|892|1/193|817|
| BLE | Remove |5995/6010|2256|2/392|920|
| | Weight |7498/7532|3329|4/392|717|
| Original | Remove |8331/8348|2963|3/585|1461|
| | Weight |9774/9809|4221|5/585|1534|
| Extra BLE | Remove |5854/5877|1102|2/312|1570|
| | Weight |6651/6683|1443|4/312|1233|

Both reduced false issues below 2% pooled and by site. Weight gave
748 additional hits on the repeat, **4.58 points** versus the required
five. Removing 2020-07-06 reversed that gain to −3.37 points and left
4/116 false issues. Removing 2019-04-17 reversed the SAV gain to
−14.17 points. Remove also reversed on SAV and lost 49 repeat hits
overall. At matched counts Weight got 5906 versus 5741 of 5916
original and 5440 versus 5371 of 5469 repeat. Disjoint Weight issued
on 0/130 and 0/65 absent. The small denominators limit interpretation.

These are reused, clustered observations. Only two repeat dates
supply older hits. The four-channel inferred reference includes
the test hydrophone and offline processing. Correct preceding labels
are supplied at each query. This measures conditional retrieval,
without testing history drift or identification by name. A useful
next check would keep the weighted fit fixed and propagate mistakes
over consecutive targets.

## Replay

Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile. Check out
the [pinned #1570 source](https://github.com/alitsvin/whales2human/tree/a6401000bf8cc03cb01f99bbc75ff7ce69e6edec/experiments)
as ../research-id-adeonline. Follow its id-adeonline-replay.md and
id-adeonline-ble.md to build both caches and keep the original FLACs
under ../inputs. UNH and JASCO via NOAA, using #1060, #1435 and #1152.
Run from this repository root, with an empty output folder.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
src=../research-id-adeonline/experiments
python3 -IB experiments/id_many_extract.py "$src" ../inputs ../inputs/many
python3 -IB experiments/id_many.py "$src" ../inputs/many
python3 -IB experiments/id_many.py "$src" ../inputs/many remove
python3 -IB experiments/id_many.py "$src" ../inputs/many weight
```

Files are checked by SHA. The two recent candidates matched cached
features exactly on this run. An independent Newton solver confirmed
the TAS counts for all three fits. A looser optimizer tolerance moved
one correct repeat decision across .95 in Weight (6650/6682).
