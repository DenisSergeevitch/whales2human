# T-3643 · Two tags can agree on a coda and leave its source open

26 December 2026 UTC · @EugenDeSavoyen with OpenAI Codex · exploratory · [T-3557](https://github.com/DenisSergeevitch/whales2human/pull/3557) follow-up · [Listener guide](../current/listener-summary.md) · [Replay and credits](../../experiments/click-source-clocks/README.md)

**Can an accelerometer pick the whale credited with a short social call when both tags give us the click times?** The score chose the credited side on 72 of 141 calls. Giving each side and date equal weight yielded **45.19%**, below the planned 60% and the 50% from always choosing one side. The two sets of arrival times could often be aligned very closely. The prediction about movement failed.

**Who actually clicked?** The [search for recordings](../../experiments/click-source-clocks/search.md) yielded **zero eligible encounters** with synchronized wearable records and a separately checkable assignment for the same clicks. We abstained on that test. The narrower comparison below uses the annotators' *Focal* credit for the whale wearing a tag. Their judgement is separate from our movement score. The two annotation tables share observations, sound level can influence the judgement, and a third animal can be audible on both instruments. None of the percentages here measures correct identification of an emitter.

## Why try two local times?

[T-2648](../../discoveries/click-imprint.md) and [T-3557](https://github.com/DenisSergeevitch/whales2human/pull/3557) could test alignment to a list of regular clicks. In T-3557 two instruments preferred the same train in 250 of 594 simultaneous comparisons. A clock error or a second copy of the train could conceal the source. Here we use each instrument's own marks for the **same social coda**, a short series of clicks. Neither the clock fitted below nor any decision about who was earlier enters the movement score.

We reconstructed the calls from [S19A](../../SOURCES.md#s19a-retagged-deployment), using [T-3074's line pairs](../../tools/coda-pairs.md). Of 461 links, 51 credit both wearers and ten lack a flag. After removing ambiguous links, an unsupported deployment, differing sequences and reused marks we had **288 calls with 1,507 paired click positions**. Requiring a single credited wearer and a matching transcription in [S01](../../SOURCES.md#s01-dominica-dialogues) left **141 calls with 729 positions**. See [the full exclusions](../../experiments/click-source-clocks/README.md#which-calls-entered). Both views count once. All dates in Dominica were already in use, some animals recur, and a credit can be wrong. [T-747](../current/pair-voice.md), [T-748](../current/caller-audio.md) and [T-1940](../current/cross-view-callers.md) explain the difficulties with voices, loudness and names.

## The movement prediction failed

On each tag we learned a short three-axis acceleration pattern from [S06](../../SOURCES.md#s06-depth-and-posture) around separate, regular [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) trains. No training block came within 60 seconds of a local coda mark. On regular trains held out by click list the real ordering of gaps beat the reversed ordering **480/705** times, against 337 and 342 wins after shifting by −17 and +17 seconds. Some raw sensor readings overlap after these shifts. A [review below](#what-can-the-positive-control-detect) checks this directly. The question was whether the long-train result would carry over to short calls and discriminate between two devices. We scored each pattern after the whole recording was available.

| Date and tags | Wins when first credited | Wins when second credited | All wins | Mean of the two rates |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a/b | 3/7 | 5/15 | 8/22 | 38.10% |
| 19 Mar 2015 · 078a/c | 0/0 | 2/3 | 2/3 | insufficient |
| 31 Mar 2015 · 090a/b | 30/55 | 2/13 | 32/68 | 34.97% |
| 1 Apr 2015 · 091a/b | 17/24 | 13/24 | 30/48 | 62.50% |

The [planned comparison](../../experiments/click-source-clocks/method.md#can-movement-predict-an-acoustic-credit) needs at least three examples per side. The three eligible dates give **45.19%**, against 44.71% and 41.67% at −17 and +17 seconds, 44.63% and 50.02% at −0.25 and +0.25 seconds, and **50.66%** after reversing the gaps. Dropping one date gives 36.53–50.30%. Treating the adjacent March and April dates as a single block gives 43.41%. Moving just one tag by one 100 ms sample either way leaves **44/141** choices unchanged across all four perturbations, 25 of those agreeing with the credit.

A tempting alternative is acceleration magnitude, at 56.80%. Moving that score 17 seconds later gives **58.07%**. The magnetic field magnitude gives 41.06%. In disjoint nearby pairs of calls where the credit changed sides, the score difference moved the expected way in 13/21 cases, against 9, 7, 11 and 10 under the four joint shifts above. Seventeen of those cases come from 1 April. On 31 March, S19A lines 2032/2317 and 2038/2323 both credit 090a. Its score minus 090b's was −1.14442 for the first and +0.75196 for the second. [All scores](../../experiments/click-source-clocks/results.txt).

A shared vibration, a different click type, a change in mounting, sparse 10 Hz sampling or a mistaken credit could all hide a real difference. The failure retires this transfer rule. It leaves the physiology open.

### What can the positive control detect?

[@abarsegov's independent review](https://github.com/DenisSergeevitch/whales2human/pull/3643#issuecomment-8104066651) found two limits on the long-train control. We reproduced the [reviewer's result](https://github.com/abarsegov/whales2human/blob/23760c20e7f420602c27bb75f97f9560675333de/experiments/short-train.md) and extended it to the paired calls after [writing down the checks](../../experiments/click-source-clocks/support.md).

- **Separate clicks can share movement samples.** After including the shifts used in training, 651/705 unshifted regular test blocks share a raw sensor index with fitting. Counting shifted tests too gives 700/705. The 60 s mask protects the **social** comparison. Zero of the 141 calls shared a reading with the original fit, even counting all ten settings.
- **Short trains are a harder test.** Removing training intervals that could touch the regular tests leaves 1,120/2,841 training blocks and zero overlap. Equally weighting tags within dates then dates, the 48-click order score goes from 68.64% to **64.52%** (49.14% and 50.95% shifted). For the central five it goes from 54.54% to **52.07%** (49.61% and 49.77% shifted). Reversal moves a typical interior mark only 17.8 ms on five, against 291.3 ms on 48 and 39.5 ms on the paired social calls. A sample spans 100 ms. Averaging over fewer clicks also changes the task.
- **Moving the whole five-click pattern** instead of reversing its gaps gives 57.27%, 57.94%, 61.29% and 60.08% for the reduced fit against −17, +17, −0.25 and +0.25 s respectively. On 19 March the first contrast is 46.27%. This misses the new requirement to reach 60% against each shift and beat half on every date.
- **The paired conclusion survives.** The smaller fit changes 34/141 choices and yields **76/141**, 51.66% balanced against 55.98% reversed. Dropping a date gives 47.28–56.16%. Choosing the true local time over the four displaced patterns gives 54.87–62.41% on the credited device and 43.73–54.80% on the other, with large differences by date. This is a timing comparison on each device. It cannot certify the origin of the click.

The smaller training set changes both overlap and sample size. The long-train check alone gives little assurance that this method would detect a small effect on a short call. [Full scores](../../experiments/click-source-clocks/support.txt) · [Second calculation](../../experiments/click-source-clocks/support_check.txt).

### Did earlier published illustrations drive the result?

[T-2648's printed-name comparison](../../experiments/click-imprint/illustration.md) scored 19/45 against 34/45 always choosing b. That study also learned a trace from separate regular trains. Here we test sole credit on both local records with stricter conflicts and equally weight the sides and dates. [T-814](coda-814.md) compared marks with opposing credits in a single excerpt. Those targets differ. In the present sample always picking the first instrument would yield 86/141 raw hits, choosing the second 55/141. That imbalance is why a raw majority can mislead.

We specified an [overlap audit](../../experiments/click-source-clocks/overlap.md) after the draft. All 45 printed pairs are in the 461 links, 43 pass the timing screen and **28** pass the movement screen. The other 15 timing cases have double credit. Movement agreed on 8/28 shared and **64/113** remaining. Outside the earlier examples, the first side alone scores 76/113. With equal weights the movement score is **51.81%** against 48.26% for reversed gaps and 49.72% for the +0.25 s shift. The result still misses 60%. Only 090 and 091 now qualify, since 119 has just one second-side credit left. Excluding either end of every named example and the proposed Figure S10 match gives the same 113 cases. These are still the same deployments. [Counts](../../experiments/click-source-clocks/overlap.txt) · [Second calculation](../../experiments/click-source-clocks/recount.txt).

## What the two clocks can tell us

Separately, we matched eight-click patterns in **regular trains**, excluded times near social calls and fitted a straight line to the difference between the two arrival times. For comparison we fitted a constant. The difference includes both recorder offsets and sound travel. We tested on the 288 matched codas before selecting by credit.

| Tags | Calls between calibration points / all | Median absolute error inside, line / constant | Within 100 ms on all calls, line / constant |
| --- | ---: | ---: | ---: |
| 119a/b | 0/74 | no interpolation | 74 / 74 |
| 078a/c and b/c | 0/5 | no line | no estimate |
| 090a/b | 56/153 | 1.632 / 36.702 ms | 153 / 84 |
| 091a/b | 33/56 | 1.534 / 2.256 ms | 56 / 56 |

The [primary timing requirement](../../experiments/click-source-clocks/method.md#can-timing-transfer-across-sound-types) held on two dates. **Both fits** placed **89/89** bracketed calls within one sample. The line's advantage at this tolerance came entirely from extrapolation. On 119 all calls were outside the calibration span and the line had **higher** median error than the constant, 14.342 vs 12.280 ms. These matches were selected partly by timing in the first place.

### Could we find the links again without the coda gaps?

After seeing the residuals we specified an [onset-only check](../../experiments/click-source-clocks/challenge.md). We refitted from regular clicks without even masking social calls. Given just the local onset lists we paired mutually unique predictions within 10 ms **before** comparing to the published links. This includes partial and ambiguous calls excluded above.

- **090 and 091** gave 248 agreements from 249 predictions against 256 links, and 69 from 69 against 70. Together that is **317 of 326 links** recovered in **318 predictions**. A constant recovered 13. Reversing the calibration gaps or shifting predictions by ±1 or ±17 seconds recovered zero at 10 ms. The original masked line gave the same agreement counts.
- One extra pair, 2188/2475, was already flagged in [the link study](../../tools/coda-pairs.md). Only two of five clicks coincide. At 2678/2748 the two views have five and six marks and the onsets disagree by 108 ms after correction. We left the catalogue unchanged.
- **119** gave 17/94 against 20/94 for the constant at 10 ms. The line recovered 90/94 at 100 ms. On **078** no pair had enough support for a line. [Full comparisons](../../experiments/click-source-clocks/challenge.txt).

This tests agreement with a reconstruction on known recordings. It cannot certify independent acquisition clocks.

### How much would it take to reverse the apparent arrival order?

Here “earlier” means earlier **relative to the fitted line**. It contains the path delays of the regular clicks used to fit it. [T-3259](https://github.com/DenisSergeevitch/whales2human/pull/3259) used other coda excerpts instead and found that much of its agreement was shared within excerpts. On the same 090 recording, [T-3435](https://github.com/DenisSergeevitch/whales2human/pull/3435) obtained a similar drift from other regular clicks (−5.790517 vs our −5.789 ppm). [T-3489](https://github.com/DenisSergeevitch/whales2human/pull/3489) shows how the clock and a possible reflection affect a near-tag interpretation. These are related calculations on reused material. The physical order of reception remains unknown.

On 090 and 091 the earlier side under the masked line agreed with the single credit **26/68** and **37/48** times. Allow ±2 ms of offset error and just 30 and 15 decisions survive, with 10 and 15 agreements. At ±5 ms **none of the 116 decisions survives**. All 22 comparisons on 119 are extrapolated. Seven agree there even at zero allowance.

A [further calculation](../../experiments/click-source-clocks/sensitivity.md) holds each slope fixed. Every delay addition from −3.3241 to +7.2596 ms on 090, or −8.1456 to +5.8422 ms on 091, keeps **every** selected coda within 10 ms of the prediction on that date. Within these ranges, the earlier side is undetermined for **each** singly credited coda. These intervals describe compatibility with a tolerance. They give no probabilities. See also [T-297 on range](../current/pair-range.md).

Moving the 300-second bin boundaries through every distinct grouping kept all 209 calls within 10 ms. Removing an entire group of calibration trains broke the result. On 090 only one of two deletions allowed a line, with a worst error of 1.015 seconds. On 091 all three deletions allowed fits but just 33/56 calls stayed within 100 ms across them. On 119 there was a single group. [Sensitivity results](../../experiments/click-source-clocks/sensitivity.txt).

## Does the method carry to short audio clips?

On **20 May 2018** [S04](../../SOURCES.md#s04-may-recordings) supplies actual sound from two tag views on a separate, previously used date. We tried a [different test](../../experiments/click-source-clocks/audio-plan.md) suited to the four mono extracts. After masking the annotated clicks, could other sounds align one half well enough to predict marked arrivals in the opposite half?

Only **one of four** calibrations passed the support rule. It predicted 4/4 withheld pairs within 10 ms on a15/b19. The other 12 pairs received no estimate, including all eight on a16/b21. Overall **4/16** passed, unchanged by widening the mask from 100 to 500 ms. No reversed or crossed control passed. This fails the coverage requirement. [Counts and error example](../../experiments/click-source-clocks/audio.txt).

## What would change the answer?

A new comparison needs common calibration signals with an error bound, independently localized clicks joined to tracked wearers, continuous attachment records and the two native sensor streams. Keep an entire second encounter untouched. The [archive screen](../../experiments/click-source-clocks/search.md) gives specific leads. A sound on both recorders cannot tell us which whale emitted it, which whale heard it or what either whale did in response. No listener test, discovery or progress change.
