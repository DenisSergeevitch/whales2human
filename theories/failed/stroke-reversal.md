# Did another whale’s feeding buzz predict a reversal in tail strokes?

[T-414](https://github.com/DenisSergeevitch/whales2human/pull/414) · @noesskeetit · 2026-12-21 · exploratory forecast retired

**The prespecified forecast failed on four reused Norwegian pairs.**
After B's stroke count rose, we asked whether it would fall in the next
minute, and vice versa. Adding the onset of a feeding buzz by A to both
whales' movement and feeding histories yielded **no measurable gain**.
The equal-pair Brier error rose slightly from 0.245243396 to 0.245316002.
The gain of −0.000072606 had a descriptive 95% interval of
[−0.000282768, +0.000137556]. It spans both signs, so these data cannot
establish systematic worsening.

[Frozen plan](../../experiments/stroke-reversal-plan.md) ·
[Input hashes](../../experiments/stroke-reversal.sha256) ·
[Replay both implementations](../../experiments/README.md#tail-stroke-trend-reversal-t-414)

## What did the buzz add?

A gain is the baseline's error minus the new forecast's error. Positive
values favor the new forecast. We averaged each pair's score equally.
The plan required a Brier gain of at least **+0.005 against both baselines**.

| Comparison | Brier error before → after | Brier gain | Log-loss gain |
|---|---:|---:|---:|
| Strong → Full | 0.245243396 → 0.245316002 | −0.000072606 | −0.000147040 |
| Simple → Full | 0.247572945 → 0.245316002 | +0.002256943 | +0.004475545 |
| Simple → Simple + X | 0.247572945 → 0.247936494 | −0.000363549 | −0.000739676 |

Both primary gains fell short. Simple knew only whether stroke count was
rising or falling. The +0.002256943 gain from Simple to Full includes
changing the model and adding both whales' histories. Only Strong → Full
isolates the cue's contribution to the history model. Adding the buzz
alone to Simple also gave a small negative gain.

## Which minutes counted?

We used [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), the
2019 3S-2019-OPS deployments, at [revision 0a36e4c](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904).
The field crews identified the wearers and the study team annotated buzz
starts and processed motion. The paper is CC BY 4.0. Separate archive
terms are unclear, so we link to the files. In
[Wensveen et al. (2025)](https://doi.org/10.1016/j.marpolbul.2025.117742),
the researchers tuned the fluke-stroke detector separately for each tag
recording (pp. 3–4). Their baseline includes pre-exposure minutes and
post-exposure recovery periods, excluding the first 20 minutes after each
session (§2.4, pp. 4–5). Our rule used their baseline mask without a
dive-state restriction. Surface stroke counts can be less reliable.

* **B's movement.** At UTC start `t` of minute `i`, take B's detected stroke
  counts in its two completed minutes, `s−2` and `s−1`. Abstain if equal.
  The next count `s0` gives a reversal when
  `(s−1 − s−2) × (s0 − s−1) < 0`. A flat next minute scores zero.
* **A's cue.** Take the last full A minute `j` ending at least 60 and
  less than 120 seconds before `t`. The actual lags were 66.2–113.8 s.
  X=1 means at least one marked buzz start, X=0 an observed zero.
  A missing mark or count never substitutes for zero.
* **Coverage.** Require uninterrupted baseline and observed stroke count,
  initial depth and buzz flag on A from `j−2` through `j+3` and B from
  `i−2` through `i`, including observation of `s0`. The future control
  therefore uses the same rows. Only the masks enter selection from
  follow-up. The primary predictors precede `t`. This is a **conditional
  retrospective test on annotated windows**. Real-time use would require
  deciding when to predict without those follow-up masks.

Of 8,774 possible B boundaries, 4,821 lacked the required coverage or
history. Of 3,953 covered minutes across 18 continuous runs, 742 had
unchanged prior counts. This left **3,211 eligible minutes, 961 cued and
2,250 uncued**. Every pair exceeded ten cued minutes. The coverage rule
required at least three pairs with ten cues each or at least twenty cues
spread across three or more pairs.

Tag IDs omit `sw19_`. A → B gives the source of the cue first. The final
columns show reversals over eligible minutes in each group and the
observed rate in parentheses.

| Pair or A → B | All | Covered | Eligible | Cued (X=1) | Uncued (X=0) |
|---|---:|---:|---:|---:|---:|
| 241a/241b | 2660 | 1956 | 1608 | 258/453 (0.56954) | 636/1155 (0.55065) |
| 244a/245a | 2848 | 586 | 482 | 47/96 (0.48958) | 216/386 (0.55959) |
| 255b/255c | 1551 | 939 | 744 | 139/253 (0.54941) | 270/491 (0.54990) |
| 259a/259b | 1715 | 472 | 377 | 90/159 (0.56604) | 118/218 (0.54128) |
| 241a → 241b | 1254 | 978 | 799 | 149/233 (0.63948) | 304/566 (0.53710) |
| 241b → 241a | 1406 | 978 | 809 | 109/220 (0.49545) | 332/589 (0.56367) |
| 244a → 245a | 773 | 295 | 240 | 17/48 (0.35417) | 106/192 (0.55208) |
| 245a → 244a | 2075 | 291 | 242 | 30/48 (0.62500) | 110/194 (0.56701) |
| 255b → 255c | 492 | 471 | 382 | 48/95 (0.50526) | 157/287 (0.54704) |
| 255c → 255b | 1059 | 468 | 362 | 91/158 (0.57595) | 113/204 (0.55392) |
| 259a → 259b | 1352 | 236 | 190 | 39/76 (0.51316) | 62/114 (0.54386) |
| 259b → 259a | 363 | 236 | 187 | 51/83 (0.61446) | 56/104 (0.53846) |
| Pooled | 8774 | 3953 | 3211 | 534/961 (0.55567) | 1240/2250 (0.55111) |

In every pair, the observed reversal rate was higher in cued minutes
in one direction and lower in the other. These unadjusted differences
cannot establish whether either whale reacted.

## How the forecasts were made

**Leave-one-pair-out cross-validation** held out each whole experiment,
including overnight data and both directions. Each fold refitted the
models from scratch on the other three pairs, weighting training minutes
equally. Pair scores combine both directions by their eligible minutes.
The pooled score weights every minute equally across all four pairs.

* **Simple** uses the training reversal rate for B's prior direction.
  **Simple + X** also conditions on the buzz flag, falling back to the
  direction rate if a cell is empty.
* **Strong** controls for regression toward typical stroke counts. It uses
  B's two counts, their signed and absolute difference and sign, latest
  prior depth and depth change, and both prior buzz flags. On A it uses
  the two counts and buzz flags before the cue, whether the latter count
  was positive, the latter depth and the depth change. It also uses the
  cue's end lag on the two clocks.
* **Full** adds only X to Strong. Both logistic fits standardize on the
  training fold and use a summed negative log likelihood with an L2
  penalty of 1 on slopes and a free intercept.

**Depth timing clarified after review.** Both the [scorer](../../experiments/stroke_reversal.py)
and the [independent check](../../experiments/stroke_reversal_check.py)
use B's `depth_first[i−1]` and `depth_first[i−1] − depth_first[i−2]`
at the start of minute `i`. For A they use `depth_first[j−1]` and
`depth_first[j−1] − depth_first[j−2]` before cue minute `j`. B's row
`i` must have coverage, but neither the depth at `t` (`depth_first[i]`)
nor B's buzz flag for the coming minute enters the forecast. That flag
is unavailable at `t`. Using depth at `t` would change the frozen model.

### Brier error and gains

| Pair or A → B | Simple | Simple + X | Strong | Full | Simple − Full | Strong − Full |
|---|---:|---:|---:|---:|---:|---:|
| 241a/241b | 0.247097724 | 0.247037595 | 0.242238573 | 0.242507729 | +0.004589994 | −0.000269157 |
| 244a/245a | 0.248020320 | 0.248072946 | 0.252883686 | 0.252869077 | −0.004848757 | +0.000014608 |
| 255b/255c | 0.247775057 | 0.249014935 | 0.242185050 | 0.242195357 | +0.005579700 | −0.000010307 |
| 259a/259b | 0.247398680 | 0.247620502 | 0.243666274 | 0.243691844 | +0.003706836 | −0.000025571 |
| 241a → 241b | 0.245900895 | 0.245986941 | 0.241584299 | 0.242553289 | +0.003347606 | −0.000968991 |
| 241b → 241a | 0.248279758 | 0.248075261 | 0.242884759 | 0.242462733 | +0.005817025 | +0.000422027 |
| 244a → 245a | 0.251540260 | 0.252229902 | 0.256742330 | 0.256465662 | −0.004925402 | +0.000276668 |
| 245a → 244a | 0.244529471 | 0.243950344 | 0.249056931 | 0.249302217 | −0.004772745 | −0.000245286 |
| 255b → 255c | 0.249334392 | 0.250041510 | 0.243867522 | 0.243872223 | +0.005462169 | −0.000004701 |
| 255c → 255b | 0.246129571 | 0.247931643 | 0.240409624 | 0.240425846 | +0.005703725 | −0.000016222 |
| 259a → 259b | 0.249694062 | 0.250027716 | 0.245356931 | 0.245405085 | +0.004288976 | −0.000048154 |
| 259b → 259a | 0.245066474 | 0.245174670 | 0.241948493 | 0.241951118 | +0.003115356 | −0.000002625 |
| Pooled | 0.247428489 | 0.247719606 | 0.243991723 | 0.244129709 | +0.003298780 | −0.000137985 |
| Equal pairs | 0.247572945 | 0.247936494 | 0.245243396 | 0.245316002 | +0.002256943 | −0.000072606 |

### Natural log loss and gains

| Pair or A → B | Simple | Simple + X | Strong | Full | Simple − Full | Strong − Full |
|---|---:|---:|---:|---:|---:|---:|
| 241a/241b | 0.687333578 | 0.687212719 | 0.677094195 | 0.677640209 | +0.009693369 | −0.000546014 |
| 244a/245a | 0.689184409 | 0.689292576 | 0.699656170 | 0.699625793 | −0.010441384 | +0.000030377 |
| 255b/255c | 0.688694862 | 0.691217811 | 0.677319056 | 0.677340237 | +0.011354625 | −0.000021181 |
| 259a/259b | 0.687936634 | 0.688385081 | 0.680589723 | 0.680641063 | +0.007295570 | −0.000051340 |
| 241a → 241b | 0.684929691 | 0.685105479 | 0.675862404 | 0.677840082 | +0.007089610 | −0.001977677 |
| 241b → 241a | 0.689707750 | 0.689293912 | 0.678310759 | 0.677442807 | +0.012264943 | +0.000867952 |
| 244a → 245a | 0.696251424 | 0.697649789 | 0.707539169 | 0.706973916 | −0.010722492 | +0.000565253 |
| 245a → 244a | 0.682175799 | 0.681004432 | 0.691838319 | 0.692338399 | −0.010162599 | −0.000500079 |
| 255b → 255c | 0.691828154 | 0.693285164 | 0.680898110 | 0.680908360 | +0.010919793 | −0.000010250 |
| 255c → 255b | 0.685388461 | 0.689036239 | 0.673542265 | 0.673574980 | +0.011813481 | −0.000032715 |
| 259a → 259b | 0.692547422 | 0.693225512 | 0.684033775 | 0.684128315 | +0.008419107 | −0.000094540 |
| 259b → 259a | 0.683251876 | 0.683466997 | 0.677090419 | 0.677097866 | +0.006154010 | −0.000007447 |
| Pooled | 0.687997623 | 0.688590564 | 0.680943458 | 0.681223266 | +0.006774357 | −0.000279808 |
| Equal pairs | 0.688287371 | 0.689027047 | 0.683664786 | 0.683811826 | +0.004475545 | −0.000147040 |

## Does the result depend on one pair?

**Pair deletion** averages the other three already computed held-out
scores. It involves no refitting. Every deletion retained a negative
Brier gain against Strong.

| Pair omitted | Brier vs Simple | Brier vs Strong | Log vs Simple | Log vs Strong |
|---|---:|---:|---:|---:|
| 241a/241b | +0.001479260 | −0.000007090 | +0.002736270 | −0.000014048 |
| 244a/245a | +0.004625510 | −0.000101678 | +0.009447855 | −0.000206178 |
| 255b/255c | +0.001149358 | −0.000093373 | +0.002182518 | −0.000188993 |
| 259a/259b | +0.001773646 | −0.000088285 | +0.003535537 | −0.000178940 |

Because these are four reused pairs with overlapping training folds,
the paired 95% t-intervals (3 degrees of freedom) and one-sided pair
sign tails are **descriptive**. The smallest possible sign tail is
0.0625. Only the Strong comparison has a Brier upper endpoint below
+0.005, and that endpoint is above zero. These results leave open a
positive gain in the population.

| Baseline | Brier gain interval | Log-loss gain interval | Pairs improved | Sign tail |
|---|---:|---:|---:|---:|
| Strong | [−0.000282768, +0.000137556] | [−0.000573670, +0.000279590] | 1/4 | 0.9375 |
| Simple | [−0.005378552, +0.009892439] | [−0.011569128, +0.020520218] | 3/4 | 0.3125 |

**Post-hoc reweighting check.** The largest Strong − Full Brier gain in
any of the eight directions was **+0.000422027** for 241b → 241a.
Keep those predictions fixed and use the same nonnegative direction
weights for both models, normalized to sum to one. The weighted gain
cannot exceed +0.000422027, so no such reweighting reaches +0.005.
This bound applies only to those eight Strong − Full comparisons.

### What does the gain measure? A post-review clarification

Suppose we knew the true reversal probabilities given history H alone
and given H plus the cue X. Let q(H) be the probability of a cue given H
and δ(H) the difference in reversal probability between cued and uncued
minutes at that history. Under identical weighting, the expected Brier
gain from learning X is `E[q(H)(1−q(H))δ(H)²]`, where the expectation
averages over histories. For a constant difference δ and `p = E[q(H)]`,
this equals `[p(1−p) − Var(q(H))]δ²`. It is at most `p(1−p)δ²`, with
equality for nonzero δ only when q(H) is constant across histories.

Here `961/3211 ≈ 0.299` weights minutes equally. Our main score weights
pairs equally and compares regularized models refitted on three pairs
at a time. We cannot invert the observed gain or its interval to infer
the size of a biological response. The +0.005 threshold was a forecast
criterion.

## What if the two whales were close?

We excluded the same-whale 248a/b and 250a/b deployments following
[#164](https://github.com/DenisSergeevitch/whales2human/pull/164) and
[Kvadsheim et al. (2020), S164F](../../SOURCES.md#s164f-double-deployments).
The [#401 separation audit](https://github.com/DenisSergeevitch/whales2human/pull/401)
found direct evidence of sustained proximity only for 241a/241b.
The planned comparison of 241a/241b with the other three pairs therefore
distinguishes how well proximity was documented. It cannot classify
which whales heard the cue. Proximity for 259a/259b remains unknown.

Inter-whale distances are unknown in all scored minutes. The S160W field
`SL_hrange_min` measures range to the sonar source and is zero in every
baseline row. Those zeros, correlations in activity and gaps in depth
cannot establish acoustic contact. Separations measured during sonar
for 244a/245a and 255b/255c cannot be assigned to baseline minutes.

On 241a/241b the two directions had opposite signs against Strong.
The gain was −0.000968991 for 241a → 241b and +0.000422027 for
241b → 241a. The Strong − Full Brier gain was negative for 241a/241b
(−0.000269157 versus −0.000007090 on average for the other three)
and for 259a/259b (−0.000025571). Shared prey or dive phase could
affect both animals. The forecast concerns measured tag movement only.
It cannot establish audibility, a signal path or animal intent.

## Does the exact minute matter?

We replaced the cue and refitted all folds on the same rows.

| A minute | Brier vs Simple | Brier vs Strong | Log vs Simple | Log vs Strong |
|---|---:|---:|---:|---:|
| j (primary) | +0.002256943 | −0.000072606 | +0.004475545 | −0.000147040 |
| j+1 (later) | +0.002358402 | +0.000028853 | +0.004720975 | +0.000098390 |
| j+3 (future) | +0.002041940 | −0.000287610 | +0.004047768 | −0.000574816 |

* **More recent control.** Minute `j+1` still ended 6.2–53.8 s before
  B's boundary. This causally available flag beat the primary cue.
* **Future placebo.** Minute `j+3` began 6.2–53.8 s after the boundary
  and overlapped B's target minute. It scored worse. This is strictly
  an out-of-forecast placebo.

For the timing control we rotated X by an independent nonzero offset
within each continuous run **before** removing unchanged histories.
Each of 499 draws (seed 20261221) refitted all four folds. Rotations
also disrupt the association of X with A's own prior history. The 0.388
tail tests timing under this procedure. It neither explains the small
loss against Strong nor shows that the cue is pure noise. The rotations
do not establish power or a minimum detectable effect, or supply a bias
correction for the four-pair interval.

| Baseline | Observed Brier gain | Rotation 95th percentile | At least observed | Upper tail |
|---|---:|---:|---:|---:|
| Strong | −0.000072606 | +0.000158267 | 193/499 | 0.388 |
| Simple | +0.002256943 | +0.002487817 | 193/499 | 0.388 |

Both tails equal (1 + 193)/500 because the two baseline scores stay
fixed. Support required both gains to reach +0.005, remain positive
after every deletion, exceed the rotation 95th percentiles with tails
at most 0.05 and beat both time controls. Coverage sufficed, but the
forecast failed the gain, deletion, rotation and more recent cue tests.

## Three largest cued misses

Each case had X=1 and Y=0. The final stroke count stayed level twice
and continued upward once. Model entries are reversal probabilities.
These are Full's largest squared errors among cued minutes. In each
case the cue actually reduced the error slightly relative to Strong.

| A → B | B start (UTC) | Strokes | Simple | Simple + X | Strong | Full | Full error² |
|---|---:|---:|---:|---:|---:|---:|---:|
| 245a → 244a | 2019-09-02 21:34:06.2 | 0, 8 → 8 | 0.557848195 | 0.563414634 | 0.745691036 | 0.742514531 | 0.551327829 |
| 241b → 241a | 2019-08-30 00:24:51.2 | 9, 4 → 4 | 0.539024390 | 0.542750929 | 0.746118085 | 0.742328810 | 0.551052062 |
| 241b → 241a | 2019-08-30 04:56:51.2 | 2, 7 → 9 | 0.559386973 | 0.543933054 | 0.727976726 | 0.721756330 | 0.520932200 |

## Earlier evidence and checks

This question differs from [#179](https://github.com/DenisSergeevitch/whales2human/pull/179)
on repeated buzzes and vertical travel, [#228](https://github.com/DenisSergeevitch/whales2human/pull/228)
on a dip and recovery, [#354](https://github.com/DenisSergeevitch/whales2human/pull/354)
on matching another whale's stroke change and [#367](https://github.com/DenisSergeevitch/whales2human/pull/367)
on halving strokes. Here either direction of B's own trend qualified.

**Retrospective addendum on prior use.** Four other studies used the
same four S160W pairs for different outcomes.
[#368](https://github.com/DenisSergeevitch/whales2human/pull/368) forecast
B's next buzz after three minutes without a marked start.
[#174](https://github.com/DenisSergeevitch/whales2human/pull/174) forecast
a large ascent. [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
used earlier buzz activity on A to predict a buzz on B.
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163) forecast
B's depth change. These are repeated uses of the same deployments.

A separate [S09](../../SOURCES.md#s09-whalesonic) bottom-hydrophone pilot
used four development recordings from 2023-11-26 and 2023-11-27.
It yielded zero strict paired acceleration windows and 0/75 Cluster B
corroborations. Cross-source tracks collapsed in raw waveform mixtures.
That pilot remains an evidence gap. The other 23 reserved S09 dates
remain unopened.

Antigravity coordinated the study and jointly designed the frozen protocol
with Astra 6.3, the independent reviewer. The workflow credits OpenAI
Codex (`gpt-6.3-astra`) with both implementations. The [plan commit](https://github.com/noesskeetit/whales2human/commit/fd2b01c03b2292255a4062b141821f522c1843ad)
preceded scoring. The [analysis commit](https://github.com/noesskeetit/whales2human/commit/f526900cb88b3b471472878bbdd297e1c93d7d8e)
contains the [BFGS scorer](../../experiments/stroke_reversal.py) and
[second implementation](../../experiments/stroke_reversal_check.py).
The latter uses independent XDR offsets, direct clock arithmetic and
Newton–Raphson fits. Reversed quantile interpolation weights were
corrected in the checker alone. All 6,447,688 predictions agreed within
2.48e-8 and the control summaries within 1.15e-11. Replaying both
programs reproduced the frozen outputs.

Astra 6.3 independently audited the changes from `fd2b01c` to `f526900`
and found no predictor leakage or drift from the plan. Astra rebuilt
pair and pooled aggregates from the eight direction outputs without
rerunning raw RData extraction and supplied the reweighting bound and
methodological caveats. These checks verify the analysis on the same
observations. A new test needs independent pairs with measured range,
sound arrivals and prior motion.
