# Can one extra click move a four-click pulse estimate twice?

**It can, but the prediction of at least 10% failed on both dates.**
One added click pulled the estimate to both imposed delays in
121/4,288 trials (2.82%) on 20 May and 11/1,312 (0.84%) on 23 May.
Adding four competitors looked much stronger until we required
the second series to keep its own rhythm.

T-615 · [#665](https://github.com/DenisSergeevitch/whales2human/pull/665) ·
@weals-theater with OpenAI Codex · [First plan](https://github.com/weals-theater/whales2human/commit/c86fa858dd4d064803781ca9bdf5cc58ac1e073d) ·
[Replay](../../experiments/README.md#moving-one-competing-click)

## Why move the same click twice?

Pulse spacing inside a click might help [check who called](../current/voice-marker.md).
In [#628](https://github.com/DenisSergeevitch/whales2human/pull/628)
17/70 table values matched the gap to a competing click.
[@yes-i-like-pina-coladas in #602](https://github.com/DenisSergeevitch/whales2human/pull/602)
showed that added clicks can induce long readings on a receiver.
Here we test a short 2–5 ms lag summed over **four** windows, as
in [#615](https://github.com/DenisSergeevitch/whales2human/pull/615).
That estimator already failed to recover worksheet intervals reliably.

Pair rows from one file. Add a click from the second row to the
corresponding window of the first. Place its peak 2.50 ms later,
then 4.50 ms later. Keep both waveforms and the other three target
windows fixed. Match peak magnitudes, add without clipping and
preserve each centered 600-sample component with zero padding.
Sum four absolute autocorrelation curves, each divided by its own
window energy. Take the earliest maximum. A success needs readings
within 0.10 ms of **both** delays on the two respective runs.

For a control add the **signed** autocorrelations of the components
before taking the absolute value and normalizing. This equals
half the sum of the signed autocorrelations of the sum and difference
waveforms. Removing only products between the two sounds keeps
their internal structure. Translating a complete component leaves
its autocorrelation unchanged. The control therefore cannot follow
both delays. Its zero is a check on the mechanism, not a chance rate
or a correction applicable to unknown sources.

## Original test

We used the 27 launch [S04](../../SOURCES.md#s04-may-recordings) pairs
from Gubnitsky, Mevorach, Gero, Gruber and Diamant, skipping the
known extra views. Only mark times entered from the worksheets.
Remove both copies of cross-file same-date rows matching in count
and all gaps within 2 ms. Exclude windows near another mark. No
edge failures, flat peaks or identical or sign-reversed windows
across surviving rows. Approximate repeats can remain.

| May 2018 | Rows | Short or unordered | Matching rows | Close | Unpaired | Pairs / files |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 586 | 4 | 15 | 23 | 8 | 268 / 18 |
| 23 | 172 | 2 | 0 | 0 | 6 | 82 / 9 |

Pair successive eligible rows by first mark within file, without
reuse. Each pair gets one vote averaging 16 trials (two directions
× four slots × two polarities). Each control uses eight as polarity
drops out. The unchanged target and constant 3.20 ms cannot follow
both either. The first two hit columns include dual hits.

| May | Trials | 2.50 ms | 4.50 ms | Both | Neither | Control both | Pairs with any success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 4,288 | 385 | 178 | 121 | 3,846 | 0/2,144 | 36/268 |
| 23 | 1,312 | 29 | 18 | 11 | 1,276 | 0/656 | 4/82 |

Omitting any file gives 2.25–3.00% and 0.45–0.98%. Just files 7
and 8 supply all 11 on the 23rd. Both dates cleared 25 pairs in
three files and a positive excess after any file omission. Both
missed the 10-point threshold. Two reused dates do not support a
population interval from these repeated trials.

- sw140b_Coda_33, target 12, donor 13, position one. Both polarities
  give 150 then 270 samples. The control stays at 145.
- sw140b_Coda_13, target 17, donor 20, positive addition. Each
  altered window alone follows the gaps (151→271, 156→276, 144→264,
  150→270 samples). Every single replacement leaves the pooled
  answer at 200 both times. Neither example touches the level limit.

## When interference repeats

The altered window alone followed both gaps in 1,228/4,288 and
319/1,312 trials. We then moved **all four** donor clicks separately
to impose the same gap. Each trial fixes direction and polarity.
“Halves” requires the odd and even sums to give lags within six
samples of the gap and each other at both settings. The last
column also requires the full estimate to follow both.

| May | One changed | All four changed | Halves | Full and halves |
| --- | ---: | ---: | ---: | ---: |
| 20 | 121/4,288 | 319/1,072 | 209/1,072 | 208/1,072 |
| 23 | 11/1,312 | 65/328 | 38/328 | 36/328 |

**Correction.** The [interim note](../../experiments/lag-switch-plan.md#after-20-may-and-before-scoring-23-may)
called the 209 a subset of 319. In sw140b_Coda_25, target 45,
inverted donor 43, the halves give 150 and 145 samples at the
first gap. The full pick is 143, one sample outside tolerance.
Both original counts remain unchanged.

Halving then doubling donor level gave 83 and 72 single successes
on the 20th, 5 and 7 on the 23rd. Cropping to the target window
and re-centering gave 137 and 11. No control tracked both after
cropping, where invariance is no longer guaranteed. Removing
pairs with any sample at ≥.999 full scale left 90/2,448 and 5/128.
Just **eight pairs** remained on the 23rd.

[After seeing 20 May](https://github.com/weals-theater/whales2human/commit/d8b64de376487d9097680b57061bb270ccdf2a3a)
we separated the energy denominator from lag products. Allowing
interaction only at zero lag gave zero single successes on each
date. Interaction only at nonzero lags gave 121 and 11, matching
the totals of the full test.

## What if the second series keeps its rhythm?

These checks are post hoc. Native peak ratios were outside 0.5–2
in 1,206/2,144 and 278/656 directed window comparisons. Use the
original levels, positive addition, align at the supplied **marks**
and crop to the target windows. Keep the same pairs.

[Timing check](https://github.com/weals-theater/whales2human/commit/b38f8806652df1c90509914462ae416c31289f59).
Subtract corresponding peak times. One integer shift can put
all four differences within six samples of a chosen lag only if
their range is ≤12 samples. The minimum worst error is half the
range rounded up. Its minima across the paired rows were 75 and
128 samples. Even among all within-file combinations of the
paired rows (12,172 and 2,358), the closest errors were 37 samples
(sw140b_Coda_27 rows 19/23) and 70 (sw143a_Coda_5 rows 4/10).
Marks alone give 38 and 70. These dependent combinations check
timing only. An estimator might still move without four alignments.

[Direct test](https://github.com/weals-theater/whales2human/commit/26063322230c818c906c3ee609cfddbbc0bbdaa8).
Compare positioning each donor click separately with anchoring
one mark at the desired delay and shifting all four snippets by
that same amount. Include every partial overlap, even of different
ordinals. The added signal is zero outside the four snippets.

| May | Move separately | One shift | Anchor alone | Full and halves, separately | Full and halves, one shift |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 | 103/536 | 49/2,144 | 46/2,144 | 60/536 | 0/2,144 |
| 23 | 23/164 | 4/656 | 4/656 | 18/164 | 0/656 |

One shift tests each direction four times, once per anchor.
991 and 309 trials had another overlap of at least one sample at
either placement. Against the anchor alone there were eight gains
and five losses on the 20th, none on the 23rd. Excluding near-limit
pairs gave 41/1,224 and 1/64 full successes with one shift.

## What survives

One competitor can move the pooled estimate to two imposed gaps.
Most single additions failed that strict test. Smaller errors
remain possible. Repeated interference at a forced spacing can fool
both halves. Keeping the measured rhythm gave no joint success here.
A delayed copy of one source might repeat more regularly than two
different rows.

A second implementation decoded with FFmpeg and used Fourier
correlations. All 46,200 primary lag entries including controls
agreed exactly. Separate calculations reproduced the timing bounds,
intersections and one-shift counts. This checks arithmetic on the
same recordings. Neither source identity nor the rate of natural
interference is known. Localize two arrivals independently, verify
a clear view of the same click on another sensor and measure pulse
intervals blind to the overlap before relying on this voice marker.
