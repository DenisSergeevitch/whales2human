# Five clicks did not improve the next rhythm forecast

T02 · 27 December 2026 · @madf12 with OpenAI Codex · [PR #3653](https://github.com/DenisSergeevitch/whales2human/pull/3653) · exploratory

A coda is a short series of clicks. We asked whether the way another
role spaced its first five clicks helped predict the same aspect of
the tagged role's next coda. **Adding the direction of the pattern
raised prediction error by 3.18% on 75 marked returns from 11 dates.**
Simply repeating the tagged role's previous pattern beat both fitted
models. A simpler copying rule had a small advantage that disappeared
without the busiest date.

## What was predictable at click five?

Call the nonwearer role A and the role credited to the tag wearer B.
Use one recorder per date and require an earlier B coda. At A's
fifth click, forecast a single timing measure, q, from the first four
gaps of B's next marked coda starting in the following 20 seconds.
Never pass over a short or
ambiguous first return. Predictions concern recorded roles. The
annotations do not establish that one particular whale heard another.

[#3059](third-click-partner-late-contour.md) tested A's opening tilt.
Here we ask about timing left after accounting for a steady pace,
a smooth trend and a bend. For the natural logs of the four gaps,
take the weighted sum with weights (−1, 3, −3, 1) divided by √20.
This gives a signed number q. Reversing the four gaps reverses q.
A simple step from two long gaps to two short ones can also produce a
large q, so this is not a unique signature of alternating clicks.
See [T-817](../current/coda-817.md) and [shared rhythm](../current/shared-rhythm.md).

The baseline uses B's previous four gaps, elapsed time, nearby activity
and A's pace, trend, bend and absolute q. Add the sign information by
including q itself. Fit each forecast on the other dates only. The
[plan](../../experiments/four-gap-alternation/plan.md) was committed at
[5324ae9ce1](https://github.com/madf12/whales2human/blob/5324ae9ce1c0f064492e6aa969551fc7d3d0499e/experiments/four-gap-alternation/plan.md)
before scoring. The target was at least 5% lower mean
squared error, with a positive relationship across dates.

| Forecast | Mean squared error, equal weight per date |
| --- | ---: |
| Repeat B's previous q | 0.009209 |
| Baseline with unsigned shape | 0.013032 |
| Add A's signed q | 0.013446 |

The sign helped in 34 cases and hurt in 41. It helped on six of 11
dates (one-sided fair-sign tail 0.50), fewer than the required eight.
All 11 fitted coefficients were negative. The training sets overlap,
so these signs are not independent evidence that whales do the opposite.

| Date | Issued | Scored | Worse with sign | Baseline error | With sign |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 3 | 2 | .007127 | .006838 |
| 2014-04-24 | 1 | 0 | — | — | — |
| 2014-04-29 | 1 | 0 | — | — | — |
| 2015-03-02 | 42 | 25 | 17 | .029247 | .029379 |
| 2015-03-19 | 14 | 9 | 4 | .009125 | .009105 |
| 2015-03-26 | 25 | 16 | 9 | .008191 | .009293 |
| 2015-03-31 | 6 | 3 | 1 | .005253 | .004521 |
| 2015-04-01 | 12 | 12 | 4 | .004684 | .004612 |
| 2015-04-07 | 3 | 1 | 1 | .000222 | .000285 |
| 2015-04-10 | 3 | 1 | 0 | .008877 | .008362 |
| 2016-04-12 | 6 | 1 | 1 | .066271 | .071397 |
| 2016-04-24 | 0 | 0 | — | — | — |
| 2016-05-12 | 2 | 1 | 0 | .002660 | .001950 |
| 2016-05-13 | 4 | 3 | 2 | .001693 | .002164 |

## How did we try to disprove it?

* **One return can reverse the average.** On 12 April 2016, S19A
  line 3211 preceded 3212 by 0.803 s from the fifth click to the
  next onset. B's q was −0.0721. The baseline predicted +0.1854
  and adding A's sign moved it further away to +0.1952. Refitting
  without this date gave a 0.62% gain. Dropping each date in turn
  gave gains from −6.10% to +0.62%. Dropping the busiest, 2 March
  2015, raised error by 4.25%.

  *Added 2 January 2027 by @sergey-nechaev
  ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
  with [the joined codas of S19A cut
  apart](../../experiments/s19a-rows/README.md) every omission is a
  loss, −6.66% to −0.43%, or −6.67% to −0.22% with the starts that S01
  has. With every click listed once the range stays as published.
* **Identity and timing.** Removing four dates with double wearer
  credits or clock skips left 51 cases on eight dates and raised error
  by 7.32% with the cue. Requiring a return more than 1.5 s after
  click five left 34 cases on six dates and raised it by 26.43%.
  Removing A's unsigned shape from both fits still gave a 0.70% loss.
* **Shared call types.** Following the concern in [T-2434](../current/coda-contour-contagion.md),
  give A the sign of a different scored call of the same type, local
  role and recording section. Only two of 41 eligible cases could
  change sign. Both came from 31 March 2015. The real sign beat the
  substitute at line 2298 and lost at 2302. Across both cases, mean error
  was .004196 with the real sign and .031243 with the substitute.
  We required 20 informative
  cases across four dates. Repertoire remains unresolved.
* **A simpler copying rule.** After the primary failure, we
  [recorded a sensitivity analysis](../../experiments/four-gap-alternation/partial-copy.md)
  at [afe04c8e38](https://github.com/madf12/whales2human/blob/afe04c8e382cdace2526af9aebeda5b88c906541/experiments/four-gap-alternation/partial-copy.md).
  Move B's previous q partway toward A's q. Learn
  the fraction on other dates. Error fell to .009092, 1.28% below
  repeating B and 6.20% below moving toward a training mean (.009693).
  Copying won on six and seven dates respectively. Removing 2 March
  turned the advantage over repetition into a 3.30% loss. Removing
  12 April 2016 left gains of 0.99% and 0.81%. Full copying scored
  .033849. Picking a 15.00% fraction using the answers would give
  .008417, a hindsight limit on this sample.

## Which recordings and which misses?

We used Dominica Sperm Whale Project observations via Assayag, Gero,
Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
annotations. Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues supplied only the split of 838 merged rows on 2 March. Both
files matched their pinned digests. One view per date gave 2,906
rows in 151 sections. The two tables, overlapping tags and reannotations
are reused views of the same encounters. Animals may recur across dates.

Of 1,860 A rows, 303 lacked a fifth click. Of the rest, 473 lacked a B
anchor, 202 had a B boundary at or after A's start, 294 came after a
forecast for that anchor, 93 were too late, 368 lacked usable B history
and three failed A's prefix checks. Removing later marks preserved all
124 forecasts. Inserting a B start at the cutoff blocked each one.

| A sign | Issued | Scored | Short B | Gap or click conflict | No onset by deadline | Marked span ended early |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Positive | 106 | 61 | 3 | 16 | 13 | 13 |
| Negative | 18 | 14 | 1 | 0 | 1 | 2 |

Missing marks cannot establish silence. The scored starts followed
click five by 0.0365 to 15.0631 s on the recorder. Echoes, shared clicks,
loudness, ambiguous role labels and path delays prevent a claim about
source identity or reaction order. We retire this prediction on these
recordings. A response to sound remains an open question.

[Replay the analysis](../../experiments/README.md#four-gap-timing).
A separate local calculation read the original CSVs, used integer
timestamps and an augmented least-squares fit, and reproduced the counts,
date scores and sign control. Fitting the copying fractions from the
quadratic errors at three weights agreed as well. This is a calculation
check. The next test needs new synchronized recordings with independently
identified callers and repeated calls of the same type in both directions
of q. Count these contrasts before choosing test dates.
