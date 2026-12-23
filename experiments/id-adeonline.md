# Spectral distances improve two-track choices on the other station

T-1570 · @alitsvin with Codex · [Plan](id-adeonline-plan.md) at db213d8f5 · [Inputs and replay](id-adeonline-replay.md)

[Additional BLE dates](id-adeonline-ble.md) · 79.00% to 86.13% on four qualifying days out of twelve.

**Conditional result.** With two correctly grouped histories, adding
channel-one spectral distances to timing and level raised balanced
accuracy from 85.05% to 91.80%. All 16 supported dates improved.
This passed the 2 point target. The test only asks which candidate fits
better **when one of them is correct**. In 9,482 other queries neither
candidate matched. Four-channel reference tracks are inferred using the
same recording. They are local to each file and can split or mix animals.

## Why this differs from #1435

[#1435](../theories/current/adeon-click-attribution.md) tested pairs and
streaming heuristics. Its pair exclusions depend in part on whether the
query belongs to the reference track. Here every current mark in the
full SW reference stream can enter, including outside inferred overlaps.
Choose the two most recent distinct prior IDs, then require two marks
per track aged 0.05–2.50 s. No substitution, angle or multipath cut on
the resulting comparisons. Read the current reference ID only afterwards.
We reused the previously examined files, not a new independent test set.

Reconstruction gave 96 tracks and 36,690 marks across 26 files. The
original #1435 construction separately reproduced 490,590 pairs on 16
dates. Our different rule produced 22,314 queries. The newest track
matched 4,508 times and the other 8,324. A day needed at least 20
of each. An independent backwards scan checked histories and target
labels. Separate L-BFGS fits reproduced the primary scores and gate
counts. This verifies computation, not the acoustic attribution.

## Held station results

Each station used weights fit solely on the other station. Average the
two same-track scores per candidate. Give the two answer positions equal
weight within each date and dates equal weight. Choosing the most recent
track is always 50% by this measure. No thresholds selected.

| Held station | Dates | Timing | Level | Both | Add spectrum | Gain (points) |
|---|---:|---:|---:|---:|---:|---:|
| BLE |9|67.95%|81.27%|83.77%|90.08%|6.31|
| SAV |7|67.64%|87.43%|86.70%|94.00%|7.30|
| All |16|67.81%|83.96%|85.05%|91.80%|6.74|

- Omitting individual scores left +6.28 to +6.99 points, including
  +6.87 without May 1. This is not a refit on different dates.
- Greedy disjoint sets of five marks yielded 2,649 closed cases and
  1,912 neither cases. The gain remained 84.62% to 90.88%. Disjoint
  marks can still come from the same track.
- Using only each candidate's latest comparison with the full fit
  scored 85.73%. Swapping spectral comparisons while retaining level
  and timing scored 42.74%. This exchange can also disturb level and
  spectral dependence. It does not isolate a physiological mechanism.

## When neither track is right

The separate high/low gate required one mean at least 0.80 and the other
at most 0.20. It gave 2,806 correct, five wrong and 10,021 withheld on
12,832 closed trials. Of 9,482 neither cases it still assigned 141
(1.49%), 138 at BLE. Including both kinds of error gives 2,806 correct
out of 2,952 issued (95.05%) in this mixture. Only 21.87% of closed
queries were correctly assigned. A third track need not be a new whale.

Level and spectrum can follow a propagation path. The parent species
screen uses spectral information and four channels determine when a
mark and its history exist. This precludes independent validation of
a voice signature, live single-channel performance or behavioral meaning.
With only two sites no population significance is inferred.

## Coverage and balanced accuracy by date

N and P count targets matching the newest and previous candidate.
X counts neither. T uses timing, A level, TA both, TAS adds spectrum.
Latest uses just the newest mark per track with the TAS fit. Swap
exchanges spectral comparisons only. Omit is the remaining TAS minus
TA gain in points without refitting. Rates are percentages.
A dash indicates insufficient coverage.

| Date | Station | Tracks | Marks | N | P | X | T | A | TA | TAS | Latest | Swap | Omit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|2018-11-29|BLE|6|561|29|117|38|74.21|83.69|87.11|96.57|93.97|20.98|6.56|
|2018-12-18|BLE|6|4863|558|745|1993|61.08|78.35|79.31|82.67|69.75|58.72|6.97|
|2019-01-30|BLE|2|346|0|0|0|—|—|—|—|—|—|—|
|2019-02-21|BLE|0|0|0|0|0|—|—|—|—|—|—|—|
|2019-08-26|BLE|7|4480|600|754|1792|58.49|79.88|79.64|85.53|69.85|46.96|6.80|
|2019-10-15|BLE|2|1750|172|226|0|73.20|73.45|79.38|88.46|81.19|27.01|6.59|
|2019-10-30|BLE|10|3442|337|567|1573|65.39|83.16|85.53|91.30|83.21|52.56|6.81|
|2019-11-05|BLE|3|1810|330|876|190|67.46|76.23|78.40|92.11|79.15|30.43|6.28|
|2020-04-14|BLE|5|1504|186|676|250|74.26|91.54|94.07|97.18|95.18|56.76|6.98|
|2020-06-08|BLE|6|4021|593|776|907|62.60|76.47|78.78|81.94|77.76|60.81|6.98|
|2020-06-15|BLE|4|2268|267|864|713|74.83|88.62|91.70|94.97|95.05|36.67|6.97|
|2020-08-16|BLE|1|21|0|0|0|—|—|—|—|—|—|—|
|2020-10-24|BLE|0|0|0|0|0|—|—|—|—|—|—|—|
|2019-04-17|SAV|11|3362|472|868|1282|75.09|92.82|92.85|97.57|96.07|36.52|6.88|
|2019-04-30|SAV|6|1220|110|179|0|67.04|94.38|87.24|98.53|98.25|27.01|6.44|
|2019-05-01|SAV|2|671|63|80|0|58.54|87.06|86.89|91.66|88.77|50.01|6.88|
|2019-06-07|SAV|3|338|0|0|0|—|—|—|—|—|—|—|
|2019-06-16|SAV|1|221|0|0|0|—|—|—|—|—|—|—|
|2020-01-12|SAV|0|0|0|0|0|—|—|—|—|—|—|—|
|2020-04-02|SAV|5|1408|139|617|297|74.08|90.62|91.40|95.75|97.24|36.84|6.90|
|2020-04-12|SAV|4|303|25|21|0|74.86|90.86|93.24|97.62|97.62|61.71|6.90|
|2020-05-03|SAV|4|2480|426|731|447|66.16|70.43|73.60|86.24|67.08|31.49|6.35|
|2020-05-16|SAV|2|120|0|0|0|—|—|—|—|—|—|—|
|2020-06-22|SAV|2|67|0|0|0|—|—|—|—|—|—|—|
|2020-09-28|SAV|4|1434|201|227|0|57.71|85.84|81.69|90.61|81.46|49.33|6.60|
|2020-11-02|SAV|0|0|0|0|0|—|—|—|—|—|—|—|

## Disjoint histories and selective decisions

The first five numeric columns use disjoint sets of five marks, reserved
before checking N, P or X. Last five columns use all supported queries at
the fixed high/low score gate, including X. Withheld N and P are pooled.

| Date | N | P | X | TA % | TAS % | Right | Wrong | Withheld | X issued | X withheld |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|2018-11-29|7|31|7|82.49|96.77|26|0|120|0|38|
|2018-12-18|106|176|410|79.97|82.24|209|1|1093|43|1950|
|2019-08-26|126|163|382|78.66|85.53|117|0|1237|24|1768|
|2019-10-15|26|52|0|75.96|84.62|87|0|311|0|0|
|2019-10-30|74|112|314|85.39|88.97|171|2|731|44|1529|
|2019-11-05|49|187|38|77.21|91.64|409|0|797|2|188|
|2020-04-14|29|141|49|97.21|99.65|421|0|441|3|247|
|2020-06-08|117|184|202|78.37|80.58|171|1|1197|12|895|
|2020-06-15|61|167|128|92.01|96.86|428|1|702|10|703|
|2019-04-17|61|193|236|92.71|97.58|457|0|883|2|1280|
|2019-04-30|15|44|0|80.00|96.67|36|0|253|0|0|
|2019-05-01|10|19|0|92.11|92.11|20|0|123|0|0|
|2020-04-02|22|139|50|93.18|98.20|90|0|666|1|296|
|2020-04-12|1|10|0|95.00|95.00|16|0|30|0|0|
|2020-05-03|70|179|96|71.74|84.13|78|0|1079|0|447|
|2020-09-28|30|48|0|81.88|83.54|70|0|358|0|0|

## Five steps with feedback

After seeing the one-step result we fixed this stress test in 55a8539a2.
Start at the first qualifying query, freeze its two reference candidates
and follow five consecutive supplied marks. Reserve through the fifth
target. The next seed must start after that target. The oracle appends
the correct candidate's marks even after a mistake or abstention. Self
appends its own decisions. Gated uses the same high/low thresholds.
No method can issue when any required mark is too recent or stale.
The exact block count requires correct assignments on candidate marks
and abstention on every other mark. This mixes rejections and abstentions
from missing history. Use the same fitted models as above.

| Update | Right / 9,726 closed | Wrong | Withheld | Assigned / 3,869 neither | Exact / 2,719 blocks |
|---|---:|---:|---:|---:|---:|
| Oracle TAS |7647|736|1343|3339|394|
| Self TAS |7090|949|1687|3136|394|
| Gated TAS |1799|3|7924|59|180|
| Self TA |6592|1460|1674|3137|331|

With self updates TAS recovered 498 more closed marks than TA but
assigned 3,136 third-track marks to a candidate. Its 7,090 correct
answers out of 11,175 issued include the cost of those errors. Gating
gave 1,799/1,861 correct at a high cost in coverage. Oracle and self
agree until the first error within an otherwise correct block. An
oracle history alone cannot undo a failed block.

Each cell below gives closed hits, closed errors and neither assignments.
The denominators are closed and neither counts, respectively.

| Step | Support | Oracle | Self | Gated | Self TA |
|---|---|---|---|---|---|
|1|1657 / 1062|1508 / 149 / 1062|1508 / 149 / 1062|326 / 0 / 23|1432 / 225 / 1062|
|2|1901 / 818|1490 / 133 / 673|1327 / 161 / 553|371 / 0 / 11|1223 / 267 / 553|
|3|2007 / 712|1536 / 152 / 571|1430 / 205 / 540|368 / 0 / 6|1323 / 315 / 540|
|4|2085 / 634|1574 / 146 / 508|1449 / 199 / 481|371 / 2 / 8|1352 / 303 / 480|
|5|2076 / 643|1539 / 156 / 525|1376 / 235 / 500|363 / 1 / 11|1262 / 350 / 502|
|BLE|6783 / 3082|5267 / 592 / 2646|4842 / 746 / 2478|1377 / 3 / 58|4533 / 1059 / 2480|
|SAV|2943 / 787|2380 / 144 / 693|2248 / 203 / 658|422 / 0 / 1|2059 / 401 / 657|
|closed|4150 / 0|3269 / 242 / 0|3221 / 286 / 0|782 / 2 / 0|2963 / 556 / 0|

The last row selects the 830 blocks containing only the two candidates
after scoring. Exact blocks were 338 oracle, 338 self, 40 gated and 277
TA. These easier cases cannot stand in for all blocks. Neither the seed
labels nor the supplied click stream come from the mono system.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_adeonline_roll.py ../inputs/ADEON ../inputs/adeonline-data
```

## Three-way decisions after scoring

The added plan at df052265c tests a distinct linear classifier trained
with a third class, neither. Use query features from the same opposite
site. Each candidate contributes the mean and absolute difference of
the two comparison vectors. Fit an 80-input softmax, weight dates equally
and keep the training mixture within date. Issue only at a candidate
score of 0.95 or more. No refit on the test site.

**The added rule missed its 2% neither cap at BLE.** It assigned 152
of 7,456 (2.039%, maximum 149). The extra coverage is a lead. The
fixed cutoff is not validated. Precision counts both kinds of error.
Coverage is correct assignments divided by all closed targets.

| Held site | Rule | Correct | Wrong closed | Wrong neither | Precision | Coverage |
|---|---|---:|---:|---:|---:|---:|
| BLE | Original gate |2039|5|138|93.45%|23.51%|
| BLE | Direct |4321|21|152|96.15%|49.82%|
| SAV | Original gate |767|0|3|99.61%|18.44%|
| SAV | Direct |1964|3|2|99.75%|47.22%|
| Both | Original gate |2806|5|141|95.05%|21.87%|
| Both | Direct |6285|24|154|97.25%|48.98%|
| Both | Direct at original counts |2925|2|25|99.09%|22.79%|
| Both | Original score gap at original counts |2817|7|128|95.43%|21.95%|

At each date's original number of assignments the direct model gained
116 correct at BLE and three at SAV. These ranks require the full date.
Under disjoint histories the direct model got 949/1,808 and 401/841
closed marks right. It still assigned 34/1,530 and 1/382 neither marks.
Omitting one date's scores at a time put BLE neither assignments between
1.77% and 2.27%, SAV between 0.06% and 0.27%. Minimum precision was
95.32% at BLE and 99.61% at SAV. With a separate scikit-learn 0.22.2
fit one extra SAV correct answer passed the cutoff. An independent
Newton solve reproduced the table. The nearest SAV score was about
0.000033 from the threshold. Neither discrepancy changes the verdict.

### Feedback with the same direct cutoff

On the original 2,719 blocks, direct self updates gave 3,007 correct,
16 wrong closed, 6,703 closed withheld and 64/3,869 neither assigned.
That is 3,007/3,087 correct among issued and 266 entirely correct blocks.
The original gate gave 1,799 hits and 180 exact blocks. Correct direct
assignments fell from 842/1,657 closed targets at step one to 436/2,076
at step five. A cautious update can leave the history stale.

| Site | Correct | Wrong closed | Closed withheld | Neither assigned | Exact blocks |
|---|---:|---:|---:|---:|---:|
| BLE |2015|9|4759|60/3082|179/1973|
| SAV |992|7|1944|4/787|87/746|

The updated rollout script reproduces the four earlier arms unchanged.
Use the same cache and environment as the [primary replay](id-adeonline-replay.md).

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_adeonline_neither.py ../inputs/adeonline-data
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_adeonline_roll.py ../inputs/ADEON ../inputs/adeonline-data
```

[Feedback order check](id-adeonline-order.md) · Restoring recency order reduced exact blocks on both sets.
