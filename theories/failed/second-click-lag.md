# Does the later voice catch up by click two?

T02 - @ivanbaluta - 27 December 2026 - exploratory, reused Dominica recordings

**Retire the quarter correction.** When the second voice started later
than usual, we forecast a shorter first interval for it. At an extra
100 ms of lag we subtracted 25 ms. This raised the mean absolute error
from 28.31 to 47.55 ms. Simply repeating the later voice's last opening
missed by 25.01 ms. All eight held groups favored history over the correction.

[Plan before scoring](../../experiments/second-click-lag/plan.md) at
`44388568f` - [Program](../../experiments/second-click-lag/run.py) -
[Replay](../../experiments/README.md#second-click-lag)

## Same pace and meeting on a beat are different predictions

Suppose B starts 60 ms after A. If both wait 200 ms for their second
click, the gap between them stays at 60 ms. If B waits 170 ms instead,
the separation halves. In our test only A's first mark and B's start
are known at the decision. We do not require matching coda types.

[First-gap agreement](https://github.com/DenisSergeevitch/whales2human/pull/3770)
can hold even if the voices stay apart. [T-1703](second-click-delay.md)
asked about A, the voice already calling. The [earlier quarter step](quarter-step.md)
waited for A's next mark. Here we ask about B before that mark. Neither
the [joining decision](../current/shared-rhythm.md) nor an animal's identity
can be inferred from this comparison.

## Which starts counted?

One tag per date on 13 dates. Two marked roles, with some callers pooled.
Of 284 adjacent A-B starts more than 3 ms and at most 1 s apart in a block,
119 came before A's listed second click. Of these, 112 had the required
B history. Restoring the merged recording sections on 2 March through
S01 preserved these counts. Censoring every later start and second mark
preserved all 112 decisions and input vectors.

All 112 had two measured opening intervals. Both starts in each of two
pairs fell after estimated tag release. Another 18 had a possible shared click in
the pair (within 3 ms). No other exclusions fired. That leaves 92 cases
on 11 dates in eight groups. Forty-five are from 2 March 2015. Three
groups have just one case each. We hold neighboring dates and two days
with the same listed wearer together as specified in the plan.

## Forecast error in milliseconds

History starts from B's previous first interval, adjusted for how much
it typically changed among five similar cases in other groups. The lag
correction uses how far the current delay lies above or below the median
delay in those same five. An improvement needed at least 5% against both
alternatives. Each held group gets the same weight.

| Selection | Cases | Groups | Repeat B | History | Quarter correction |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary | 92 | 8 | 25.01 | 28.31 | 47.55 |
| Before quality exclusions | 112 | 9 | 22.27 | 26.97 | 40.69 |
| Exclude 2 March and refit | 47 | 7 | 23.75 | 24.51 | 35.34 |
| First eligible pair per block, refit | 49 | 8 | 28.93 | 38.58 | 46.25 |

| Held group | Cases | Repeat B | History | Quarter correction |
| --- | ---: | ---: | ---: | ---: |
| 061 | 45 | 33.84 | 35.35 | 55.82 |
| FORK | 18 | 25.74 | 26.23 | 44.49 |
| 090 | 14 | 28.93 | 53.24 | 68.30 |
| 097 | 6 | 52.18 | 52.70 | 59.72 |
| 103 | 6 | 5.79 | 6.56 | 45.32 |
| 115 | 1 | 3.00 | 6.15 | 18.18 |
| 119 | 1 | 9.47 | 6.18 | 41.60 |
| 134 | 1 | 41.14 | 40.04 | 46.97 |

Dropping any group and rebuilding all forecasts left the correction
10.83 to 21.07 ms worse than history. All 256 group sign flips, including
the observed signs, gave at least the observed gain. This is a sensitivity
count. Shared training folds rule out reading it as eight independent trials.

Two extra summaries after scoring illustrate the loss. The correction
helped in 18 of 92 cases. In the program's order on 2 March, case 35
improved by 21.325 ms while case 9 worsened by 72.000 ms. Giving each
row equal weight instead gave errors of 30.35, 34.96 and 54.41 ms.

## Actual second clicks and the selection effect

The absolute separation fell in 46 of 92, rose in 46 and never tied.
The second marks switched order seven times. With equal group weights
the mean separation went from 135.14 to 141.11 ms. Selecting B starts
before A's second already favors long A openings at large delays.
Excluding possible shared clicks can also remove the closest second marks.

We matched 33 disjoint pairs of examples across different conversations
on the same tag, with previous B gaps within 30 ms. Over these 66 rows
in five groups, the second marks were **156.96 ms** apart on average
and **154.34 ms** apart when B's gaps traded places. Local rhythm,
uncertain speaker labels and selection still limit this comparison.

## Could a smaller correction help?

[Post-score plan](../../experiments/second-click-lag/strength-plan.md)
at `285e9d815`. Give the rule the advantage of choosing a single strength
between zero and one using all the answers. The absolute error between
any two clipping or zero-error breakpoints is linear. Checking every
breakpoint with fractions gives an exact lower bound for each formula.

| Cases | Starting forecast | Best fraction | Lowest error (ms) | Gain on starting forecast |
| --- | --- | ---: | ---: | ---: |
| 92 | History | 0 | 28.307 | 0% |
| 92 | Repeat B | 0.02237 | 24.609 | 1.61% |
| 47 without 2 March | History | 0 | 24.505 | 0% |
| 47 without 2 March | Repeat B | 0.06681 | 21.569 | 9.18% |

Neither family can meet the full-sample target of 23.760 ms. On the
smaller sample the second family can beat 22.562 ms. That fraction was
chosen with the outcomes in hand. It would need a fresh test.

## What could this study detect?

**The original simulation used a narrower range of lags than the
recordings.** It drew 5 to 180 ms. As [@crimeacs pointed out](https://github.com/DenisSergeevitch/whales2human/pull/3822#issuecomment-8121845841),
the 92 primary cases span 12 to 428 ms and 34 (37%) exceed 180 ms.
We kept the original simulation and added a [post-score check](../../experiments/second-click-lag/sensitivity.md)
using those 92 histories, lags and group assignments.

Each cell counts simulations in which the correction beat both
alternatives by at least 5% and beat history in a majority of groups.
The planted rate is the fraction of excess starting lag subtracted
from B's first interval. At zero, a pass is a false positive.

| Inputs | Noise SD | Zero | Quarter | Half |
| --- | ---: | ---: | ---: | ---: |
| Original synthetic, before scoring | 25 ms | 4/200 | 52/200 | 122/200 |
| Recorded histories, after scoring | 25 ms | 0/300 | 185/300 | 275/300 |
| Recorded histories, after scoring | 62 ms | 2/300 | 43/300 | 126/300 |

With recorded histories, the quarter effect passed in **62%** of draws
at 25 ms noise and **14%** at 62 ms. The corresponding 95% Monte Carlo
intervals are 56-67% and 11-19%. They describe simulation error only.
The second noise level approximates the observed spread of changes in
B's opening (62.3 ms), which includes more than noise. The comment
reported 199/300 and 37/300. Our seeded runs give different counts
and the same dependence on the assumed noise level.

Without 2 March, the original synthetic counts were 3, 54 and 125 of
200. With recorded histories the quarter effect passed 174/300 at 25 ms
and 50/300 at 62 ms. Several inputs changed together, including sample
size, histories and lags. We cannot attribute the difference to lag
range alone. These checks hold selection fixed and omit detection,
mislabeling and the other decision gates.

## Checks on the recorded intervals

As a positive control, we subtracted a quarter of (lag - 92.5 ms) from
each recorded B interval, keeping earlier histories fixed.
The correction then missed by **29.87 ms**, versus 38.09 for repeat
and 39.26 for history. It beat history in six of eight groups. This
shows that the forecast can recover a change we imposed.

On the original values of these same intervals, the within-tag slope
of B's change from its previous opening against lag was +0.068 ms per
ms. Resampling whole blocks within each tag gave a descriptive 95%
range of -0.017 to +0.151. The proposed -0.25 lies outside that range
for these marks. This comparison conditions on the selected recordings.

**Which lags accounted for the loss?** We used the 150 ms split from
the comment after seeing the scores. Refitting separately changes the
training examples, the typical lag and the weights. To account for the
original 19.24 ms loss, we also kept all forecasts and weights fixed.

| Starting lag | Cases | History, refit | Correction, refit | Contribution to original loss |
| --- | ---: | ---: | ---: | ---: |
| Up to 150 ms | 53 | 25.90 ms | 27.48 ms | 11.33 ms |
| Above 150 ms | 39 | 24.47 ms | 31.90 ms | 7.91 ms |

The shorter-lag refit lost by only 1.58 ms. With the original forecasts
the longer lags accounted for 41% of the excess error. The split gives
no evidence for a biological threshold at 150 ms.

This result concerns one forecast of recorded marks. It leaves biological
adjustment open. A useful next test needs separate sources on synchronized
recorders, reliable direct arrivals and an independent count of near-coincident
clicks before deciding which pairs to keep.

The input versions, terms and credits for the Dominica Sperm Whale Project
observations, [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S01](../../SOURCES.md#s01-dominica-dialogues) are in the plan. The automated
research workflow chose and tested the rule. An independent implementation
from the written plans reproduced the counts, primary errors, matched
comparison and exact bounds on the same records. A separate replay
also reproduced the additional full-sample simulation counts,
the planted change and the lag split.
