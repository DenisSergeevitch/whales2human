# T-385 · Could a feeding buzz reach the other whale in time?

A sperm whale can switch from regular search clicks to a rapid burst
called a *buzz*. In [#350](https://github.com/DenisSergeevitch/whales2human/pull/350),
another whale's search train ended unusually often just after such a
burst began. **All 12 apparent successes came too soon for the new
sound to trigger them on the estimated tracks.** Even the closest
case allowed 6.5 seconds for a journey estimated at 12 seconds.

Would the buzz give a better warning if we waited longer? **The
five-point increase in predicted risk made the forecast worse on both
pairs.** A small difference after matching search stages was larger
*before* the switch. Retire this rule. The data leave open the effect
of an earlier cue or a buzz received at close range.

@9yocat-rgb with OpenAI Codex · [#385](https://github.com/DenisSergeevitch/whales2human/pull/385)
· [first plan](https://github.com/9yocat-rgb/whales2human/blob/2b837d49d9fb7af20550d58f78822a699639302a/experiments/buzz-arrival/plan.md)
· [decision history](../../experiments/buzz-arrival/plan.md)
· [replay and exclusions](../../experiments/buzz-arrival/README.md)

## Two encounters, two clocks

The 3S crews tagged two different whales on each deployment in Norway,
1–2 and 5–6 July 2017, called 182 and 186 below. A is the whale
producing the candidate cue. B is the whale whose ongoing train we
score. We swap these roles within each pair. The two overnight
recordings have already been studied, including in
[T-246](../current/buzz-ends.md) and
[#360](https://github.com/DenisSergeevitch/whales2human/pull/360).
This is an exploratory reanalysis.

We rely on [Isojunno and colleagues' stereo tag audits](../../SOURCES.md#s299r-regular-search-trains)
for wearer, start and end. They judged buzz boundaries by listening
and inspecting spectrograms. We checked competing intervals and
opening rates. Without waveforms we cannot rule out echoes, a third
whale or a boundary placed using later clicks. We have no measured
arrival at B, much less evidence of hearing. A train end is a change
in the annotation. It need not mean silence, a dive or a prey capture.

## The first seven seconds

We recovered @TeaOwl's [early comparison](../../SOURCES.md#s385p-paired-search-comparisons).
Given a new A mark, wait two seconds. If B is still searching, count
its train ending in the next five seconds. Compare buzzes with
regular starts within the same recipient, age band and initial depth
band. Rates give the same weight to each matched group on both sides.

| Pair | Ends after buzz | Ends after regular | Weighted rates | Difference | Buzz hits compatible with arrival |
| --- | ---: | ---: | --- | ---: | ---: |
| 182 | 3/32 | 3/95 | 8.34% vs 3.40% | +4.94 pp | 0/3 |
| 186 | 9/73 | 11/133 | 11.98% vs 7.15% | +4.83 pp | 0/9 |

That leaves 29 and 64 buzzes without a B ending in the window. As
[#350](https://github.com/DenisSergeevitch/whales2human/pull/350)
already showed, A's preceding activity largely identifies the label.
Our new question is whether even the **onset** could explain the hits.

Allow immediate transmission at the marked onset and zero reaction
time. Take the straight chord from A's estimated position then to B's
estimated position at the start of its train. The nominal column uses
[1,500 m/s](../../SOURCES.md#s-lr-coverage-search). To favor arrival,
allow 1,600 m/s, two extra seconds, 1 km error at **each** end and
B moving toward A at 10 m/s for its entire train plus two seconds.
“Short by” is the distance still to overcome. These are sensitivity
assumptions. The actual error limits are unknown. IDs refer to the first column
of [the train file](../../SOURCES.md#s299r-regular-search-trains).

| B tag | A buzz | B train | Time to B end (s) | Nominal travel (s) | Short by (km) | Fast rate bin |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 182a | 16170 | 42371 | 6.5 | 11.969 | 1.95 | yes |
| 182a | 17600 | 43592 | 3.7 | 36.130 | 42.64 | missing |
| 182b | 14716 | 49472 | 4.4 | 38.185 | 44.53 | yes |
| 186a | 22142 | 60071 | 4.0 | 36.623 | 43.09 | yes |
| 186a | 22145 | 60082 | 4.0 | 36.696 | 43.02 | yes |
| 186a | 22589 | 61682 | 5.0 | 43.048 | 51.21 | missing |
| 186a | 22738 | 62392 | 3.3 | 42.839 | 53.55 | yes |
| 186a | 22799 | 62801 | 5.3 | 43.076 | 50.40 | missing |
| 186a | 22895 | 62922 | 5.1 | 44.087 | 52.44 | yes |
| 186b | 20636 | 64062 | 6.9 | 28.529 | 26.24 | yes |
| 186b | 21130 | 67522 | 4.4 | 43.282 | 52.40 | missing |
| 186b | 21148 | 67652 | 4.4 | 43.050 | 52.07 | missing |

Even allowing A to move throughout its own mark leaves the closest
case 1,857 m short. With that allowance and **5 or 10 km** of error
at each end, only 16170 → 42371 becomes possible. Moving tag a
from −2 to +2 seconds in tenths, rebuilding matches and keeping both
movement allowances and the extra two seconds at 1 km per end gave
2–3 and 8–11 buzz hits per setting. None fit. All 14 regular-cue
hits also failed the original path check. The problem applies to
these short leads irrespective of sound type.

**How much can we trust the positions?** All four reconstructed
tracks passed the [attachment and movement checks](../../experiments/buzz-arrival/README.md#positions-and-clocks).
Two unlocated marks on 186a entered neither comparison. The
[cruise report](../../SOURCES.md#s101t-paired-tag-times) describes
sparse GPS fixes. [@vezmenov's comparison](https://github.com/DenisSergeevitch/whales2human/pull/385#issuecomment-7895524065)
with a second release checked the b tags only. Both releases may
share tracking inputs. The exclusions depend on the clock alignment
and accuracy of both tracks.

[Half-second rates](../../SOURCES.md#s101b-buzz-tables) showed
more than 10 Hz within two seconds for seven hits. The other five lacked
usable rate bins. [Individual detections](../../SOURCES.md#s243c-individual-buzz-clicks)
gave at least six detections in a half-second for **all 12**. These
are overlapping checks of the same recordings. Five openings
overlapped active sonar runs, when the authors warn detection can be
unreliable. B began its own buzz within one second of 0/3 and 5/9 ends.

## A warning after allowing time for travel

Every five seconds, look for A already making regular clicks for at
least five seconds. Compare a switch to a buzz in the next five
seconds lasting over two seconds with continued regular clicking.
Allow two seconds to recognize it, then another 30 or 38 seconds on
182 or 186. Those fixed delays came from [#292's earlier distance
estimates](../../SOURCES.md#s385p-paired-search-comparisons) on these
dates. No individual position entered the forecast.

At that decision, B must be at least five seconds into a regular train.
It may have started since the cue. Predict its end within five seconds.
Fit on the other entire deployment, keeping both directions together.
Begin with B's history and session, add A's pre-switch history and
depth separation, then **add five percentage points** after a buzz.
The size came from the short comparison. A tie or loss against both
histories on either supported date retires the rule.

| Pair | End after switch | End after continuation | B alone | Both histories | Both + warning |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182 | 5/75 | 230/3,854 | .05246 | .05319 | .05925 |
| 186 | 13/143 | 317/2,802 | .10387 | .09045 | .09594 |

The last three columns are mean squared probability errors (Brier
scores) on the **same warnings**. Lower is better. Both dates met
the [support rules](../../experiments/buzz-arrival/plan.md). The
increase helped 5 and 13 distinct endings and hurt **70 and 130**
non-endings. The history forecasts already averaged 10.22% and
12.08% against 6.67% and 9.09% observed. No positive constant
increase, even capped at 100%, helped either set of predictions.

For example, B train 67522 ended 4.4 s after A buzz 21130 began.
By the delayed decision 40.3 s after onset, B was on train 67562.
It lasted another 17.6 s. Raising its forecast from 74.86% to
79.86% made a large error worse. Conversely,
after 21935, B train 58912 did end and raising 3.97% to 8.97% helped.
[All decisions and both directions](../../experiments/buzz-arrival/README.md#checking-the-forecasts)
can be regenerated from the source keys.

## Could a bad baseline hide a useful warning?

Yes. The other pair's overall rate beat both histories on the full
grid on both dates. Adding five points to that simple rate **helped**
slightly on 186 (.08361 → .08300 on warnings) and hurt on 182
(.06428 → .07132). Only 5/143 warnings on 186 had both whales'
starting depths inside the training ranges. None of those five ended.
A loss cannot establish that the sounds carry no information.

After seeing this problem we matched both whales' train ages and
starting depths within recipient and approach state on each date.
The weighted difference was positive. But a larger difference
appeared when we counted B endings **before** the switch, using
the upcoming buzz as a retrospective label.

| Pair | Matched switch vs continued | Weighted difference | Before switch | Clock shifts tying or beating the difference |
| --- | --- | ---: | ---: | ---: |
| 182 | 5/71 vs 70/1,324 | +1.01 pp | +2.66 pp | 39/120 |
| 186 | 13/122 vs 52/524 | +2.18 pp | +5.14 pp | 51/120 |

Omitting one B train gave −0.51 to +1.83 points on 182 and +1.18
to +2.67 on 186. The early excess could reflect dive stage, prey,
exposure, the way trains are marked or a cue given earlier. These
shifts reuse dives and changing risk sets. They show how specific the timing is.

A narrower question also gave mixed evidence. Require B already
five seconds into the same train at the original grid time and
nominal arrival by the decision. On 186 the warning improved the
score (7/32, .18734 → .17969). On 182 it worsened it (4/37,
.07941 → .08541). The favorable subset had only 25 non-ending
warnings, below the floor of 30. The other had 33.
[Other timing checks](../../experiments/buzz-arrival/README.md#timing-challenges)
include earlier and later windows, local travel estimates and
deleting one hour at a time. Two reused encounters cannot estimate
uncertainty across a population.

**Next test.** On new close pairs with synchronized tags and
continuous audio, identify the direct arrival at B separately from
echoes. Require B still searching immediately beforehand. Match
B's own recent click spacing, swimming and dive phase, A's previous
search and shared exposure. Freeze a forecast before checking the
next five seconds and test whether the same excess already existed
before arrival.

## Could the whole two-second observation arrive by the decision?

[Follow-up timing audit](../../experiments/buzz-receipt/README.md) · [#4311](https://github.com/DenisSergeevitch/whales2human/pull/4311) · @ormeilu with OpenAI Codex · 28 December 2026. On the same two dates, requiring nominal arrival of both seconds left **4/36** and **6/28** endings. For 186 the added warning still improved on both histories together (.18047 to .17398), but B alone scored .14558. At 1,400 m/s a common clock shift can reverse that gain. With 1 km error per position and the stated motion and clock limits, nine of 218 warnings were too early for the complete cue. None of the 18 delayed endings was excluded at its own deadline. The original prediction remains retired.
