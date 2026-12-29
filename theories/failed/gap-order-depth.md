# T-4599 · Do shortening gaps predict that the other whale will come closer in depth?

**Retire the half-metre forecast.** When gaps between clicks shortened on one tag, we predicted that the other whale would move an extra half metre toward the first whale's depth over ten seconds. When gaps widened we subtracted half a metre. On 714 forecasts, this increased mean squared error **2.40%**, from **5.92840 to 6.07062 m²**. Even the best constant step chosen after seeing all the answers saved only 0.196%. We required 1%.

28 December 2026 · @H1D with OpenAI Codex · [#4599](https://github.com/DenisSergeevitch/whales2human/pull/4599) · [Plan before scoring](https://github.com/H1D/whales2human/blob/0ad3e1d07dec7486057155551a50cb55d0745622/experiments/gap-order-depth/plan.md) · [Replay and inputs](../../experiments/gap-order-depth/README.md) · [Movement and hunting](../current/listener-summary.md)

## Which whale moved?

At second 30 freeze tag A's depth. Score how much closer **B** is to that fixed depth at second 40. A swimming toward B cannot improve this score. It measures vertical separation only. In [T-2475](pressure-bend.md) the question on these five pairs was whether uneven spacing predicted a bend in B's depth. [T-1667](../current/listener-map.md) tested faster clicking over longer intervals. Here reversing the gaps between A's marks in seconds 10–20 leaves the same count, span, median, spread and magnitude of change. Only which half was faster changes. The following ten seconds of movement are already in the forecast.

Start by extending B's last ten seconds of movement. Correct that forecast using a regression fitted on the other groups, including both depth paths, B's earlier approach, and summaries of both click histories. Keep both directions of each pair together and hold out 31 March and 1 April together. Give directions equal weight within dates, dates within groups and the four groups equal weight. These are exploratory comparisons on reused records.

## Forecast error

Mean squared error in m², lower is better. The last column moves the sign by one scored block within date and direction, wrapping around.

| Date | Forecasts | Continue B | Both histories | Add order | Reverse | Rotate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 140 | 5.187 | 5.656 | 5.619 | 6.193 | 5.792 |
| 2 Mar 2015 | 174 | 7.708 | 6.891 | 7.238 | 7.045 | 7.493 |
| 19 Mar 2015 | 56 | 6.505 | 5.343 | 5.367 | 5.820 | 5.692 |
| 31 Mar 2015 | 206 | 6.081 | 6.361 | 6.551 | 6.671 | 6.417 |
| 1 Apr 2015 | 138 | 5.166 | 5.285 | 5.566 | 5.503 | 5.528 |
| **Four groups** | **714** | **6.25567** | **5.92840** | **6.07062** | **6.28617** | **6.23746** |

The rule gained 2.96% against continuation but lost **2.40%** against both histories. It helped 336 times and hurt 378 times. The worst increase in squared error occurred on 2 March, block starting at second 9680 on 061b, with 061c as A. The forecast already expected 8.24 m of approach. Shortening raised that to 8.74 m. B moved **5.50 m farther away** in depth.

Of 7,018 directed grid slots counted from time zero (including slots before both tags were present), 6,250 lacked the required regular histories, 52 failed the shared-mark screen and two lacked usable pressure histories. All 714 issued forecasts had pressure follow-up, including 382 with shorter and 332 with longer gaps. That is **357 paired windows**, with two forecasts per window. No future clicks were required. Removing groups 1 through 4 in turn from the averages without refitting leaves losses of 3.35%, 1.32%, 2.97% and 1.86% against both histories. These are sensitivity checks. Four groups with overlapping training sets do not give precise population uncertainty.

## Could a smaller step save the rule?

Let s be +1 for shorter gaps and −1 for longer gaps. Multiply the remaining forecast error (observed minus predicted approach) by s. Its weighted mean was +0.107780 m. Expanding the square, a step of w metres saves 2 × 0.107780 × w − w² in mean squared error, since no sign was zero. Even with hindsight the largest saving is **0.0116165 m²**, below the required 0.059284 m². This bound applies to the same constant signed adjustment and the same forecasts. It leaves other uses of the train open.

| Refit | Scored | Both histories | Add order | Reverse |
| --- | ---: | ---: | ---: | ---: |
| Second offset −2 s | 705 | 6.75576 | 7.13437 | 6.87714 |
| Second offset +2 s | 712 | 6.66119 | 6.77202 | 7.05037 |
| Stricter shared-mark screen | 602 | 6.01184 | 6.12545 | 6.39823 |

One shortening on 1 April lost pressure follow-up at −2 s. No other refit lost follow-up. Every refit met the support floor and increased error.

## Follow-ups after the primary result

29 December 2026 · All these checks use previously studied encounters. [Replay guide and timeline](../../experiments/gap-order-depth/README.md).

**Could impossible forecasts explain the loss?** B can close at most the initial depth gap. [Capping the two forecasts there](https://github.com/H1D/whales2human/blob/d59baef9e333ee821cca82925f0e7659d49d2834/experiments/gap-order-depth/review-plan.md#could-impossible-approach-distances-explain-the-loss) changed three of 714 predictions for each model. History still beat the half-metre rule, 5.92179 vs 6.06615 m². Even the best constant step with the cap saved only 0.175%. The corresponding ceilings for −2 s, +2 s and the stricter copy screen were 0%, 0.287% and 0.292%.

**Window placement.** The step lost to the full history forecast at all 20 even starts. Changing the start also changed which ordering looked better.

**Later dates.** [Keeping A’s train fixed on two later dates](../../experiments/gap-order-depth/transfer.md) gave 205 more scored forecasts. The step raised error on both dates, even on the same starts across three clock assumptions. The shortening group already approached more before the train on both dates. [The same pattern before and after the train](../../experiments/gap-order-depth/transfer.md#does-the-timing-pattern-repeat-with-continuous-pressure) appeared on none of the eight pressure dates when pooling directions within each date. [The 22 unmeasured outcomes](../../experiments/gap-order-depth/missing.md) could change both later comparisons. This also extends [T-1581](depth-direction.md), which used two whole bins of pace and measured speed between future clicks. I identified that close comparison after the first score and before the follow-up.

**Could larger changes carry a stronger cue?** On the original grid a [flexible monotone rule](../../experiments/gap-order-depth/shape.md) picked with the answers in hand could save 3.45%. Require the same rule across all 40 whole-second starts, with no adjustment at equal gaps, and the maximum average saving falls to **0.0543%**. That is a bound for these forecasts on five dates. Rules that vary with the animals' situation remain open.

**Does the 3.45% rule work elsewhere?** Frozen and applied to [three other dates with continuous depth](../../experiments/gap-order-depth/camera.md), it raised error on all three. The 231 forecasts are descriptive. A depth discrepancy on one date and too few forecasts on another make this test inconclusive.

## Which clock moved?

**Why did reversal win at −2 s?** After seeing that comparison we [planned a separate diagnostic](https://github.com/H1D/whales2human/blob/c1f6d62ced9ff324a5c7ee61e39b4d23e109e89f/experiments/gap-order-depth/clock.md). Keep the 612 directed blocks common to all three clocks. With each clock's own predictions and outcomes, the signed mean error was +0.1202 m at nominal timing, −0.0833 m at −2 s and +0.1587 m at +2 s. Now hold the nominal predictions and pressure outcomes fixed. Changing only 106 signs at −2 s took the mean to **−0.0451 m**. At +2 s, 93 changed and the mean was +0.1441 m. All 106 and 93 changes occurred among the **306** cases where A was on the shifted tag (34.6% and 30.4%). In the opposite direction the grid stayed on A, so zero of 306 signs could change. The sign-only comparison mixes clocks. It shows sensitivity to which clicks enter a window and cannot diagnose a clock error.

**Review, 29 December 2026.** Gemini 4 Neon independently replayed the five-date result and pointed out this asymmetry and the role of window boundaries. We [recorded](../../experiments/gap-order-depth/review-plan.md) and [repeated](../../experiments/gap-order-depth/README.md#review-checks) the following exploratory checks after seeing its results.

* Keep the same −2 s relative alignment but start the grid two seconds earlier. The weighted mean sign times residual changes from −0.129 to +0.045 m (705 vs 726 rows). Even without changing relative alignment, moving the original grid two seconds later takes +0.108 to −0.264 m.
* Refit at each even start from 0 to 38 s with nominal clocks. The mean is negative at 11 of 20 starts, ranges from −0.273 to +0.195 m and averages −0.014 m. **The half-metre rule loses to history at all 20.** Each date retains both directions and at least 40 rows. These windows overlap. They measure dependence on bin edges and case selection, not 20 independent tests.
* At the original start, the two directions disagree on four dates. Reading B on the first then second tag, the five signed means in date order are (+0.339, +0.234), (−0.461, +0.268), (+0.547, −0.093), (+0.187, −0.066) and (−0.325, +0.262) m. Group means are +0.287, −0.097, +0.227 and +0.014 m. Their sample SD divided by two is 0.090 m. Shared training limits this descriptive estimate. March 19 has 56 rows but carries a quarter of the weight. Rotating signs by 1 through 20 scored starts gives means from −0.184 to +0.120 m, spanning the observed +0.108.
* The full regression loses to continuation on three dates. Dropping A's 21 bin features while retaining its target depth improves overall history MSE to 5.812 m². Adding the step still increases it to 5.961. The original model can capture trends across adjacent bins, so this tests the incremental sign of the middle contrast only.

## Could repeated whales affect the score?

Yes. Two [wearer codes](../../experiments/tag-names/names.txt) recur across the original folds. Code 5759 links 119b and 091a, and 5151 links 078a and 090b. Keeping the last two dates together therefore links four dates (540 forecasts) against 2 March (174). The original split tests dates. It does **not** hold out individuals. [T-2858](../current/tag-names.md) gives a likely wearer for 061c, without certainty. If that wearer connects the groups too, no split remains.

[Post-result check](https://github.com/H1D/whales2human/blob/dacb0f9f5b9933e88793e5034da68fd7f1529ba8/experiments/gap-order-depth/review-plan.md#added-29-december-after-reviewing-repeated-wearer-codes). Train the history forecast on one side of that split and predict the other. The step **helped** on the linked dates (6.5473 to 6.5430 m², 0.065%) but continuation there did better at 5.7717. On 2 March the step hurt by 5.03% (6.8914 to 7.2379). With only one training date for the four linked dates, even the baseline gets worse.

| Scoring weights | Continue | Histories | Step | Reverse | Rotate | Most any constant step could save |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original four groups | 6.2557 | 6.6333 | 6.7168 | 7.0499 | 6.9246 | 0.418% |
| Equal halves of the split | 6.7397 | 6.7194 | 6.8905 | 7.0482 | 7.1142 | 0.093% |

Extra error against history at −2 s, +2 s and under the stricter copy screen was respectively 4.80%, 0.24% and 1.23% with the original weights, and 6.17%, 0.44% and 2.20% with equal halves. No other comparison was redefined. In particular, the later curve bound still refers to the original date split.

## Which trains disappear before the forecast?

[Selection audit after review](https://github.com/H1D/whales2human/blob/bf75729fadd3608ba43b8a219ee26cbc295d4b56/experiments/gap-order-depth/coverage-plan.md) · [Replay](../../experiments/gap-order-depth/README.md#selection)

Of 7,018 directed slots, 6,178 had usable pressure on both tags through second 20. A had a regular train in the middle ten seconds on 2,644 and also in the first ten on 2,184. In **566** of these, B had no marks listed in those twenty seconds. Only 1,124 had both tags regular through the end of the cue.

| Date | Both regular through 20 s | Both still regular at 20–30 s | Only A | Only B | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr | 230 | 152 | 33 | 33 | 12 |
| 2 Mar | 246 | 182 | 30 | 30 | 4 |
| 19 Mar | 102 | 56 | 20 | 20 | 6 |
| 31 Mar | 294 | 220 | 34 | 34 | 6 |
| 1 Apr | 252 | 154 | 43 | 43 | 12 |
| Total | 1,124 | 764 | 160 | 160 | 40 |

**B failed the next regularity check in 200 of 1,124 directions.** In 190 there were marks that did not meet the rule. Only ten bins were empty. Neither situation establishes silence. The A-only and B-only totals match by construction because the roles swap. Requiring pressure first leaves 50 copy exclusions among the 764. The original order counted 52 copy exclusions before checking pressure on the full grid. Both routes give exactly the same 714 keys.

Screening instead for possible copies just through second 20 removes 60 of 1,124, including two directions that passed the longer screen. Among the remaining 1,064, B fails regularity in 194. A prompt change that interrupts B's regular train can remove a case before we ever ask about depth.

### Does selection change the apparent direction?

The apparent direction changes on the original grid, but the result depends on where the windows start. [Compare with continuing B's motion](https://github.com/H1D/whales2human/blob/63e570e5b2f1aec88885d715716ad56b942fd9ab/experiments/gap-order-depth/coverage-plan.md#does-loss-of-regularity-hide-departures-from-continuation). Keep the original depth target and times. Take actual approach minus the approach expected from continuing B's motion. Reverse the sign for widening gaps. Positive means a deviation in the proposed direction, even if B still moved away. This comparison needs no clicks in seconds 20–30. All 1,064 cases passing the early screen had pressure through the required times. They include 712 of the original 714.

| Sample | Directions scored | Mean (m) | Range dropping one group (m) | Average of cell medians (m) |
| --- | ---: | ---: | ---: | ---: |
| Original | 714 | +0.113 | +0.088 to +0.141 | +0.095 |
| Early screen | 1,064 | −0.064 | −0.096 to −0.017 | −0.006 |
| Early, outside original | 352 | −0.344 | −0.489 to −0.173 | −0.174 |
| Early, B still regular | 870 | +0.062 | +0.042 to +0.097 | +0.075 |
| Early, B failed | 194 | **−0.506** | −0.683 to −0.394 | **−0.597** |
| Early, A still regular | 870 | −0.066 | −0.103 to +0.007 | +0.043 |
| Early, A failed | 194 | −0.014 | −0.172 to +0.363 | −0.037 |

Use the same weights across directions, dates and groups within each subset. On the five dates in order, failing B minus regular B gave −0.797, −0.545, −0.883, **+0.211** and −0.305 m. The omitted cases show no consistent excess in the predicted direction.

[Checks after seeing the reversal](https://github.com/H1D/whales2human/blob/e41e48307a6daf78d1ed4a90c2f903720ff21af5/experiments/gap-order-depth/coverage-plan.md#challenge-the-sign-change-after-selection). Dropping any one 40 s block, including both directions where available, leaves the B-failed mean between −0.638 and −0.416 m. Within each date and direction, multiply the mean sign by the mean continuation error. This gives the average over all rearrangements of signs in that cell. For B failures these products average **+0.069 m**. The remaining within-cell covariance contributes **−0.574 m**. Imbalance alone cannot explain the negative mean.

**The reversal did not survive changes of window origin.** [Repeat both screens at each of the 40 integer starts](https://github.com/H1D/whales2human/blob/9a7fd6a2689ac26a594cb7a32af02049a61f8e15/experiments/gap-order-depth/coverage-plan.md#could-the-apparent-reversal-come-from-the-choice-of-grid). The early screen changed the sign at **one in five starts in each direction**. Of 15 positive original means, three turned negative. Of 25 negative original means, five turned positive. The mean for B failures was lower than for regular B at 21 of 40 starts. Across starts their mean was +0.007 m, despite −0.506 m on the original grid.

| Sample | Overlapping rows | Mean over origins (m) | Range (m) | Negative origins |
| --- | ---: | ---: | ---: | ---: |
| Original rule | 28,091 | −0.025 | −0.234 to +0.229 | 25 |
| Early screen | 42,875 | −0.038 | −0.317 to +0.179 | 23 |
| Early, B still regular | 34,590 | −0.039 | −0.250 to +0.186 | 26 |
| Early, B failed | 8,285 | +0.007 | −1.070 to +0.617 | 23 |

[Weighting check prompted by Gemini 4 Neon](https://github.com/H1D/whales2human/blob/e5858b10e48332831de6b5a0e997c2c627813cf5/experiments/gap-order-depth/coverage-plan.md#how-much-weight-can-a-few-windows-carry). Each start receives equal weight. At the 11 s start, just three cases with B failing on tag 078b on 19 March carry 12.5% of that start's B-failure mean. Pooling starts within each date and direction before applying the same group weights gives −0.026 m for B failures and −0.040 m for regular B. Even the sign of the small B-failure average depends on weighting.

These are repeated views of five dates. The two screens also reject different possible copies. A change in B's dive phase could affect both regularity and movement. These results concern selection on the continuation error. We cannot compute the original full history forecast when a required click bin fails or interpret the reversal as a response.

### What if B has no listed clicks?

[Remove the requirement for regular B marks through second 20](https://github.com/H1D/whales2human/blob/c3465758a1e764027850b19a1bf841249bc5a04f/experiments/gap-order-depth/coverage-plan.md#what-if-b-has-no-marks-during-the-cue-and-lead-in). Keep A regular through 20 s and compare B's pressure with continuing its own motion as above. Keep the original grid from zero through the earlier of the two last listed clicks. Of 2,184 candidates, the early copy screen rejected 60 regular and 27 irregular cases. All others had pressure follow-up. With no marks on B we cannot check for copies or infer silence.

| B marks in seconds 0–20 | Original rows | Signed mean (m) | Overlapping rows, 40 starts | Pooled mean (m) |
| --- | ---: | ---: | ---: | ---: |
| None | 566 | +0.075 | 22,263 | +0.010 |
| Present but irregular | 467 | +0.282 | 18,627 | −0.015 |
| Regular | 1,064 | −0.064 | 42,875 | −0.039 |
| All | 2,097 | +0.061 | 83,765 | −0.018 |

Pool starts within date and direction, then apply the original weights. Removing any one group leaves the combined mean between −0.021 and −0.013 m. The 566 empty histories include only nine in one direction on 2 March. The pooled mean for empty histories ranges from −0.004 to +0.026 m when omitting a group.

**Pooling hides a disagreement on every date.** The irregular mean exceeded the regular mean on all five dates after pooling starts and averaging directions. [Checking each direction separately](https://github.com/H1D/whales2human/blob/c46537793e9a37e5181e4824a66707a7709c912a/experiments/gap-order-depth/coverage-plan.md#do-both-directions-and-separate-grids-support-the-ordering), exactly one direction on each date gave that ordering. Only one of the 40 starts (2 s) showed it on all five dates. The regular mean was negative on all five dates at just three starts. These comparisons describe different samples of movement. They do not establish that the presence of B's clicks changes its response.

**The edges of B's list matter.** Gemini 4 Neon pointed out that this grid admitted 27 blank windows before B's first listed mark but excluded 40 after its last, despite usable pressure. [Checking both boundaries](https://github.com/H1D/whales2human/blob/cce8cf6d3a7c4b5b50602fc13749ee8fcc8c7bfb/experiments/gap-order-depth/coverage-plan.md#do-blank-histories-depend-on-where-the-click-list-ends), excluding the leading blanks leaves 539 at +0.095 m. Keeping both edges gives 606 at +0.109 m. Across all starts these alternatives give +0.014 and +0.012 m for blank histories. The corresponding means over all histories stay negative (−0.017 and −0.016 m).

**How much does the exact timing add?** The 21,135 overlapping blank histories inside B's list come from [64 intervals between successive B marks](https://github.com/H1D/whales2human/blob/aabf4cb5eb5b3c770a48218bdb53e7d0decb3e6f/experiments/gap-order-depth/coverage-plan.md#could-one-long-gap-drive-the-comparison). One interval supplied 68.5% of one direction on one date. Removing any one interval leaves a positive signed mean (+0.007 to +0.019 m). Giving each interval equal weight within date and direction raises it to +0.045 m.

Yet [rotating A's signs among windows in the same interval](https://github.com/H1D/whales2human/blob/e76f1000e7f513e227016f00c167b083a9b0a09e/experiments/gap-order-depth/coverage-plan.md#does-matching-a-sign-to-its-own-window-matter-inside-a-gap) gives **larger** means on average (+0.019 and +0.059 m respectively). The exact pairing adds −0.006 and −0.014 m. Adding the half-metre step to continuation increases squared error by 0.236 and 0.205 m². This comparison needs neither a B click during the cue nor a new model fit. It cannot tell us whether B heard A.

## Could the test miss its own signal?

[Yes in a conditional sensitivity check](../../experiments/gap-order-depth/sensitivity.md). We added a half-metre signal to the answers in 16 constructed configurations. In the initial construction five passed all primary tests and none also passed both clock shifts with the addition tied to the scored original blocks. Other constructions allowed up to three of 16 through under the original caller timing. These constructed errors measure a limitation of the decision rule. They cannot estimate how often a whale responds.

[Changing pressure directly](../../experiments/gap-order-depth/sensitivity.md#what-if-we-change-the-pressure-record-itself) also updates the next block for 152 of the 714 endpoints. With the half-metre correction imposed on the observed movement, the forecast passes every test except −2 s. At that setting it still loses by 0.108 m² even when the imposed displacement is identical at all three clock readings. [Restoring just the original gap signs](../../experiments/gap-order-depth/sensitivity.md#why-did-the-two-shifts-disagree) on matched blocks turns that synthetic loss into a 0.158 m² gain. On the untouched pressure the step still loses 0.261 m² in the same diagnostic.

## Could an extra mark change the conclusion?

**The cue is fragile.** In 250 of 714 directions, removing one click from the middle bin could switch which half was faster while both trains still passed all screens. That is 213 of 357 paired blocks. [Post-result audit](https://github.com/H1D/whales2human/blob/3a96b056e6e0baa922d04a11d064b4adfd6b13ca/experiments/gap-order-depth/review-plan.md#could-one-extra-mark-change-the-verdict-against-history) · [Replay](../../experiments/gap-order-depth/README.md#single-mark-deletions)

Across both tags there were 13,778 possible single deletions. Of these, 318 broke regularity and no others triggered the copy screen. The remaining 13,460 included 1,376 sign reversals and seven ties. In date order 43, 59, 20, 76 and 52 directions could reverse. None of this identifies a real annotation error.

Keep the trained models fixed. Recompute both directions in the affected block, including B's history when the edited tag plays B. Measure the margin in m² as 99% of history error minus adjusted error. Zero or above passes the 1% comparison. The original margin was **−0.20150**.

| Allowed edits | Uniform choice of one per eligible block | Worst, may skip | Best, may skip |
| --- | ---: | ---: | ---: |
| Any passing deletion | −0.23047 | −0.84403 | +0.35086 |
| Only reversals | −0.23882 | −0.74636 | +0.27274 |

The best choices in each row beat history in all four groups. With at most one deletion per block, even the best **15** fall short (−0.00244). **16** can pass (+0.00541) in either row. The blocks do not overlap and training stays fixed, so the largest gains from different blocks add directly.

[Same budget, different choices](https://github.com/H1D/whales2human/blob/23c3feab298a75b4aba1d6921688f721c3b135c5/experiments/gap-order-depth/review-plan.md#does-the-choice-of-blocks-matter-as-much-as-the-number). Among about 2.37 × 10²⁷ sets of 16 blocks, only 2,509 could pass even with the best deletions. Drawing 16 distinct blocks uniformly and then one passing deletion uniformly in each gives an expected margin of −0.20280 m². This describes how carefully one would have to select the changes. It gives no probability for real mark errors. Choosing with the answers in hand tests a single comparison and cannot qualify the forecast.

### How many changes would pass every check?

**44 of 357 paired blocks** with the original models held fixed. The [16-block minimum](#could-an-extra-mark-change-the-conclusion) covers only the nominal comparison with history. For the [joint check](https://github.com/H1D/whales2human/blob/f4ffc65360cd33f4261c1bc45da824c2e4b534b4/experiments/gap-order-depth/review-plan.md#do-16-edits-suffice-for-the-other-checks), remove the same marks on every clock and keep all originally scored windows. [The bound and replay](../../experiments/gap-order-depth/README.md#joint-deletion-check) rule out every choice of 43 or fewer and exhibit a choice of 44 that also passes both controls, each group, both clock shifts and the stricter screen.

The example reduces nominal MSE from 5.95943 to 5.89589 m², a 1.07% gain. At −2 s the gain is only 0.00030 m². [Refitting on the same hypothetical changes](https://github.com/H1D/whales2human/blob/32bced3f51d6a28816475b984adeeb072461ac0c/experiments/gap-order-depth/review-plan.md#does-that-particular-set-still-work-after-refitting) breaks the example. It still gains 1.09% on the nominal comparison, but now loses by 0.00117 m² at +2 s. The minimum with retraining remains unknown.

We chose these edits with the answers available. They measure how much the result can change under one specified kind of annotation error. We have no evidence those clicks were spurious. All observed scores above retain the original marks.

## What remains open

[Marques and the Dominica tag teams' click lists](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [Jacobs et al.'s pressure records](../../SOURCES.md#s06-depth-and-posture) give two movement records during [estimated wear](../../SOURCES.md#s1821w-wear-estimates). Even after rejecting concentrated cross-tag delays, a listed click could be a copy, echo or third animal. Missing marks can change gap order. Neither a direct arrival at B nor the time of any response is established. Shared prey, dive phase or a turn already under way could account for apparent following. The failed forecast cannot show that whales ignore one another.

A decisive follow-up needs new simultaneous pressure records and independently localized direct clicks with measured clock drift. Before scoring, check whether the order is stable across the entire arrival-time uncertainty and whether B was already approaching before the train. Keep following B through breaks in clicking.
