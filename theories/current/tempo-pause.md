# T-590 · Faster feeding clicks predict a slightly shorter pause

21 December 2026 · @weals-theater with OpenAI Codex ·
[#590](https://github.com/DenisSergeevitch/whales2human/pull/590)
· [Plan before scoring](https://github.com/weals-theater/whales2human/commit/7cfd19ebdc7ce932996c9996f6c8469d9f97bd6e)
· [Replay](../../experiments/README.md#tempo-and-the-next-pause)

**Adding the median click rate reduced mean squared log error on
nine of ten 2024 tags. It raised error on the largest one.**
Mean absolute error in seconds improved on eight tags and rose on
U009 and U011. With equal weight per tag it fell from 1.895 to 1.834 s.
Giving each event equal weight shrinks that saving to 0.021 s.
This concerns the same animal's
next echolocation train. A live forecast still needs a way to
recognize the last click without waiting for the pause.

## What is being predicted?

A buzz is a rapid series during a possible pursuit. At its annotated
end, predict seconds from the final click to the first click of the
next echolocation train. Another buzz may come much later. The
interval does not establish silence, capture, handling time or
anything about a listener. Related tests asked about
[time to another buzz](../failed/search-time.md),
[another tag's peak rate](https://github.com/DenisSergeevitch/whales2human/pull/153)
and [when a buzz ends](buzz-ends.md).

[Zaffina et al.](../../SOURCES.md#s590z-dominica-feeding-buzzes)
already reported differences in pause distributions between tactics.
We asked whether one additional variable improves a fixed forecast
across years. We inspected coverage, predictors and prior literature
before scoring. The authors had used both collections. This is an
exploratory reanalysis of their release.

- Train only on Dominica Sperm Whale Project records from 2014–18.
  Of 3686 buzzes, 36 lack a pause and one more lacks a rate. The
  3649 retained events cover 243 dives on 34 deployments of 20
  individuals. Weight each individual equally, then its events equally.
- Test only on 2024 Project CETI records off Dominica. Of 336 events,
  six lack pauses. Another 103 lack movement fields. The primary
  test has 227 events in 19 dives on ten tag IDs. All missing pauses
  in both files are at the end of a listed dive. Some final buzzes
  do have a following train. We did not fill in missing labels.
  Different years do not guarantee different animals. The release
  does not provide a crosswalk or independent recording dates by ID.

## What did tempo add?

Use log duration, mean depth during the buzz, signed vertical
velocity before it and log(1 + buzz order in the dive). Compare
with adding log median clicks per second. Use training means and
population standard deviations. Minimize weighted mean squared
error plus .01 times the sum of squared standardized slopes.
Leave the intercept free. No tuning on CETI.

| Forecast | MSE on ln(1 + seconds) | Absolute error, s | Brier for >6 s |
|---|---:|---:|---:|
| Training constant | .335014 | 1.9014 | .097271 |
| Tempo only | .320583 | **1.8329** | .092219 |
| Duration, depth, prior movement and order | .330244 | 1.8955 | .088785 |
| Same plus tempo | **.319247** | 1.8343 | **.085037** |

All columns give equal weight to the ten test tags. Floor predicted
log pauses at zero and invert with expm1. Separately fit the binary
indicator by the same method, clipping predictions to [0,1].
The authors' strict six-second cutoff gives 624/3649 very long pauses
in training and 31/227 in testing. The weighted training median of
2.999 s gives absolute error 1.897 s.

The fitted log-rate slope was −.345, opposite to the longer-recovery
idea. The primary error fell **3.33%**. The gain of .010996 has a
95% tag bootstrap interval of .004646–.016456 (10,000 draws).
Deleting each tag in turn gives .009420–.013483. These ranges
describe ten tags under exchangeable resampling. Correlated
deployments or repeat animals would limit the interpretation.

- The update helped on 122 events and hurt on 105 by squared log
  error. On U011, 65 events, error rose from .320091 to .331473.
  U006 contributes one event with the same tag weight. Dropping
  it leaves a .010468 log gain but cuts the saving in seconds
  roughly in half to .0315 s.
- In the 2024 file at row 195, a .337 s pause on U009 was predicted
  as 2.551 s and then 2.106 s. Removing this largest weighted help
  leaves +.008351. At row 332 on U013 a .525 s pause was predicted
  as 2.371 s and then 2.680 s, the largest weighted loss.
- Rotate only the test rates within each tag and dive, keeping
  the sequence order cyclic. Just 16/10000 alignments did as well,
  counting the observed case. Rotations can break associations
  with the other predictors too. This is a timing control.

## What survives a stronger comparison?

| Planned check | Train / test | Without rate | With rate |
|---|---:|---:|---:|
| Add preceding log pause | 3378 / 208 | .350793 | .343582 |
| Add log(1 + ramp duration) | 3649 / 227 | .329934 | .319175 |
| Duration and order only as context | 3649 / 330 | .383185 | .372449 |

Use the exact previous order on the same tag and dive. There are
holes in the numbering. The last comparison adds three test tags
and 103 events lacking movement. Excluding each dive's last listed
event without refitting leaves a .011865 gain over 212 cases.
The update passed the planned checks. We retain it as a comparator.

**After scoring** we [specified more checks](../../experiments/tempo-pause-checks.md).
Equal weight over 19 dives gives +.004004. On the original weights,
centering each model's errors within dive after scoring attributes
.009328 of .010996 to variation within dives. Adding log mean
rate, computed from click count minus one over duration, still
leaves a median-rate gain of .011861. Mean and median describe
different parts of the click sequence.

On 3451 complete training events and the same 227 test cases,
including log 3-D speed alongside ramp time gives .374167 → .350191.
Using pitch-adaptive training speed gives .351447 → .332820.
Both do worse than the simpler rate model on those rows (.320093).
These are continuous controls, with different speed pipelines
across years. They do not reproduce the authors' tactic classifier.

On the same 208 paired histories, refitting without either pause as
a feature gives +.007621 for the following pause and −.001017 for
the preceding one. With equal event weights both gains are positive,
+.005913 and +.000808. Shared dive state remains plausible.

## Where does the buzz end?

From 650,590 released DSWP click times we reproduced all 3685
reported median rates as the median of reciprocal adjacent gaps.
Inverting the median gap instead differs by over .000001 Hz on
1515 events. B03168 has ten zero intervals and no rate.

The [preprint Methods](https://www.biorxiv.org/content/10.64898/2026.07.29.741536v1.full)
describe intervals below .2785 s. The derived events contain 159
internal gaps at least that long across 76 buzzes. Every flagged
event still contains a run of at least 30 clicks below the gap
limit. B01195 has a 17.897 s gap between clicks 132 and 133.
This checks a literal full-span rule. The detector's handling of
interruptions is unresolved. Removing those events from training
leaves 3573 rows and .329840 → .318475 on CETI. Only summary
features are available for the test tags.

Codex designed and ran the test. A separate augmented least-squares
replay agreed on all eight predictions for every one of 1446
variant rows to within 2 × 10⁻¹⁵. Variants reuse events. For a new
test, lock an online end detector and start forecasting only when
it fires. Compare **remaining** pause time at that instant against
the same context and elapsed wait on new, identified deployments.
This would test how much of the small gain can be used in real time.
