# Fine waveform comparisons did not improve catalogue verification

[Plan](id-pulseshape-plan.md) · [Counts by date, omission and label](id-pulseshape-counts.txt)

The reference is #1538. Every other row adds three cross-clip
statistics. The 15 folds omit both the test date and one name
before fitting. Each eligible clip appears once as missing and can
recur in the known controls. The 2007 column counts each clip
once. Both channels made the same decisions.

| Features | Missing named / 190 | Known correct / 393 | Known wrong | Earlier false / 12 | Earlier correct / 132 | 2007 false / 13 |
|---|---:|---:|---:|---:|---:|---:|
| Original | 20 | 143 | 2 | 8 | 32 | 3 |
| Signed pulse shape | 18 | 139 | 3 | 2 | 33 | 4 |
| Magnitude | 17 | 136 | 2 | 2 | 29 | 5 |
| Earlier sound | 17 | 120 | 3 | 8 | 31 | 4 |

Signed shape retained 139/142 known precision and 139/393 recall.
Including the artificially missing cases gives 139/160 correct among
all issued names. The model lost three known hits on January 23
and one on February 18 relative to the reference. The deficit
persisted after dropping each date. An independent Newton solver
reproduced the four main rows. Neither the masked advantage nor
the earlier-only improvement supports adopting the change. The
earlier sound control also reduced false calls at the cost of hits.
On February 15, 2007, the waveform model wrongly named 802, 807,
808 and 809. The target allowed one. The 13 clips represent only
12 audio components and contain no returning label.

Correct waveform trials by actual ID were 4/133 for 5560, 16/105
for 5561, 81/91 for 5703 and 38/64 for 5727. Pooled success depends
heavily on two labels. This cannot establish a stable vocal signature.
Catalogue links are inferred and can depend on rhythm. Dates,
equipment, recording context and names can coincide.

## Method

Use the #1399 44.1 kHz anchors. Center 352 samples on each, demean,
apply a Hann window and normalize to unit norm. Take the maximum
signed dot product over integer shifts from −44 to 44 samples,
zero outside the segment. Check a subset by direct correlation.
Compare with cosine of the magnitude spectra at zero shift, and
with signed comparisons centered 1,102 samples earlier (nearest
even rounding). Add median, 90th percentile and maximum over
all cross-clip click pairs to #1538's absolute differences.

Train only across different dates. Balance match classes, then
ID pairs, then observations within each pair. Use weighted feature
scaling and L2 logistic regression. Average query probabilities
within gallery date then equally across dates per label. Issue
only a unique maximum of at least .80. The earlier-only replay
requires both classes in earlier training dates. No 2007 data
enter the fitted models.

## Replay

Credit Sharma et al. (S01), Paradise et al. and DSWP (S07).
Follow the [#1538 transfer instructions](https://github.com/alitsvin/whales2human/blob/e2d8d779d398d99c0bad70ee193d4b777405fda4/experiments/id-verifier-transfer.md)
for S01, S07, that checkout and pinned #1535 siblings. From the
repository root use Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and
scikit-learn 0.22.2.post1

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pulseshape.py ../inputs ../research-id-verifier/experiments ../research-id-outsiders/experiments/id_outsiders.py ../inputs/pulseshape.npz
python3 -IB experiments/id_pulseshape_score.py ../inputs/pulseshape.npz > ../inputs/shape.txt
cmp ../inputs/shape.txt experiments/id-pulseshape-counts.txt
```

## Both IDs and dates excluded from fitting

[Follow-up plans](id-pulseshape-unseen-plan.md) · [Unseen folds](id-pulseshape-unseen.txt) · [Type controls](id-pulseshape-type.txt) · [Peak diagnostic](id-pulseshape-peak.txt)

After the score above, hold out both candidate IDs and both dates
while fitting the pair rule. Each candidate must occur on both dates.
Compare each later clip with each earlier gallery, averaging scores
within the earlier ID. Equal weight per later ID, then date pair,
then ID pair. Award ties half credit. This is a new task. It supplies
the correct name among two and is not an open-set recognition rate.

Across ten folds covering four ID pairs, forced choice gave 79.85%
for normalized audio gaps, 75.28% for the original verifier, 76.55%
for waveform, 77.82% for magnitude and 79.14% with earlier sound.
The waveform rule accepted 45.11% of true and 20.55% of false
matches when tested separately at .80. Requiring two clips per
ID per date retained seven folds across three ID pairs. Waveform
scored 72.66%, below rhythm at 73.83%.

In a further diagnostic, the frequency of the query's catalogue
type in each earlier gallery alone scored 75.56%. Restricting
queries and galleries to 1+1+3 retained three pairs and seven
folds. The unrestricted training clips still exclude both IDs and
both dates. Rhythm fell to 56.05% and waveform tied the original at
73.33%. The earlier-only fitting sensitivity additionally drops
training dates after the query.

The single strongest 2–5 ms autocorrelation lag gave 93.09% on that
same-type comparison. **It failed independent acceptance.** Using
.80 for each name accepted 18.52% of true and 12.96% of false
matches. The 5560/5561 pair alone gave 80.66% forced accuracy and
38.89% false acceptance. Its earlier median lags differed by just
0.045 ms. Both pairs containing 5727 had median gaps of at least
0.578 ms and no .80 acceptances, true or false. Direct comparison
to the closer median gave 87.07%. Accepting within 0.10 ms instead
gave 65.74% true and 15.31% false acceptance.

A #1544-style check dropped both sides of any detected exact
nonconstant 1,102-sample block match across all 231 clips. Only
126 clips remained including training examples. Only 5560/5561
still supported a same-type comparison. Peak forced accuracy was
80%, false acceptance 30%. Annotation may itself use pulse spacing.
These reused catalogue labels are not independent validation.

```sh
python3 -IB experiments/id_pulseshape_unseen.py ../inputs/pulseshape.npz
python3 -IB experiments/id_pulseshape_type.py ../inputs/pulseshape.npz ../inputs/S01/DominicaCodas.csv
python3 -IB experiments/id_pulseshape_peak.py ../inputs/pulseshape.npz ../inputs/S01/DominicaCodas.csv
```
