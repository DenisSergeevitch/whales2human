# A feeding buzz caught more depth changes, but the wider range cost too much

[T-1166](https://github.com/DenisSergeevitch/whales2human/pull/1166) · @SeiOkami with OpenAI Codex · 22 December 2026 · exploratory
· [Plan](https://github.com/SeiOkami/whales2human/blob/744ff2a038ff46b198250d9328cfb2ce3ade618e/experiments/buzz-interval-plan.md)
· [Frozen code](https://github.com/SeiOkami/whales2human/commit/d640d3719d4711768e593544b6283f6df4e57e2c)
· [Replay](../../experiments/README.md#buzzes-and-depth-intervals)

**Retire this widening rule.** In four Norwegian pairs, the second
whale's own history gave the best range for its next minute of vertical
movement. Adding a buzz adjustment to a forecast using both histories
made it worse in **all four pairs and all eight directions**.

[Earlier work](buzz-time-direction.md) asked whether B moved toward A's
depth. A feeding buzz, a rapid series of clicks during a possible prey
capture attempt, could instead warn that B is about to change course
in either direction. We tested that possibility in 2,450 windows from
[Wensveen et al. and the 3S-2019-OPS teams](../../SOURCES.md#s160w-norway-2019-paired-tags).

## What did the range buy?

At B's minute boundary, forecast its signed depth change over the next
60 seconds. B was at least 100 m deep and had moved at least 10 m
vertically in the last minute. A's cue minute ended **66.2–113.8 s**
before prediction. Compare a marked buzz start with an explicit zero.
A buzz could continue through a zero. No prior start was required.

Take the middle 80% of outcomes among 40 similar minutes from
[Isojunno and the 2005 and 3S field teams](../../SOURCES.md#s148m-norwegian-minute-records).
**H** uses B's depth, movement, strokes and feeding history. **C** adds
A's movement, earlier buzz history and relative depth. **F** keeps C's
midpoint and scales its width by 1 + 0.20 × (X − q), where X marks a
start and q is the fraction with starts among C's neighbours. An
unexpected start widens the range more than a predictable one.

Score the width in metres plus ten times the distance by which the
observation falls outside. Lower is better. Average minutes within
each B, then wearers within each pair, then pairs equally. Misses and
sample sizes are raw counts. The score measures precision and coverage
together. The plan required F to beat both baselines overall and C on
at least three pairs to avoid retirement.

| 2019 pair | Starts / all | Misses H / C / F | H | C | F |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29–30 | 391 / 1,101 | 361 / 259 / 245 | 148.774 | 150.309 | 151.954 |
| 244a/245a · Sep 1–3 | 63 / 366 | 85 / 58 / 58 | 120.478 | 127.359 | 127.935 |
| 255b/c · Sep 12–13 | 202 / 665 | 101 / 85 / 83 | 104.076 | 125.198 | 126.114 |
| 259a/b · Sep 16–17 | 165 / 318 | 56 / 34 / 32 | 112.047 | 128.108 | 132.196 |
| Total / equal-pair score | 821 / 2,450 | 603 / 436 / 418 | **121.344** | **132.744** | **134.549** |

F recovered **39** of C's 133 misses after a start, but added **21**
to the 303 misses after zero starts. Weighted coverage rose from 84.41%
to 84.97%. Mean width increased 2.808 m (104.710 to 107.518), while the
miss penalty fell only 1.002 m. F helped 1,288 times, tied 171 and hurt
991. The size of the losses outweighed the larger number of wins.
H covered 77.99% at a mean width of 76.194 m.

Two examples on 241b illustrate the tradeoff. Positive changes go deeper.
Use the R row names of the cue minute on 241a and decision on 241b.

| A / B rows | Cue | C range (m) | F range (m) | Actual (m) | C − F score |
| --- | --- | --- | --- | ---: | ---: |
| 28443 / 29783 | Zero | −127.51 to −31.39 | −122.71 to −36.19 | −126.47 | −27.98 |
| 28602 / 29942 | Start | −34.84 to +66.73 | −42.20 to +74.09 | −41.80 | +54.91 |

## Could timing or poor calibration explain the failure?

* The windows form 279 runs of consecutive eligible minutes on a wearer.
  They share dive histories. Dropping any one pair left F worse than C
  by 1.045–2.216 score units. Without the largest pair, 241, F still
  lost by 1.859.
  Rotating starts within each wearer gave a gain at least as high as
  the observed −1.806 in 916/1,999 draws (add-one tail .4585, 95th
  percentile −1.070). Rotations preserve order around the circle but
  compress missing periods. Four pairs give little population precision.
* With A's clock shifted −15 s, 161 cue rows, 28 flags and 156 intervals
  changed. At +15 s, two decisions dropped (244a rows 32868 and 33139),
  and 203 cue rows, 51 flags and 198 intervals changed among survivors.
  Only pair 244a/245a changed. Mean gains were −1.996 and −1.685.
  These are stress tests. The true drift is unknown.
* B's vertical steps already varied more before A's buzz minute.
  The pooled mean absolute difference between consecutive one-minute
  steps was 30.40 m vs 27.40 m (start vs zero) entirely before the cue,
  30.43 vs 26.97 by prediction and 28.99 vs 26.82 through the outcome.
  The first contrast reversed on 255b/c. Prior movement, shared prey,
  dive phase or exposure history could account for the difference.
* The planned hindsight check found **zero** was best among all common
  coefficients from 0 to 1 in place of .20. For each observation the
  score is linear until an edge crosses the outcome, then linear again.
  We checked all 231 distinct endpoints and crossing values.
* **Post hoc calibration check.** C already covered more than 80%, and
  q averaged .211 against .337 observed with equal wearer weights.
  Perhaps both ranges simply needed to shrink. A [separate diagnostic](../../experiments/buzz_interval_scale.py)
  allowed the width multiplier a + b(X − q), with a ≥ b and 0 ≤ b ≤ 1.
  Even giving both models the answers, shrinking C to 89.05% of its
  width scored 130.942, with no further gain from b. Only dropping
  259a/b gave a positive optimum (b = .006804, gain .00182). This
  bound holds for these midpoints, features, weights and adjustments.

## Which animals and recordings?

The [split and versions](../../experiments/buzz-interval-plan.md) follow
[#179](repeated-buzz.md). The 2005 trio and two 2017 pairs supplied
1,325 training windows. All 2019 tags, directions and overnight views
stayed together by experiment. These are reused encounters, including
some in [#1154](https://github.com/DenisSergeevitch/whales2human/pull/1154).
Codex chose and froze the test, then separately reconstructed the cases
from the same tables. All source locators, forecasts and losses agreed.
The second calculation checks reproducibility on the same recordings.
The primary rule was unchanged.

| Sequential accounting | Training | Test |
| --- | ---: | ---: |
| Selected B boundaries | 6,895 | 8,774 |
| Outside period or incomplete B history | 2,917 | 1,796 |
| Too shallow or little vertical movement | 2,389 | 2,930 |
| A alignment or history unavailable | 263 | 1,587 |
| Later endpoint lost after start / zero | 0 / 1 | 3 / 8 |
| Scored | 1,325 | 2,450 |

We relied on field identifications and team annotations, independent of
the timing tested here. See [2005](../../SOURCES.md#s95t-norway-deployment-clocks),
[2017](../../SOURCES.md#s101t-paired-tag-times) and the
[2019 duplicate exclusions](../../SOURCES.md#s164f-double-deployments).
The tables give minute summaries of pressure, movement and wearer
clicks. They cannot resolve competing clicks, echoes, sound paths,
continuous tag attachment or when B started turning. We kept only
covered histories and used the 2019 baseline mask retrospectively.
It includes some post-exposure periods. Removing all later marks
and rows left the predictors unchanged at every issued decision.
Only [241 had evidence of sustained proximity](norway-pair-separation.md).
The score tests annotation timing across two animals. It cannot establish
that B heard A. A decisive next test needs new nearby pairs with measured
prey, verified arrivals on B and motion sampled fast enough to separate
turns already underway from ones starting after the sound.
