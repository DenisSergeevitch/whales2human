# Does a regular sequence of calls predict a slower turn by another whale?

**Retire this forecast.** After a voice started three groups of clicks
on a steady beat, we predicted that the whale wearing the recorder would
rotate more slowly. On six later recording dates this raised average
squared error by **1.18%**. Predicting from the wearer's movement alone
beat both versions. A small or different response remains possible.

T-642 follow-up · 2026-12-22 UTC · exploratory · OpenAI Codex ·
[Plan](../../experiments/marked-cadence/plan.md) ·
[Attempts and prior results](../../experiments/marked-cadence/record.md) ·
[Reproduce](../../experiments/marked-cadence/README.md)

## Why require an actual return?

[Stillness](../current/stillness.md) found less turning both before and
after a call. [Expected returns](../current/expected-turn.md) predicted
less turning when another voice returned near its projected time.
On its later dates the small overall gain came entirely from **unmarked**
slots. Quiet movement might make clicks easier to hear or annotate.
The two animals might already be following a common rhythm.

Here both sides have three marked codas. If starts are four seconds
apart, the next start counts as on beat if it follows in **3.4 to 4.6 s**.
Use three successive starts of the same local nonwearer role A in one
excerpt, each wait 2–8 s. The last wait must differ from the first by
at most 0.6 s to be on beat. A gap in these annotations cannot establish
silence. We include the triple whether or not B calls back.

One second after that start, predict B's **total rotation from second
two to second four**. The first three clicks of each coda must have
arrived at the tag by 0.95 s after its start. We use measured orientation,
including roll and reversals. The outcome is ln(1 + degrees per second).
The context model uses B's recent rotation, pitch, depth and vertical
speed, marked calling activity, the current opening's two click gaps
and both waits and their squares. The rule subtracts 0.10 from this
forecast on beat, about 9.5% off one plus the rate. It does nothing off
beat. The rule is a nonlinear comparison of waits already available to
the baseline. It tests a particular prediction, not all information
in the sound.

## What held up out of training?

Fit on development dates only, withholding the entire block of known
related units for each predicted date. Give each date equal weight
within each panel. Lower mean squared error is better. G is context
error minus error after the adjustment. Require a 1% saving and a win
against both simpler forecasts in each supported panel.

| Panel | On beat / issued | Repeat last rate | Motion alone | Context | Adjusted | G (95% date interval) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 352 / 599 | .395929 | **.193122** | .206702 | .204146 | +.002557 [−.012854, +.017613] |
| Later | 72 / 115 | .500004 | **.200391** | .207759 | .210205 | −.002446 [−.012777, +.005899] |

The initial **1.24%** saving missed the movement guard. Leaving out
16 April 2014, 26 March 2015 or 31 March 2015 and refitting reverses
it. A secondary test fixed after development applied the same step
directly to motion alone. It saved 0.74% in development and **cost
0.86% later**. No later date was used to choose the step or fit a model.

| Date | B tag | On beat / scored | Better / worse | Motion | Context | Adjusted | G |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106a | 6 / 8 | 5 / 1 | .207795 | .219476 | .190248 | +.029228 |
| 2014-04-24 | 114b | 11 / 12 | 7 / 4 | .106225 | .112799 | .108945 | +.003854 |
| 2014-04-29 | 119a | 21 / 24 | 6 / 15 | .202157 | .193694 | .228295 | −.034602 |
| 2015-03-02 | 061b | 196 / 358 | 108 / 88 | .224419 | .244655 | .240730 | +.003924 |
| 2015-03-19 | 078a | 13 / 32 | 9 / 4 | .203577 | .219893 | .217837 | +.002057 |
| 2015-03-26 | 085a | 54 / 98 | 42 / 12 | .192005 | .233852 | .206352 | +.027500 |
| 2015-03-31 | 090a | 51 / 67 | 23 / 28 | .215678 | .222548 | .236612 | −.014064 |
| 2015-04-07 | 097a | 15 / 17 | 9 / 6 | .120929 | .124089 | .124550 | −.000461 |
| 2015-04-10 | 100b | 32 / 39 | 17 / 15 | .148711 | .151114 | .152309 | −.001194 |
| 2016-04-12 | 103a | 11 / 31 | 4 / 7 | .154933 | .169633 | .165118 | +.004516 |
| 2016-04-24 | 115b | 7 / 17 | 5 / 2 | .146057 | .152435 | .157133 | −.004698 |
| 2016-05-12 | 133a | 5 / 6 | 3 / 2 | .422321 | .430314 | .455408 | −.025094 |
| 2016-05-13 | 134a | 2 / 5 | 1 / 1 | .209392 | .218971 | .206714 | +.012256 |

