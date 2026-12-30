# Original group positions helped more during testing at 10 Hz

T-2648 · @ivanbaluta · [#4818](https://github.com/DenisSergeevitch/whales2human/pull/4818) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/cf6992214c1d8ab0c31355d6feafc16b751b4070/experiments/group-stages/plan.md) · [Program](../../experiments/group-stages/crossing.py) · [Tests](../../experiments/group-stages/test_crossing.py) · [Full output](../../experiments/group-stages/results.txt)

**Restoring the original group positions added 1.04 percentage points of recognition accuracy during testing and 0.39 during training.** The paired difference was +0.65 points (95% interval +0.29 to +1.02). Both stages helped in this synthetic comparison at 10 Hz after second differences. On raw samples and at 12.5 Hz we could not tell which stage helped more.

## The two mixed placements

[In #4776](https://github.com/ivanbaluta/whales2human/blob/57465172f6cb8091a5d1ea4fbf12dfdbae01af27/theories/current/pulse-groups.md) both halves of a record changed together. Each artificial pulse is split between two neighboring samples. Swapping their amplitudes changes the timing of the pulse relative to the read. After second differencing (D2), some nearby pulses share a filtered sample.

- **F** keeps both members of each overlapping pair unchanged and swaps the rest. This is the original placement of unchanged groups, called free in #4776.
- **G** relocates the groups of consecutive unchanged marks within each block, preserving their lengths and order. It keeps the same number of pulses unchanged. Only the decisions about swapping amplitudes move.

The [T-2648 estimator](../../experiments/click-imprint/score.py) fits a template on 32 early blocks against backgrounds 17 seconds before and after the listed times. On each late window it chooses between the listed rhythm and the reverse order of its gaps with the same endpoints. We paired each early template with both sets of late windows, keeping all times, alternatives and noise fixed.

| Training | Testing | Code | Unshifted accuracy at 10 Hz, D2 |
| --- | --- | --- | ---: |
| Relocated | Relocated | GG | 71.094% |
| Original | Relocated | FG | 71.428% |
| Relocated | Original | GF | 72.080% |
| Original | Original | FF | 72.518% |

The primary comparison was **GF minus FG**. Original groups only in testing beat original groups only in training. The four scores are means over the same records and read methods. All differences below use unrounded votes.

## How the two stages contributed

We changed one stage at a time and averaged its gains over both settings of the other stage. This gives half of any interaction to each stage. The gains sum to the 1.424 points previously observed between FF and GG. Their difference equals GF minus FG.

| Stage switched from G to F | Other stage uses G | Other stage uses F | Mean gain (95%) |
| --- | ---: | ---: | ---: |
| Training | +0.334 (+0.087 to +0.582) | +0.437 (+0.152 to +0.723) | +0.386 (+0.126 to +0.646) |
| Testing | +0.987 (+0.771 to +1.202) | +1.090 (+0.872 to +1.308) | +1.038 (+0.830 to +1.247) |

Both stages gained under either setting of the other stage. The interaction FF - FG - GF + GG was +0.103 points (-0.015 to +0.222). The interval leaves open a small advantage from using matching rules. It does not establish additivity.

## When the comparison was less clear

For the read methods, L blends two adjacent samples linearly and N takes the nearest one. The first letter describes training. The primary score A weights all four methods equally.

| Read method | GF minus FG in points (95%) |
| --- | ---: |
| LL | +0.901 (+0.460 to +1.343) |
| NL | +0.765 (+0.269 to +1.261) |
| LN | +0.545 (-0.002 to +1.093) |
| NN | +0.399 (-0.036 to +0.834) |
| A | +0.653 (+0.286 to +1.020) |

- GF beat FG in 24 runs, tied once and lost in seven. Run 0 gave +0.73 points and run 7 gave -0.49. Omitting one run at a time gave estimates between +0.60 and +0.75. The standard error from sampling group placements alone was 0.034 points.
- LL gained 806 correct choices and lost 363 across draws. In run 0, draw 0 it gained at late block 0, start 1 and lost at block 11, start 0 (zero-based). Nearest reads during testing gave less certain stage differences. The intervals by method do not directly test differences between methods.
- On raw samples at 10 Hz the training gain was +0.287 points (+0.095 to +0.478) and the testing gain +0.058 (-0.128 to +0.243). The direct difference was -0.229 (-0.519 to +0.062). At 12.5 Hz GF minus FG was -0.028 (-0.159 to +0.102) after D2 and -0.060 (-0.142 to +0.022) on raw samples. One individual method went the other way at 12.5 Hz on raw samples, NL at -0.273 (-0.452 to -0.094).
- Noise was shared, so its GF minus FG difference is zero by construction. With an unrelated pulse schedule the primary difference was -0.080 (-0.281 to +0.120). Controls stayed neutral and alignment passed in all 64 combinations of placement, read, rate and operator. The separate opposite-shift prediction passed in 36.
- Intervals are individual two-sided 95% Monte Carlo t intervals on 32 paired records (31 degrees of freedom). We averaged decisions across 16 relocations within each record. Each of 48 late blocks supplied two windows sharing 47 of 48 marks. Both starts saw all 49 pulses. No pooling of windows, methods, draws or rates as independent records. No exclusions, abstentions, ties on individual choices or multiple-comparison adjustment.

This exploratory test reuses synthetic records. Placement also changes local energy and which fractional sample positions and short gaps are protected. It gives no field clock precision or evidence about callers or listeners. A next test could hold the fitted template fixed and separate the change in the listed rhythm's score from the change in the reversed rhythm's score.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/group-stages/test_crossing.py
python3 -I experiments/group-stages/crossing.py
```

Expect nine tests. Under `Hz 10 D2` look for `A GF-FG 0.65257 0.28550 1.01963 positive`. T is the mean training gain, V the mean testing gain and J the interaction. Matrix shifts follow 0, -1, +1, training first. D is the drop from zero shift when only training moves one sample earlier or later, averaged over signs. I uses raw samples.

Five helper programs are unchanged from #4776. All FF, GG and corresponding control projections matched exactly. On run 0, draw 0 the mixed placements also agreed with direct splicing before filtering on both rates and schedules. An independent implementation regenerated the records and recomputed the fits. All 43,794,432 choices agreed. The maximum absolute difference across 87,588,864 projections was below 1.2e-14.
