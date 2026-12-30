# Replay the overlap test

[Question and decision](../../theories/failed/overlap-background.md) ·
[Plan](plan.md) · [Output](results.txt) · [Range hashes](ranges.txt)

Use Python 3.12 with NumPy (tested 2.5.5), plus SciPy (1.18.1) for the
independent check. Keep inputs outside the checkout. Use the same input
directory for both programs. No field annotations or network access are
required during scoring.

* Put the pinned [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  there as `retag.csv`. Assayag, Gero, Paradise and Diamant, DSWP recordings.
  [Terms unclear for the table](../../SOURCES.md#s19a-retagged-deployment),
  link only.
* Use the six original MAT filenames in [ranges.txt](ranges.txt) from
  [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., Mendeley
  Data [v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. The main
  program checks [full-file digests](../same-call/inputs.sha256) for
  complete downloads. Both check every used range.

To save bandwidth we used **only the ranges**. To repeat that option,
match filename and full SHA-256 in the [v2 catalogue](https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2).
For each row of ranges.txt read filename, suffix, start, length and
digest. Fetch bytes start through start+length−1 inclusive from
`https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/ID/file_downloaded`
using the catalogue file id. Check the Content-Range and save each
as filename plus a dot and suffix, for example `sw14_106aprh10.mat.fs`.
The two elements in `.angles` are pitch and roll. The six catalogue
hashes agreed with the original pins. Range hashes verify the bytes
used here and do not verify the rest of the archive.

From the root with INPUTS set to the external directory, run

```sh
python -I experiments/overlap-background/score.py "$INPUTS"
python -I experiments/overlap-background/check.py "$INPUTS"
```

Expect `advantage False` and `verified 8048 8294 9321`. No manual
judgement after input selection. The primary program checks the
comparison cohort, then fits on the wider schedules. Exact sign counts
out of 60 are for common shifts. Per-date counts out of 10000 include
resampled shifts for comparability with the independent draws.
The unshifted diagnostic is the same in both isolated designs.

The [first plan](https://github.com/ormeilu/whales2human/commit/3ffb9cd5ae6aaa194884f5ea1ea96eb69be8896c)
preceded scoring. We committed [primary results](https://github.com/ormeilu/whales2human/commit/6342b42070516d0bed95af66fee8bd9eadad1564)
and a [second plan](https://github.com/ormeilu/whales2human/commit/637ddba9f06b4d7276fce90b18bd4949c8abea68)
before opening [the draft](https://github.com/DenisSergeevitch/whales2human/pull/4292).
We ran this second check after opening it.

```sh
python -I experiments/overlap-background/score.py "$INPUTS" --late
```

Expect [0, 1, 1 and then 10000 in each design](late.txt).
The independent check also verifies the late pulse's noiseless gain.
For each ordered pair with start difference from −50 to 50 samples,
count the product of the fitted first differences at that lag in the
normal matrix. Replace the second curve by the injected one for the
cross product. Solve the three normal equations. The lag-zero product
for a single pulse divided by its fitted energy gives the isolated
gain. No tag samples enter this calculation.

## What the three fits separate

Let D contain first differences of the three class pulse trains. For
v = (1,−1,0) the contrast weights are w = D (DᵀD)⁻¹ v. Applying them to
differenced X returns the signed background error. Adding the two
opposite injections produces estimates error ±.012, so both succeed
exactly when the background error is inside (−.012,.012). This identity
does not apply after clipping. We refit explicit injections to check
the identity and verify noiseless recovery on every schedule.

On separate traces there are no products between different pulses in
DᵀD. Each isolated contribution is a function of its own background
offset. Using the same shift for every mark retains their covariances.
Drawing independently removes those covariances and leaves every
individual mean and variance unchanged. Thus the difference in exact
mean squared error between the two isolated designs equals the sum of
all off-diagonal covariances, counting both orders. The shared fit also
changes the weights. The printed white gain is the variance multiplier
for independent unit-variance increments, an artificial reference.

[check.py](check.py) uses SciPy's MAT reader on the verified elements,
a decimal schedule, convolution and direct least squares on both
signed traces. It obtains the isolated scores by correlating each
window with the differenced pulse and averaging by class. It shares
no analysis code with [score.py](score.py). Its first draft assumed
complete gap lists and stopped on invalid intervals and a 54-click
row. Using the planned Duration fallback for all 11 such rows restored
agreement. The main scorer already used that rule. The independent
check covers the primary estimates, not the clipping or latency checks.