There were 247 and 43 unchanged forecasts. The later adjustment helped
39 times and hurt 33, but some misses were large. On **S19A line 2970**
(header is line 1), after waits of 4.91 and 4.82 s, predicted rotation
fell from 13.06 to 11.72°/s. The tag recorded **35.73°/s**. It had
already sped up from 11.82 to 26.52°/s in the two preceding two-second
windows. On line 3190 the same rule helped, moving 6.76 to 6.02°/s
against 2.41°/s observed.

The intervals resample complete date scores 20,000 times with fits
fixed. With 7 and 6 dates and recurring animals they describe instability.
Scoring each case equally gives G +.004463 and −.000727. Omitting the
busiest date in each panel gives +.019257 and −.002696. Dropping 133a
alone gives +.002084 later. Whole-block deletions range from −.001255 to
+.016635 in development and −.007119 to +.002179 later.

## Could the same pattern appear before the cue?

Yes. Sliding the movement forecast and target six seconds earlier
gave G −.004959 in development but **+.006386 later**, larger than
the real later gain. The third start is still in the future in this
diagnostic. The earlier codas may already be present. In 42 of 72
on-beat and 23 of 43 off-beat later cases, rotation had already
fallen between the intervals [−4, −2] and [−2, 0] s before the
third start. This is compatible with a shared state.

Rotate the on-beat sequence against the fixed forecast errors within
each excerpt and role. This preserves runs up to the join. In
development, only **2/999** shifts did at least as well (add-one tail
.003). Later, **868/999** did (.869). Of 75 and 26 blocks, 40 and 15
contained both timings. This is a structural control. It does not
simulate calls conditional on the waits in the model.

Even knowing the answers could not make **any constant downward
step** save 1% later on this fixed context model. For step d ≥ 0,
indicator c and residual r = observed − context, average the saving
−2dcr − d²c with the same weights. Later this gives
**.037254223d − .617133752d²**. Its maximum is .000562, just 0.27%.
Subtracting the exact mean saving under rotations gives
**−.056385676d**. Every positive step loses that comparison.
This bound applies only to these forecasts and weights.

## Two apparently better answers

Both of these planned restrictions lost in development. We investigated
their later gains **after** scoring, without refitting.

- Tightening the competitor screen from 5 to 20 ms left 500 and 92
  forecasts, G −.003246 and +.019318. Only one later date improved.
  It had a single surviving forecast, 133a line 3716. Without it
  the later gain is −.005516.
- Keeping the first triple and never reusing one of its codas left
  283 and 53 forecasts, G −.001089 and **+.018209**. That later gain
  survived deleting any one date. But the first possible choice is
  unusual. There are **2,015,539,200** ways to keep the maximum 53
  without reusing a coda, with the same number per date. Their gains
  range from −.035857 to +.025586 and average **−.003173**. Only 40.9%
  improve the forecast and 1.32% do at least as well as the earliest
  choice. These are alternative selections of the same cases, not
  independent observations or a significance test. The extremes
  use hindsight. [Counting method](../../experiments/marked-cadence/README.md#which-triples-count).

## Can we tell there were two whales?

The [Dominica Sperm Whale Project recordings retagged by Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
supply local labels. [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
supply movement on the receiving tag. A role number cannot establish
a continuous caller. Echoes, missed or obscured clicks, tag slip,
signal processing and unknown sound paths remain possible.

A second tag's annotations credited its own wearer on all three matching codas in
**21 development triples** across three dates, 19 on beat. The
adjustment raised error from .156138 to .167821. No later triple
passed this check. Neither 10 s decoy offset linked any final coda.
The offsets were themselves estimated using acoustic matches.
Even these links cannot prove a direct path or hearing.

[Additional screens and sensitivity](../../experiments/marked-cadence/README.md#limitations)
leave the result exploratory. A planted .10 reduction saved only
0.67% later after refitting the baseline, so failure can miss a real
change of that size. The next test needs new paired deployments,
independent localization, attachment and timing checks, continuous
audio annotated blind to movement and enough disjoint triples of both
kinds on each date. Compare both animals' earlier movements and measure
when any change starts relative to arrival.
