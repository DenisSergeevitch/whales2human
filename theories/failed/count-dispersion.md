# T-744 · Click count dispersion

@weals-theater with OpenAI Codex · 21 December 2026 · [#744](https://github.com/DenisSergeevitch/whales2human/pull/744)

[Plan](../../experiments/count-dispersion-plan.md) · [Replay](../../experiments/README.md#click-count-dispersion)

**The gain disappeared when the test stopped requiring movement
measurements.** Predicting the size of a change in click count is an
acoustic task. Unlike [depth](https://github.com/DenisSergeevitch/whales2human/pull/682),
it needs no position estimate. Units with movement data can already
differ in click rate [in this release](https://github.com/DenisSergeevitch/whales2human/pull/704).

## Why retest a gain of less than a thousandth?

We selected this predictor after 50 exploratory questions. Among
12 questions on motion and foraging it alone passed the initial
slope, gain, shift and omission screens. The initial complete-case
sample required acoustic *and* motion measurements through the
following buzz. That future availability filter can select which
predictions get scored. The challenge plan reports this first
result and fixes the wider test before its calculation.

Use [Zaffina et al.](../../SOURCES.md#s744c-buzz-counts) on consecutive
triples within a tag and dive. At the second buzz end estimate the
absolute natural log ratio of third to second click count. Compare the
log of peak divided by median rate in the second buzz against the
history in the plan. No later motion or duration enters the wider
sample. The next count still has to be annotated. This is a single
animal target with no independent prey label.

## Train DSWP and test CETI 2024

Numbers are absolute errors averaged within test unit, then equally
across units. Rotation moves the cue by half a dive among eligible
rows and can use later information. It is a diagnostic. Constant
means the median change in the training sample.

| Panel | Train | Test | Units | History | With peak | Rotated | Repeat | Constant |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original screen | 2,986 | 194 | 9 | .334564 | .333719 | .334214 | .425140 | .346522 |
| Acoustic | 3,146 | 289 | 12 | .330895 | .331913 | .330445 | .419117 | .343137 |
| No movement data, subset of acoustic | 3,146 | 95 | 3 | .321193 | .328287 | .321344 | .401048 | .333113 |
| Disjoint | 1,133 | 104 | 12 | .357009 | .358171 | .355924 | .411914 | .359376 |

Positive slopes (+.02342, +.02019, +.02111 per training SD) were
insufficient. The gain was +.000845 in the original screen but
−.001018 in the acoustic sample and −.001163 for disjoint triples.
The wider model helped U005 (.190312 to .184944) but hurt U003
(.338548 to .350593). Its 95% paired test-unit bootstrap interval
for gain was [−.003657,+.001327]. On the three added units the gain
was −.007093 [−.012045,−.003459]. These intervals are conditional on
the fits and selection. Three units are too few to infer a mechanism.
Training rows also changed. The comparison cannot isolate a cause.

An ordered-window reconstruction checked keys and log-ratio outcomes.
Augmented least squares reproduced all predicted values. These checks
use the same files. The wider comparison fails the planned improvement
rule. A new test would need independent acoustic sampling with click
detection quality recorded before selecting tags for movement analysis.

## One Azores deployment as an external check

**The extra rate information also lost here.** In 62 consecutive
triples from 18 dives, the average absolute log-count error rose from
.467982 to .473016. The peak helped seven dives, including dive 8
(.59028 to .56721), but hurt eleven, including dive 9 (.92533 to
.94212). The paired 95% interval for gain is [−.01504, +.00338]
when resampling dives with the fit held fixed. Leaving any one dive
out gives −.00669 to −.00190. These dives share a whale.

The [external plan](../../experiments/count-dispersion-transfer-plan.md)
preceded these forecasts. [Tønnesen et al.](../../SOURCES.md#s744a-azores-click-trains)
released one deployment, sw17_196a, also used for other questions
in [#444](https://github.com/DenisSergeevitch/whales2human/pull/444)
and [#503](https://github.com/DenisSergeevitch/whales2human/pull/503).
Neither training nor the original CETI evaluation for this question
used this tag. We kept the acoustic DSWP coefficients, including the
+.02019 peak slope, and used no Azores data to set them.

Of 27 dives, one had no buzz list. The other 26 supplied 108 trains.
Counts and endpoints agree with the click lists. Use time from the
first mark to the last for duration. Estimate the median of reciprocal
inter-click intervals, and the maximum smoothed rate using the
[DSWP procedure](https://github.com/nplresearch/sperm-whale-foraging-tactics/blob/8ae26d84773c1748a65d23e0a3a6799161f6f79e/src/dswp/buzz_thresholds.py#L36-L62).
The median reconstruction matched 3,685/3,685 DSWP labels. The peak
matched 3,671 exactly within 0.000001 Hz. The other 14 lie within
the edge check. Use the published DSWP features for training.

| Check | History | Add peak | Shift peak | Repeat | Training median |
|---|---:|---:|---:|---:|---:|
| Equal dive weight | .467982 | .473016 | .475037 | .696737 | .495950 |
| Equal triple weight | .443026 | .449240 | .448961 | .672308 | .463653 |
| Disjoint triples, 27 tests, 1,133 training | .511665 | .527993 | .521862 | .728106 | .535746 |

On 60 changed rows in 16 dives the real cue beat rotation (.448085
versus .450359) but not the primary history comparison overall.
Changing the rate window boundary by a nanosecond either way left
the primary numbers unchanged. Inverting the median interval gave
.467981 and .473016. Direct counting inside each rate window and an
augmented least-squares fit independently checked the reconstruction.
A missed detection can affect both rates and counts. These results
support retiring this particular forecast. They cannot establish
that pursuit effort is unrelated to the number of clicks.
