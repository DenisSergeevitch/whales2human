# Whole-second counts on one stereo tag

[Plan f8ad00e24](id-taggrid-plan.md) after the [coverage freeze](id-taggrid-support-plan.md).
The frozen [#2262](https://github.com/DenisSergeevitch/whales2human/pull/2262)
largest log height drop recovered 87/139 worksheet counts and all
times within 2 ms in 77/139 on channel one. Both prespecified count
comparisons passed overall and after each cluster omission. The
constants are weak here. None of the eligible crop seconds had just
one mark, and the most frequent visible count was three.

|Rule and channel|Exact|Full|Count only|Under|Over|Mean absolute error|
|---|---:|---:|---:|---:|---:|---:|
|Gap 1|87|77|10|39|13|1.022|
|Gap 2|88|78|10|40|11|1.014|
|One, either channel|0|0|0|139|0|3.899|
|Three, either channel|32|26|6|12|95|2.072|

Both channels gave the same predicted count in 134/139. Both matched
the count in 85, only channel one in two, only channel two in three,
neither in 49. For all times those numbers were 75, 2, 3 and 59.
In particular, both channels agreed on the wrong count in 49 seconds.
All pools contained 13 candidates. Four and three seconds respectively
reached the clipping flag. Removing four seconds touching incomplete
rows gave 85/135 exact and 76/135 full on channel one and 86/135 and
77/135 on channel two.

|Cluster|Seconds|Exact 1|Full 1|Omit cluster, gap MAE 1|Omit cluster, three MAE|
|---|---:|---:|---:|---:|---:|
|0|30|18|15|0.954|2.083|
|1|17|8|7|0.934|1.934|
|2|30|16|12|0.991|2.037|
|3|3|2|2|1.022|2.015|
|5|59|43|41|1.288|2.413|

The largest cluster contributes 41/77 full matches. Among 71 seconds
overlapping previously selected #2259 seven-mark spans, channel one
gave 33 exact and 29 full, with 31 undercounts. In 68 remaining seconds
it gave 54 exact and 48 full, with eight undercounts. The groups differ
in density (mean counts 5.45 and 4.32), and share a single deployment.

## Scope and replay

March 2, 2015 sw061b. Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips) with
the inferred [#914 crop mapping](stereo_caller_label.py) and
[input hashes](stereo-caller-label.sha256). Of 155 whole tag seconds
with 20 ms real margins, 30 had two copies. Select the lower clip number
before scoring. One zero and 15 above 12 are out of scope. The 139
eligible seconds come from 130 crops. Six of 1,270 worksheet rows
have incomplete visible intervals. Annotation gaps, crop placement,
selection around codas and linked channels limit interpretation.
This tests worksheet agreement within one deployment only. There
is no source label, identity test or estimate for continuous audio.

Supply the [prior span file](https://github.com/alitsvin/whales2human/blob/015597230a4250bd98e1a42d6a708325d16ae341/experiments/id-eighthtag-support.csv)
under INPUT. Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1 and SoundFile
0.13.1. The check independently enumerates crop endpoints, builds
mark offsets and repeatedly masks maxima from the same SciPy filter.

```sh
python -IB experiments/id_taggrid_support.py INPUT INPUT/id-eighthtag-support.csv | cmp - experiments/id-taggrid-support.txt
python -IB experiments/id_taggrid.py INPUT | cmp - experiments/id-taggrid-results.txt
python -IB experiments/id_taggrid_check.py INPUT
git diff --exit-code -- 'experiments/id-taggrid-*.csv'
```

[Support](id-taggrid-support.csv), [channel decisions](id-taggrid-decisions.csv),
[breakdowns including count strata](id-taggrid-summary.csv), [paired results](id-taggrid-results.txt).
