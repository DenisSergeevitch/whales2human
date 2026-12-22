# T-699 · Does a sharp click-rate peak predict faster rolling in the next buzz?

[#699](https://github.com/DenisSergeevitch/whales2human/pull/699) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan b088a19](https://github.com/weals-theater/whales2human/blob/b088a194973ca2c89d7c4e10939e268c681f2a84/experiments/buzz-roll-plan.md) · [Replay](../../experiments/README.md#next-buzz-roll-speed)

**Repeating the last roll speed gave the lowest error.** At the planned penalty of 10 both models overshot all 194 targets. MAE fell from 0.229747 to 0.229479 rad/s with the cue, versus 0.050956 for repetition.

**Correction, 22 December 2026.** Denis Sergeevitch found a departure from the plan after scoring. Both scripts had used a ridge penalty of 1, so their agreement missed the mistake. We restored the frozen penalty of 10 throughout, including the controls and uncertainty calculations. The primary solver adds 10 to the slope diagonal. The independent least-squares checker appends rows scaled by √10. Neither penalizes the intercept. The same trials were already known.

## A transport check

[Zaffina et al. S699R](../../SOURCES.md#s699r-buzz-roll-speed) provide derived DSWP 2014–18 and Project CETI 2024 summaries. [#622](https://github.com/DenisSergeevitch/whales2human/pull/622) studied the next duration and [#682](https://github.com/DenisSergeevitch/whales2human/pull/682) a depth step. Here we ask whether the peak-to-median rate ratio known at the annotated end of buzz k predicts higher **absolute mean roll speed** over the next marked buzz in the same dive on the same tag. This conditions on a recorded continuation. It offers no evidence about a receiver or successful capture. A persistent maneuver, shared prey conditions and differences in movement processing are alternatives.

| Release | Events | No previous | Previous but no next | Missing fields | Triples | Dives | Tags |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DSWP training | 3,686 | 272 | 267 | 160 | 2,987 | 226 | 32 |
| CETI test | 336 | 24 | 23 | 95 | 194 | 18 | 9 |

Triples require consecutive orders. We converted absolute DSWP avg_roll_speed_deg_s to rad/s and used absolute CETI roll_speed_radps, mapped from [avg_roll_speed_total](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/validation/ceti2024.py#L108-L135). The forecasts are conditional on the published processing. Equivalent units need not imply equivalent measurements. The public summaries cannot separate filtering, animal behavior, selection or instrument effects. The test release may contain recurring animals or shared encounters.

The [frozen history](../../experiments/buzz-roll-plan.md) includes order, timing, movement, counts and log median rate on the preceding and current buzz plus the prior log peak-to-median ratio. A training-standardized linear ridge model with penalty 10, unpenalized intercept and nonnegative predictions adds the current log ratio. No CETI refit. Average absolute error within dives, then across dives per tag, then equally across tags.

Each row gives errors in rad/s and the overall gain over history after omitting that unit.

| CETI unit | Repeat | History | Add peak ratio | Gain omitting unit |
| --- | ---: | ---: | ---: | ---: |
| U001 | .03767 | .23025 | .22747 | −.000046 |
| U004 | .04259 | .24638 | .24537 | +.000175 |
| U005 | .04477 | .24646 | .24117 | −.000360 |
| U008 | .04871 | .22242 | .21804 | −.000246 |
| U009 | .02834 | .26734 | .26973 | +.000600 |
| U010 | .05800 | .21822 | .22585 | +.001256 |
| U011 | .02292 | .23153 | .23242 | +.000413 |
| U012 | .10189 | .18711 | .18714 | +.000305 |
| U013 | .07370 | .21803 | .21812 | +.000312 |

The DSWP coefficient was +0.010178 rad/s per training SD. The cue saved only 0.000268 rad/s (0.12%) against history. The 95% interval from 10,000 tag bootstrap draws was [−0.002279, +0.002502]. Omitting one tag gave gains from −0.000360 to +0.001256. On U010, dive V017 at k=3, observed speed was 0.00801. The cue raised the forecast from 0.27514 to 0.34575. Repeating gave 0.03849.

## Why the shift control tied

Post hoc inspection showed that target medians across triples were 0.22279 rad/s in training and 0.01355 in testing. Shifting the current cue by one row within test dives changed every forecast. Every shifted prediction still overshot. With all residuals positive, mean absolute error equals mean prediction minus mean observation. The rotation preserves each dive's mean prediction for the additive model here. The resulting tie to numerical precision is therefore uninformative about alignment.

Pitch-adaptive DSWP speed gave 0.237326 vs 0.237289. Greedy disjoint triples (1,072 training, 70 test) gave a negative coefficient (−0.002277) and 0.221736 vs 0.222678, with 0.055094 repeating. Codex independently grouped adjacent rows, converted units by π/180 and refit both primary models using augmented least squares. The 194 forecasts per model agreed within 4 × 10⁻¹⁵ rad/s.

**Decision under the original plan.** Both the primary coefficient and the gain over history are positive. The retirement rule does not apply. The cue falls short of the 2% margin, loses to repetition, ties the shifted cue and fails the uncertainty and disjoint-triple checks. The directional hypothesis remains inconclusive. We made no calibration or tuning changes.

## First result, superseded after review

The [Original penalty-1 run](https://github.com/weals-theater/whales2human/blob/c18b5caa4718f363691917e254dd43842ab79ff5/theories/current/buzz-roll.md) departed from the plan. We reproduced its coefficient of +0.010121 and errors of 0.229993 and 0.229712 rad/s. Its gain was 0.000281, with a 95% tag interval of [−0.002229, +0.002490] and omission range −0.000339 to +0.001261. Both models overshot all 194 targets. Pitch-adaptive errors were 0.237484 and 0.237438. Disjoint errors were 0.221614 and 0.222722. The original table and replay are preserved at the linked revision.

**Next test.** Compare roll extraction on synchronized calibration recordings before testing the same forecast on new tags.
