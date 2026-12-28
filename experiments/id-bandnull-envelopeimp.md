# Coarse spectral balance already favors the same annotated slot

Before injection, six bands selected the same-slot external ending **48/72** times. Keeping the native magnitude and phase selected it **43/72** times. Both picked it 9/14 times on the original disjoint subset. The pre-mixture ranking therefore gives no stable advantage to including phase. This comparison does not show that magnitude alone explains the thresholded recovery difference after mixing.

[Plan](id-bandnull-envelopeimp-plan.md) · [Code](id-bandnull-envelopeimp.py) · [Aggregate scores and block omissions](id-bandnull-envelopeimp.csv)

## Paired choices on the [#3236 quadruples](id-bandcopy-impostor.md)

Each cell counts a higher similarity to the earlier template for the same-slot donor than for the other-slot donor. There are no ties. Each quadruple contributes once before mixing.

| Panel | N | Six bands | Full magnitudes | Weighted phase | Phase alone |
|---|---:|---:|---:|---:|---:|
| All |72|48|40|43|42|
| Both flags match template |8|5|5|6|4|
| Only same matches, template Focal 0 |48|27|21|23|25|
| Only same matches, template Focal 1 |16|16|14|14|13|
| Greedy disjoint |14|9|9|9|7|

With equal weight for each of five blocks the four rates are 72.76%, 64.47%, 68.86% and 63.69%. Omitting one block puts weighted phase minus six bands between −8.82 and +3.46 percentage points. The disjoint difference ranges from −8.33 to +12.50 points. As in the [Focal audit](id-bandcopy-roleimp.md), all eight balanced comparisons come from block 7071. Only one survives the greedy selection. The perfect 16/16 six-band score occurs where the template and same-slot donor share Focal 1 and the other donor has Focal 0.

In 11 disagreements favoring the same slot only by weighted phase, the original masked detector after subtraction recovered the same and other additions 11 and 2 times out of 44 placements each. All 13 recoveries remain in four disjoint quadruples. The 16 opposite disagreements yielded 4 and 4 recoveries out of 64 each, with none in the four disjoint quadruples. Thus a few waveform matches may matter for recovery even where the coarse comparison favors the other donor. This conditional check reuses the parent decisions and their four shifts.

## What the phase control preserves

Use the original 180-frame stereo prefix template and each tapered ending before addition. Normalize each feature across both channels. In bins 6–45 (4–30 kHz), compare magnitudes by cosine either at native resolution or after root-summing squared magnitudes in six equal-width bands. The phase-sensitive score maximizes the real normalized inner product over common shifts of −12 through +12 samples. This is circular alignment of a band-limited snippet. A direct time-domain check matched every Fourier shift. The unit-magnitude version removes spectral weights. These are standalone choices without calibration or noise injection.

For 199 draws independently rotate each donor frequency using the same phase on both channels and reuse each clip's draw across comparisons. This preserves magnitude, interchannel phase and donor reuse. Weighted same-slot preference with equal block weights averaged 57.11% (5th–95th percentiles 42.68–72.30%) against 68.86% observed. The greedy figures were 55.54% (31.67–75.33%) against 71.67%. These descriptive controls retain shared acoustic structure and need not center at chance. The rotations do not simulate independent encounters.

[#3023](https://github.com/DenisSergeevitch/whales2human/pull/3023) matched clicks across channels inside a coda. The [phase-only template](phase-only-template-decay-plan.md) and [cross-recorder phase](cross-phase-plan.md) studies used S04. Here all external endings and templates come from one reused sw061b deployment on March 2, 2015. The patterns cannot separate caller, channel, position and annotation.

## Replay

Python 3.11, NumPy and SciPy. The parent script runs in scratch and its three aggregates must reproduce byte for byte. Supply its adjacent manifest, S07 WhAM from Paradise et al. and DSWP (CC BY 4.0), S19A from Assayag et al., and the pinned [external scorer](https://github.com/SeiOkami/whales2human/blob/b33a42156bdf05bd0047870badb58dbfbb1ac8fe/experiments/recheck-s07-nuisance-terminal/score.py). Only original code and aggregate outputs are included.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id-bandnull-envelopeimp.py ../inputs /path/to/score.py experiments/id-bandcopy-impostor.py
git diff --exit-code -- experiments/id-bandnull-envelopeimp.csv
```
