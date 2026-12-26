# Equalizing residual calibration size changes the contrast by 0.30 points

Averaging over every three-click subset from each row raised rejection
of previously issued mixtures from **44.21% to 45.84%**. It also
raised losses of correct solo offers from **7.59% to 8.92%**.
The difference grew by just 0.30 percentage points. The change stayed
positive after every episode omission, meeting the [planned sign
check](id-bandcopy-size-plan.md). The size change alone leaves most
of the gap from the original 94.3% one-pair mixture rejection intact.

| Support | Pairs | Full → six, mean cutoff | Mixture rejection | Correct solo loss | Difference | Change under omissions |
|---|---:|---:|---:|---:|---:|---:|
| All |45|16.45 → 16.21%|44.21 → 45.84%|7.59 → 8.92%|36.62 → 36.92 pp|+0.11 to +0.48 pp|
| Both original solos correct |39|14.19 → 13.92%|46.75 → 48.65%|8.66 → 10.26%|38.10 → 38.39 pp|+0.11 to +0.51 pp|

Rates use equal pairs within each of five episodes and equal episodes.
The difference weights the two conditional losses equally. It does
not measure deployment utility. On all pairs it improved on ten,
worsened on four and stayed unchanged on 31. Episode 1252 alone
lost 0.40 points. [Episode and omission results](id-bandcopy-size-summary.csv)
show both panels.

## Why removing calibration examples often has little effect

Full calibration uses 6–38 clicks after withholding both donors.
Thirty-three pairs have exactly three remaining O clicks. The balanced
sample must retain all three there. If their maximum dominates, even
a large reduction in W examples cannot move the limit.
A post-score count (forced in the pair table) confirms that every
subset must contain a maximum in 928 of 1,806 folds, including
every fold on 31 of 45 pairs.

Across the 45 pairs, the rank correlation between full cutoff and
calibration count was −0.113 (−0.258 to +0.035 across omissions).
The correlation between cutoff and absolute template delay separation
was +0.147 (−0.046 to +0.296). Neither association has a stable sign.
The full and balanced cutoffs rank almost identically (ρ = 0.996).

Mixture rejection was higher at lower full cutoffs (ρ = −0.649) and
larger template delay gaps (ρ = +0.525). At six calibration clicks,
these become −0.657 and +0.515. The gap is a stereo delay difference
in microseconds, without a calibrated bearing. The threshold enters
the decision mechanically. [Pairwise correlations](id-bandcopy-size-correlations.csv)
are descriptive and do not separate geometry, path conditions or
selection by the original M1 rule.

## Exact expectation and replay

Keep the original M1 decisions and both full delay templates. For
each held-out combination, let b and n denote the number of row
residuals strictly below an issued score and the total remaining.
The row probability is C(b,3)/C(n,3). Multiply across W and O to
obtain the exact rejection probability. This preserves cutoff ties
and averages over a shared subset per fold. A second calculation
crosses the multiplicities of all triple maxima from each side.
No threshold from 1360/1381 is substituted.

In pooled repeated counts, expected removals change from 18,700
to 20,287.22 of 35,213 mixture offers, from 201 to 337.45 of
3,213 correct solos and from 9 to 11 of 31 wrong solos.
[Pair rows](id-bandcopy-size-pairs.csv) give exact fractional counts.
The [script](id_bandcopy_size.py) checks hashes of the original
selection and results and verifies the counts for every pair.
Supply the [T-914 inputs](stereo-caller-label.sha256) and the frozen
[transfer code](https://github.com/alitsvin/whales2human/blob/3eeb18e3207509d24fd8c251098d7b6e8e9280b0/experiments/id_bandnull_transfer.py)
in the second argument with stereo_caller_label.py and its manifest.
Use NumPy 2.3.5, SciPy 1.17.1 and soundfile 0.13.1. In a combined
checkout run

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandcopy_size.py ../inputs experiments
```

Exploratory T-2538 control by @alitsvin with Codex. Credit to @egbred
for M1, DSWP, Paradise et al. ([S07](../SOURCES.md#s07-wham-clips))
and Assayag et al. ([S19A](../SOURCES.md#s19a-retagged-deployment)).
One sw061b day and digital mixtures cannot establish real collision
rates or source identity. An independently recorded deployment with
long calibration series on both sides would allow a stronger check.
