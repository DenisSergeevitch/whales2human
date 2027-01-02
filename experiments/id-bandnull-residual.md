# A residual veto retains 70 of 75 correct solo offers and passes 46 sums

The [planned](id-bandnull-residual-plan.md) extra gate rejected 763 of 809 previously issued two-input constructions (94.3%) and five of 75 correct solo issues (6.7%). **All five solo losses reuse click 10 of O.** Among 14 different donors the original rule answered correctly on 11 and the new rule on ten. All 46 passing sums had a 12 dB level difference.

| O relative to W | Original offers / 225 sums | Retained W | Retained O | Retained when both solos were correct / 150 |
|---|---:|---:|---:|---:|
|−12 dB|202|32|0|3|
|−6 dB|179|0|0|0|
|0 dB|147|0|0|0|
|+6 dB|128|0|0|0|
|+12 dB|153|0|14|4|

| O peak offset | Original offers / 225 sums | Retained W | Retained O |
|---|---:|---:|---:|
|−1 ms|184|0|0|
|−0.5 ms|186|0|0|
|0 ms|66|12|14|
|+0.5 ms|184|7|0|
|+1 ms|189|13|0|

Of 1,125 sums the new rule withheld 1,079, including 316 prior refusals. Restricting to the 30 donor pairs where both original solo answers were correct, the gate retained **seven of 587 previously issued sums** across 750 constructions and 55 of 60 correct solo issues. Three passing sums use O click 6 at −12 dB and +1 ms. Four use O click 8 at +12 dB and zero offset. Complete rejection fails. The planned partial rejection criterion passes on both panels.

## Calibration and checks

The [original experiment](id-bandnull-mix.md) crosses five W and nine O waveforms from clips 1360 and 1381 at 25 settings. Each of 45 folds removes one donor from each train before computing its delay templates and residual maximum. For each tested peak use its own M1 delay to align filtered channel 2 via a normalized Hann-windowed sinc. Fit a scalar gain to predict channel 1 on the central 120 samples. On the central 320 samples divide squared prediction error by channel 1 energy. Withhold above the maximum among the remaining 12 isolated clicks.

The limit was 3.2935% in 40 folds and 2.6635% in five folds withholding O click 10. W retained 45 of 45 solo answers. O retained 25 of 30, with 15 further original abstentions. Each answer repeats for different held-out partners. All original decisions reproduced. An explicit Fourier delay grid and separate least-squares calculation verified all donor and mixture scores to absolute tolerance 1e−10.

[Echo or pair](echo-or-pair/README.md) tested spectral rank against alternative paths across excerpts. This gate tests single-delay fit on one previously examined pair. Different multipath responses can also produce a large residual. Reused full-crop bandpass and noise estimates share context. The synthetic grid supplies no information about how often these mixtures occur or the contributors to the original doubled mark. Check independent recordings and controlled single-path inputs before interpreting field use.

[Code](id_bandnull_residual.py) · [Solos](id-bandnull-residual-solos.csv) · [Sums](id-bandnull-residual-sums.csv) · [Counts by level, shift and donor](id-bandnull-residual-summary.csv). Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandnull_residual.py ../inputs` using NumPy, SciPy, soundfile and [T-914 inputs](stereo-caller-label.sha256). T-2538 follow-up by @alitsvin with Codex. Credit to @egbred for M1, DSWP, Sharma et al., Paradise et al. and Assayag et al. for S07/S19A.

[Transfer to 45 disjoint pairs](id-bandnull-transfer.md) reduces the rejection rate among previously accepted sums from 94.3% on one pair to 44.21% with equal episode weighting. Correct solo offers fall by 7.59%. [A shifted copy](id-bandcopy-residual.md) can trigger the veto even with a single donor. Both checks reuse one day.
