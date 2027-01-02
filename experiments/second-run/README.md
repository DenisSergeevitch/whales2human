# A second train changes the answer at the same step

T-2648 · [#4627](https://github.com/DenisSergeevitch/whales2human/pull/4627) · @ivanbaluta · 29 December 2026 · exploratory

**The first 48 of 52 marks failed the [planned test](plan.md).** On both clocks the tag's acceleration was more consistent at the times obtained by reversing the gaps. Moving the window one click later changed the answer, just as in [the 55-mark train, #4621](https://github.com/ivanbaluta/whales2human/blob/2ce9809d43433dd3df0179f4895840738097c457/experiments/shared-run/README.md). Most of that change came from the score for the reversed gaps falling. Both trains came from the same descent on 10 April 2015 off Dominica.

## Why one click mattered

We compared short traces of acceleration at 48 marks. A higher score means the traces look more alike. The original order had to beat the reversed gaps and both 17 s shifts on **each** schedule, the original tag times and the aligned boat times. These schedules share a fit. We fixed start 1 for the decision and asked separately whether a loss to reversal on both clocks would turn into a pass on both at start 2.

| Clock | Original at 1 | Original at 2 | Change | Reversed at 1 | Reversed at 2 | Change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tag | 0.048947 | 0.050294 | +0.001347 | 0.051646 | 0.043397 | -0.008249 |
| Boat | 0.048180 | 0.049256 | +0.001076 | 0.052403 | 0.043317 | -0.009086 |

Reversal was the strongest decision control at both starts. Its decrease accounts for 86% and 89% of the change in the respective margins, using unrounded scores. The actual windows retain 47 marks when the start moves by one. The reversal reflects times about the midpoint of **each window**. Changing the endpoints can reposition the interior marks across the trace. A flip alone tells us little about the click that left the window.

- **Acceleration** passed at starts 2-5. All five windows share 44 marks. Even at starts 2 and 4, exchanging neighbouring gaps beat the original on both clocks. That diagnostic was outside the pass rule. The result gives little grounds to single out the exact order.
- **Magnetometer** passed at none of the five starts. Its -17 s shift beat the actual order throughout.
- **Earlier train** passed at starts 2-7 of eight on acceleration. Both trains missed at the fixed start. Dropping 10 April leaves zero dates. These are two examples of sensitivity to the boundary within a recording. They cannot estimate its frequency across whales or retest the trained [multi-date finding](../../discoveries/click-imprint.md).

## Which data were shared?

[The timing search, #4620](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md) matched boat file 43 to sw15_100b at dive start 22152 s. The same 307 of 308 marks matched within 30 ms at scale 0.99925 and shift 268.575 s. No movement entered this fit. #4621 had established that exactly two original trains reached 48 at this setting. It scored only the longer one. The 15 ms and fixed-scale alternatives had maxima of 39 and 38. This repeat is conditional on the original alignment.

The second train begins 30.172383 s after the last tag mark of the first. It covers boat ranks 135-186, tag opening ranks 152-203 and full tag ranks 14619-14670, counting from one. It spans 20.309683 s on the tag and 20.285 s on the fitted boat clock. The largest discrepancy is 15 ms on the 5 ms grid and 16.892 ms against original tag times.

| Raw sensor rows, union over both clocks | Rows on each side | In common |
| --- | ---: | ---: |
| New primary, actual times vs all 55-mark windows and controls | 196 and 642 | 0 |
| New primary vs its -17 s shift | 196 and 196 | 26 |
| New primary vs its +17 s shift | 196 and 196 | 26 |
| All windows and controls for the two trains | 551 and 642 | 46 |

We counted the raw rows read for the second differences, including interpolation endpoints with zero weight. Counting even the discarded extra shifts of reordered marks produced the same totals. The shifts can therefore sample some of the same motion. The new primary uses separate rows from the earlier train.

Of 28,462 unique marks on 100b, none of these 52 entered the 189 early training blocks used by [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md). All 52 entered the [#4268](../matched-search-rhythm/plan.md) late analysis. Of 292 late blocks, 137 pairs met that rule. Block 64 held 42 marks and paired with 14. Block 65 held 10 and paired with 182. No standard block of 48 lay wholly inside this train.

## Who clicked?

All 52 marks fell in [descent](../behaviour-labels/README.md). The position flag was clear throughout the check, including the shifts. According to the [camera estimates](../tag-names/names.txt), 100a had come off about 4,741 s earlier. We lack a second worn tag for comparison.

The phase interval mode on the boat was 3.055 ms, with 37 of 52 values within 0.1 ms. Distances to the other-day group J medians were 0.0825 ms for 5981, 0.1650 for 5979 and 0.3425 for 5987. The nearest exceeded the 0.05 ms limit, so the [pulse rule](../../theories/failed/photo-names.md) **abstained**. On the first train it had selected 5981 at the separation boundary. Photographs suggested 5979 as wearer. Photos also helped align clocks.

Neither input provides independently localized identities for these marks. Neighbours, echoes and vibration of the mount remain possible. This offline comparison assigns neither a caller nor a listener. A stronger test would fix the window boundary on a separate encounter with an independent [source label](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names).

## All scores

For each mark we interpolated five three-axis second differences at 10 Hz and normalized the resulting vector. The [untrained score](../shared-run/check.py) is the squared length of the mean of 48 such vectors. A is acceleration, M the magnetic comparison. Margin subtracts the largest of -17 s, +17 s and reversal from the original. Short shifts and adjacent exchanges are diagnostics. Values rounded to six decimals after scoring.

| Sensor | Start | Clock | Original | -17 s | +17 s | -0.25 s | +0.25 s | Reversed | Adjacent | Margin |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1 | tag | 0.048947 | 0.026706 | 0.020054 | 0.033375 | 0.037862 | 0.051646 | 0.048208 | -0.002699 |
| A | 1 | boat | 0.048180 | 0.024742 | 0.019706 | 0.032905 | 0.039570 | 0.052403 | 0.045170 | -0.004224 |
| A | 2 | tag | 0.050294 | 0.029107 | 0.024417 | 0.034158 | 0.042909 | 0.043397 | 0.052096 | 0.006898 |
| A | 2 | boat | 0.049256 | 0.027966 | 0.022038 | 0.033189 | 0.044221 | 0.043317 | 0.052331 | 0.005939 |
| A | 3 | tag | 0.055134 | 0.029545 | 0.031669 | 0.035648 | 0.049820 | 0.052999 | 0.054204 | 0.002135 |
| A | 3 | boat | 0.054119 | 0.028666 | 0.029406 | 0.034279 | 0.050856 | 0.048157 | 0.050875 | 0.005962 |
| A | 4 | tag | 0.060624 | 0.028099 | 0.030222 | 0.039906 | 0.053184 | 0.058217 | 0.062154 | 0.002407 |
| A | 4 | boat | 0.059134 | 0.027415 | 0.027656 | 0.038531 | 0.054446 | 0.052064 | 0.063094 | 0.007069 |
| A | 5 | tag | 0.062208 | 0.025154 | 0.027960 | 0.043383 | 0.051711 | 0.055768 | 0.060911 | 0.006440 |
| A | 5 | boat | 0.061377 | 0.024519 | 0.025264 | 0.042605 | 0.053667 | 0.055148 | 0.057152 | 0.006229 |
| M | 1 | tag | 0.011831 | 0.024479 | 0.010889 | 0.012588 | 0.013119 | 0.014658 | 0.010518 | -0.012648 |
| M | 1 | boat | 0.012491 | 0.025381 | 0.011561 | 0.010257 | 0.011051 | 0.014050 | 0.013599 | -0.012890 |
| M | 2 | tag | 0.008144 | 0.020872 | 0.010515 | 0.011251 | 0.009996 | 0.011166 | 0.008213 | -0.012728 |
| M | 2 | boat | 0.008441 | 0.020864 | 0.010959 | 0.009838 | 0.007960 | 0.011194 | 0.008006 | -0.012423 |
| M | 3 | tag | 0.006223 | 0.021246 | 0.013806 | 0.008670 | 0.008545 | 0.008718 | 0.005300 | -0.015023 |
| M | 3 | boat | 0.006546 | 0.020964 | 0.014359 | 0.007242 | 0.006779 | 0.009884 | 0.007318 | -0.014418 |
| M | 4 | tag | 0.006089 | 0.022420 | 0.012151 | 0.008134 | 0.008458 | 0.006093 | 0.006136 | -0.016330 |
| M | 4 | boat | 0.005877 | 0.022294 | 0.012587 | 0.006846 | 0.007168 | 0.007022 | 0.005815 | -0.016417 |
| M | 5 | tag | 0.007334 | 0.018905 | 0.011391 | 0.008361 | 0.011209 | 0.008818 | 0.006101 | -0.011571 |
| M | 5 | boat | 0.006591 | 0.019077 | 0.011743 | 0.007188 | 0.010036 | 0.008598 | 0.007178 | -0.012485 |

## Replay

From the repository root use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. Put the following inputs outside the checkout under `D`.

- `S120/IPI_dataset.xlsx` from [Mevorach et al., Project CETI and DSWP](../../SOURCES.md#s120-dominica-pulse-intervals), 547f93d
- `S429C/clall.txt` from [Tiago A. Marques and the field teams](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), supplement f35af43
- `S06/sw15_100bprh10.mat` from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture), v2. See the [input commands](../click-imprint/README.md#inputs-and-commands) for this file and the click list.

The [script](repeat.py) uses the repository's [wear table](../behaviour-labels/deployments.csv), [position and phase labels](../behaviour-labels/bouts.csv), [dive bounds](../labels-use/dives.csv) and [reported reference values](../photo-names/output.txt). It checks the input hashes. The [matcher](../five-dives/match.py) and [first check](../shared-run/check.py) are byte-identical to the same paths in #4621. Both are included so this replay works before that branch merges.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/second-run/test_repeat.py
python3 -I experiments/second-run/repeat.py "$D"
```

Expect seven tests, lengths `[55 52]`, zero complete prior blocks, `primary pass False same change as #4621 True`, four joint wins for A and zero for M. The pulse rule abstains. A separate implementation read the original inputs, searched by FFT and reproduced the timing, block counts, sensor overlaps and pulse check. All 140 scores agreed within 1e-10. Replaying #4621 reproduced its 224 scores to 12 decimal places.
