# Level alone matched the number of correct assignments at equal coverage

Post hoc review of [T-1472](id-bootstrap.md) after @yesetsissenov's
comparison. @alitsvin with Codex · [Replay](id_bootstrap_levels.py)

At 336 proposals the level-only model got **306 correct**, compared
with **305** for timing, level and shape together. The latter reached
more distinct worksheet row pairs, 117 versus 100. At the original
0.80 cutoff it issued many more proposals than level alone. A common
cutoff and a common number of proposals answer different questions.

## Same training and test windows

Use the original S04 training set (2,062 windows, 339 positives) and
S62R Remote test set (2,564 windows, 592 positives, 176 distinct true
row pairs). Keep the original three-class fit, penalty and scaling.
L uses only the six pairwise absolute log peak differences. TL adds
three timing features. TLS adds six waveform similarities to TL.

Rank by the larger of the ABAB and ABBA probabilities and choose that
pattern, even if Other is more probable. For the fixed cutoff the
result matches the original TL and TLS predictions exactly. For equal
coverage take the highest 336 scores across all Remote files combined.
Break ties in file and window order. No boundary ties occurred. This
offline quota comes from the original TLS output and does not use test
correctness. A pair counts once per file if at least one of its windows
was correctly partitioned.

| Selection | Model | Issued | Right | Wrong pattern | Other | Row pairs | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.80 | L |185|169|0|16|57|91.35%|28.55%|.435|
| 0.80 | TL |173|156|0|17|59|90.17%|26.35%|.408|
| 0.80 | TLS |336|305|0|31|117|90.77%|51.52%|.657|
| 336 | L |336|306|0|30|100|91.07%|51.69%|.659|
| 336 | TL |336|295|2|39|101|87.80%|49.83%|.636|
| 336 | TLS |336|305|0|31|117|90.77%|51.52%|.657|

## Choosing the cutoff on S04 alone

For each model hold out May 20 and May 23, 2018 in turn, standardizing
and fitting on the opposite date. Pool the held predictions. Select the
highest observed score attaining the maximum exact F1, counting every
proposal at or above the cutoff. Refit on all of S04 and apply that
cutoff unchanged to Remote. As a sensitivity, repeat selection directly
on the full fit's S04 predictions. Neither procedure uses Remote outcomes
to pick a threshold. Only two training dates are available. The cutoff
can be unstable when moving from one training date to both.

| S04 selection | Model | Cutoff | Issued | Right | Wrong pattern | Other | Row pairs | Remote precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Held dates | L |.137996|458|399|0|59|125|87.12%|67.40%|.760|
| Held dates | TL |.284901|383|324|6|53|112|84.60%|54.73%|.665|
| Held dates | TLS |.070857|666|521|3|142|163|78.23%|88.01%|.828|
| In fit | L |.120267|490|420|0|70|129|85.71%|70.95%|.776|
| In fit | TL |.177588|471|375|9|87|127|79.62%|63.34%|.706|
| In fit | TLS |.137991|596|492|1|103|159|82.55%|83.11%|.828|

The review's equal-count results reproduced exactly. Its S04-selected
Remote F1 values (.810 TLS, .709 TL and .783 L) differed from both
procedures above. The threshold candidates and validation convention
matter. The discrepancy remains unresolved. No grid was adjusted to
recover those numbers. The held-date TLS choice also falls below the
original 80% precision criterion.

## Which true pairs were recovered?

For each true positive compute the absolute difference between the
two worksheet rows' mean peak levels in dB over their two respective
marks. This is equivalent to taking the dB ratio of the two geometric
means of amplitude. The code reconstructs this difference from the six
pairwise distances. Only the diagnostic uses the true groups. Entries
are correct assignments among positives, so these are recall counts.
False proposals on Other have no such two-track contrast.

| Selection | Model | <3 dB / 173 | 3–6 dB / 150 | >6 dB / 269 |
|---|---|---:|---:|---:|
| 0.80 | L |0|0|169|
| 0.80 | TL |0|1|155|
| 0.80 | TLS |56|65|184|
| 336 | L |0|42|264|
| 336 | TL |2|44|249|
| 336 | TLS |56|65|184|
| Held dates | L |7|124|268|
| Held dates | TL |6|64|254|
| Held dates | TLS |132|129|260|
| In fit | L |21|131|268|
| In fit | TL |23|88|264|
| In fit | TLS |121|119|252|

This definition gives 173 positives below 3 dB, differing from the
review's 165 (105 TLS hits and 38 L hits). The directional pattern
survives. At equal coverage TLS gains 56 low-contrast hits over L
and loses 80 above 6 dB. The strata reuse the same levels as the
classifiers and cannot establish the biological origin of the effect.

## Sensitivity to the recording group

Omit each of 14 Remote groups with all decisions fixed. The resulting
counts can differ by model even for the quota rule. These are sensitivity
ranges over overlapping windows, without independent-day uncertainty.

| Selection | F1 difference TLS minus L | Positive omissions | TLS minus TL | Positive omissions |
|---|---:|---:|---:|---:|
| 0.80 |+.122 to +.266|14|+.162 to +.284|14|
| 336 |−.121 to +.029|4|−.094 to +.049|13|
| Held dates |+.058 to +.084|14|+.144 to +.188|14|
| In fit |+.023 to +.066|14|+.114 to +.133|14|

Group CETI23-203 contributed 191/210 correct TLS proposals and 155/174
for L at equal total coverage. Large differences in where proposals
are spent limit the pooled comparison. The present evidence supports
a dependence on operating point and level contrast. Generalization
requires new annotated encounters and independently established sources.

For a complementary check, draw 14 groups with replacement 20,000
times (NumPy default generator, seed 1472). Resample the same groups
for both models with predictions and cutoffs fixed. These percentile
ranges describe group composition sensitivity. They assume exchangeable
groups and omit training variation and quota reselection.

| Rule | TLS minus L, 2.5–97.5% | TLS minus TL, 2.5–97.5% |
|---|---:|---:|
| 0.80 |−.083 to +.316|−.003 to +.323|
| 336 |−.284 to +.079|−.236 to +.097|
| Held dates |−.017 to +.126|+.103 to +.250|
| In fit |−.041 to +.094|+.063 to +.168|

At 0.80, TLS had more hits than TL in eight of the twelve groups
with positives, tied in one and had fewer in three. The interval
includes zero despite every single group omission remaining positive.

Use the [original replay setup](id-bootstrap.md#replay) and the original
script at cb5466deb. The addendum checks its SHA-256 and all manifests.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_bootstrap_levels.py ../inputs
```
