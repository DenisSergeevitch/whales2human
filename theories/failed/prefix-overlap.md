# T-1626 · On sw091b, P+A third-click Brier gain falls below .005 with a one-match 2 ms screen

**One return drives the failure on 1 April 2015.** On recorder
**sw091b**, the sixth mark of coda 2822 and the first of 2823 are
15.1 µs apart in the table. A single match within 2 ms suffices
to exclude a return. That pair flags both 2823 and 2824. The joint forecast
from [#1383](shape-risk.md) then clears .005 Brier gain on five
of six dates. **Only 2824**, one of two misses that day, breaks the floor
when removed alone. We checked all 37 single omissions for each rule.
The joint score of .002755 without 2824 was already in the
[#1383 method](../../experiments/shape-risk/method.md#a-fixed-event-and-a-new-predictor).

**Requiring two distinct matches restores the pass.** Switching to
**sw091a** under the original one-match screen also restores it for
P+A, while P alone still falls short. P uses the returning role's
previous opening. P+A can also adjust for the intervening role.

| 1 April only · fixed forecasts | Returns scored | P gain | P+A gain |
|---|---:|---:|---:|
| sw091b, original | 37 | .005489 | .009875 |
| sw091b, omit only 2823 | 36 | .008114 | .008200 |
| sw091b, omit only 2824 | 36 | −.001752 | .002755 |
| sw091b, one match, omit both | 35 | .000741 | .000829 |
| sw091b, two matches required | 37 | .005489 | .009875 |
| sw091a, one match, omit 2679 | 35 | .004751 | .005192 |

Even keeping all 37 returns and using the baseline on 2823 and 2824
leaves the joint rule at .000784. Ignoring only the sixth mark of
2822 instead leaves the opening features intact and all six dates pass.
The result depends on including one miss. It cannot establish a
general effect of close marks or an error in the annotation.

[@astandrik](https://github.com/astandrik) · 22 December 2026 ·
[PR #1626](https://github.com/DenisSergeevitch/whales2human/pull/1626) ·
[First public plan](https://github.com/astandrik/whales2human/blob/98c0967c6197b886f6acc1b92fd1b6e81347113d/experiments/prefix-overlap/plan.md) ·
[Replay and inputs](../../experiments/prefix-overlap/README.md) ·
[Recorder checks](../../experiments/prefix-overlap/coverage.md)

**Exploratory.** @astandrik commissioned the study. OpenAI Codex
designed the checks, wrote the programs, proof and text, and repeated
the calculations by different routes.
The plan records results already seen, including the six omissions and
the bound. The baseline fallback and the one-mark counterexample
followed that commit. We thank @DenisSergeevitch for the
[independent recount](https://github.com/DenisSergeevitch/whales2human/pull/1626#pullrequestreview-6467060365).
We now report the 37-case deletion check alongside the recorder
and two-match results. See the
[dated method note](../../experiments/prefix-overlap/plan.md#replay-details-added-22-december-2026).
All checks reuse the same field observations.

## What could another coda add?

A coda is a short series of clicks. B has started a coda and made two
clicks. P is the last earlier coda with B's local role label. A is the
intervening coda with a different label that started immediately before
B. At B's second mark on **one recorder**, predict the risk of a large
timing error at its third. B is already calling. We take the grouping
and role labels as given. A detector working live might need later
sound to assign them, as [#1602](https://github.com/DenisSergeevitch/whales2human/pull/1602)
illustrates on other recordings.

The [original method](../../experiments/shape-risk/method.md) finds 15
similar openings on seven earlier dates. A miss means B's next gap is
more than 30 ms from their median. The baseline risk *p* is the fraction
of those neighbours outside the same band. The P rule adds a warning
from the ratio of P's first two gaps. The joint rule can lower the risk
using A's opening. We keep all three probabilities fixed. Both the
roster and the baseline already use some information about A.

For a miss indicator *Y* and probability *q*, the saving is
**(p − Y)² − (q − Y)²**. Average within each recording date, then
give each date equal weight. The stricter question here is whether
**each** date saves at least .005. Credit the extra update from A
only for the difference between joint and P on identical returns.

## Six flagged returns come from three pairs

We reconstructed the [S01](../../SOURCES.md#s01-dominica-dialogues)
arrivals from the printed starts and inter-click intervals. In each
triple compare P with A and A with B, using **every mark through B2**
on both sides. Do not wait for either earlier call to finish. Flag
a return on a separation of at most 2 ms, including equality. The
133 returns use 236 codas in 23 recording sections. The 266 comparisons cover 194 distinct pairs.

| Date and tag | S01 rows | Click numbers, starting at 1 | Separation on paper | B rows affected |
|---|---|---|---:|---|
| 1 Apr 2015 · 091b | 2822 and 2823 | 6 and 1 | 15.1 µs | 2823, 2824 |
| 10 Apr 2015 · 100b | 3015 and 3016 | 13 and 2, then 18 and 3 | 51.4 and 47.6 µs | 3016, 3017 |
| 10 Apr 2015 · 100b | 3095 and 3096 | 5 and 1 | 7.6 µs | 3096, 3097 |

The header counts as row 1. There are four distinct contacts. A
contact can appear twice as the two roles exchange places. For 3016,
only the first of its two contacts is visible at B2.

**The two April 1 rows do different work.** At B row 2823, row 2822
is A. The extra update cuts a false alarm, reducing loss by .159189
relative to P on that one return. On the next return, 2822 is P and
2823 is A. At B row 2824 there is a miss. Both rules raise risk from
1/15 to 2/9 and save .266173 over the baseline. **A adds zero on
2824**, the row whose omission alone breaks that day's floor.

| Date | Returns before → after | Misses left | Joint before | Joint after | P after |
|---|---:|---:|---:|---:|---:|
| 2015-04-01 | 37 → 35 | 1 | .009875 | **.000829** | .000741 |
| 2015-04-07 | 9 → 9 | 0 | .007545 | .007545 | .007545 |
| 2015-04-10 | 40 → 36 | 9 | .039519 | .041646 | .041646 |
| 2016-04-24 | 10 → 10 | 4 | .023901 | .023901 | .023901 |
| 2016-05-12 | 26 → 26 | 4 | .026219 | .026219 | .024530 |
| 2016-05-13 | 11 → 11 | 0 | .012469 | .012469 | .012469 |
| **Totals and equal-date means** | **133 → 127** | **18** | **.019921** | **.018768** | **.018472** |

There were 19 misses before screening. A changed 3/133 probabilities
before and 2/127 after. Its extra saving fell from .001012 to .000296.
After screening, leaving out one date at a time gives mean joint gains
of .014193 to .022356. Leaving out one recording section gives .012974
to .020952. These ranges describe sensitivity to the grouping. They
are not confidence intervals. The average remains positive. On the seven earlier dates, the
[#1436 comparison](shape-risk.md) gave six losses and one tie for
the extra update over P.

## Can a different weighting rescue the day?

Even with the answer in hand, the best possible gain on the remaining
35 returns on 1 April is **971 / 283500 = .00342504…**, below .005.
This applies to any convex combination of the **three fixed columns**
*p*, P and joint. We even allow different weights on every return.

For a binary outcome the absolute error is *q* when Y = 0 and *1 − q*
when Y = 1. The smallest error in a mixture is therefore attained at
a vertex. Multiply each absolute error by 90. All three columns become
integers on these rows. Subtract the square of the smallest entry
from the square of the baseline entry, then add over rows.

| Errors × 90 in order p, P, joint | Count | Total saving × 90² |
|---|---:|---:|
| 0, 0, 0 | 12 | 0 |
| 6, 5, 0 | 1 | 36 |
| 6, 5, 5 | 12 | 132 |
| 12, 10, 10 | 3 | 132 |
| 18, 15, 15 | 5 | 495 |
| 24, 20, 20 | 1 | 176 |
| 42, 50, 50 | 1 | 0 |

The sum is 971. Divide by 35 × 90². If we require *p* on both
flagged rows of this date, those rows save zero. Keeping
all 37 in the average gives a ceiling of **971 / 299700 = .0032399…**.
Across all six dates that fallback yields .018067 for the joint rule
and still passes only five dates.

[Lean](../../experiments/prefix-overlap/Bound.lean) checks the integer
bound, attainment, and the strict inequality for arbitrary rational
weights. The vertex argument above also covers real weights. The
[replay](../../experiments/prefix-overlap/audit.py) independently binds
the table to S01. The ceiling says nothing about a new predictor, a
different target or the unobserved source of an arrival.

## Where the conclusion changes

- **Which pair?** All four subsets of the three episodes that omit
  2823–2824 pass five dates. All four that keep them pass six. Screening
  only P–A also leaves five. Screening only A–B leaves six.
- **How strong a flag?** Tolerances of .1, .5, 1 and 2 ms give the same
  six exclusions. With two distinct contacts required on the same edge
  by B2, only 3017 is flagged and all six dates pass. Using just the
  first three marks gives no flags. The first five flag only
  3096 and 3097.
- **What if only one mark is extra?** In a post hoc counterexample,
  ignore click six of 2822 alone. Keep every other arrival fixed.
  All opening features and outcomes are unchanged. Only the four
  April 10 rows remain flagged and six dates pass. Excluding two
  forecasts is a stress test, not an inferred correction to the audio.
- **Chance proximity?** Move the already observed left sequence by
  5 to 50 ms in 5 ms steps in each direction. At 2 ms, 0 or 1 distinct pair
  is close per shift, mean .45 versus 3 observed. This is a local
  diagnostic. It cannot distinguish real overlap, echoes or a shared
  annotation. No sample-level or propagation accuracy is assumed.
- **Printed precision?** Under rounding to .1 ms per start and .1 µs
  per interval, only 3016 could change flag at the B2 deadline on the
  fixed roster. Either 127 or 128 retained scores still pass five dates.
- **Recorder?** Replacing only 091b with 091a gives 127 retained
  forecasts too, but all six dates pass. The two views share just
  17 full triples on that date. Neither disputed return has a matched
  coda on 091a. [Pressure and clock checks](../../experiments/prefix-overlap/coverage.md)
  explain why it cannot settle the disagreement.

## What this adds and what to check next

The [original tests](../../experiments/shape-risk/tests.py) already
identified rows 2824 and 2889 as individually influential.
[#1436](https://github.com/DenisSergeevitch/whales2human/pull/1436)
separated the added update from the benefit of using P.
Our contribution is to trace two different gains to **one pair of
nearby marks**, put an exact limit on reweighting after screening and
check whether another recorder covers the same event. The geometry of
binary loss is elementary.

[#1503](../current/w03-shared-marks.md) screened two matches in the
first five clicks of close starts on other dates. Here one later mark
can affect two successive decisions. [#1542](pace-bracket.md) gave two
timing forecasts the benefit of hindsight at B's onset. Here the
target is a binary miss at B2 and the bound covers mixtures on every
row. The [#2 audit](../current/annotation-coverage.md) and
[#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)
motivate the separate coverage checks.

**First audio request.** Prioritize the continuous channels for 091b
around 27,440–27,460 s on its recorder clock, with padding. Mix this
with matched controls, the two 100b episodes and row 2889 on 097a.
Hide row labels and scores from two independent raters. Ask whether
2822 click six and 2823 click one have two direct arrivals, an echo,
one shared pulse or unresolved evidence. Report both arrival time and
when the detector could first have made its decision. Only independently
localized new encounters could establish a transferable listener effect.
