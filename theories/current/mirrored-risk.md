# T-3792 · The earlier onset wins even when the sequence runs both ways

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#3792](https://github.com/DenisSergeevitch/whales2human/pull/3792)
· [Joining guide](joining-summary.md) · [Plan](../../experiments/mirrored-risk/plan.md)
· [Replay and checks](../../experiments/mirrored-risk/README.md)

**Compare a recording with a copy running backwards.** At each
start by the whale carrying a recorder, an earlier start by another
voice in one copy is a later start in the other. Give the two copies
equal weight. The two counts agree exactly. Yet the estimated advantage
of an earlier start is **1.54 to 1**. The moments used for comparison
give the later cue more chances.

## What this tests

[T-737](wearer-join.md) by @Takexito found that a wearer often
starts a coda, a short series of clicks, soon after another voice
starts one. [T-865](lead-placebo.md) by @YevgeniyMovsesov asked
whether the order matters. A later start cannot have been heard
yet. Its [plan](../../experiments/lead-placebo-plan.md) predicted
similar strengths if the two streams simply bunch together.
The earlier cue won on the 2014–16 tags under its rule. That study
also reported a strong association with the later cue, possible
masking and an inconclusive test in 2018. It did not establish cause.

I recovered its 959 starts, 262 and 272 exposed, hazard ratios
2.989 and 1.909, ratio **1.566**. This check concerns the inference
from a larger ratio to a preference for that time order. It leaves
the original fit and frozen verdict intact.

[Changing comparisons](onset-direction.md), [bounds on comparison windows](lead-window-bounds.md),
[a source and boundary audit](../../experiments/wearer-onset-direction/README.md)
and [range checks](lead-placebo-interval.md) already qualified that
inference. [#2369](https://github.com/DenisSergeevitch/whales2human/pull/2369)
by @tot1342 tried time reversal on other scores. Here the comparison
rule stays fixed and we force *exact balance at the observed starts*.

## One sequence, two clocks

Negate every onset time on each tag. Keep its role and click
intervals. This reverses the marked starts, not the waveform.
Rebuild all intervals from scratch. At a wearer start, measure
elapsed time since its previous coda **ended**. Compare with each
other interval on that tag still under observation at that elapsed
time, including intervals without a recorded next start. Each
comparison has its own clock. Nothing requires the moments in a
comparison set to be time reversals of those in the opposite copy.

We scored only starts eligible on **both** clocks, with all
their original alternatives. The two flags describe another voice
starting strictly within a second before or after. Excluding
endpoints changes four earlier flags at tied starts, zero later.
Both flags can be present. Fit the two coefficients together,
half weight per orientation, same penalty as T-865.

| 842 starts on 13 dates | Earlier / later at starts | Earlier / later expected¹ | Ratio |
|---|---:|---:|---:|
| Forward | 239 / 249 | 121.90 / 179.04 | 1.508 |
| Backward | 249 / 239 | 132.63 / 187.29 | 1.576 |
| Pooled | 244 / 244 | 127.27 / 183.17 | **1.539** |

¹ Sum of proportions within comparison sets, counting each observed
start in its own set. The ratio comes from a conditional model,
not division of these columns.

The [planned test](../../experiments/mirrored-risk/plan.md) passed.
The pooled ratio exceeded √1.57, half the earlier log advantage.
Removing each date in turn gave 1.508–1.578, including 1.525 without
2 March 2015 (348 starts). We required at least 100 starts on six
dates. Restoring the other four T-865 variables gave **1.553**.
These changes to events, windows and model preclude subtracting
1.539 from the original result to estimate any fraction due to sound.

**Where the difference enters.** Constrain both coefficients to
equal b and fit b. At b = 0.8243, weighting each alternative by
exp(b × number of flags) gives expected totals 202.40 and 283.95.
Each derivative of the penalized log likelihood is observed minus
expected minus its coefficient. The observations and penalties
cancel in the difference. The remaining **+81.55** favors earlier
entirely through the denominators. Since the penalized objective is
strictly concave and the derivative along the equality line is zero,
the optimum must favor earlier. Pair every whole comparison set
with its exact column swap, sharing its weight, and the ratio is 1.

## A counterexample by hand

Two streams follow a timetable. Neither listens. B starts at 0, 3,
6.6 and 9.6 seconds, A at 2.75, 3.25, 6.35 and 6.85. Each coda lasts
0.2 s. Reflecting around 4.8 s returns the same starts in each stream.

At B's start at 3 s, elapsed time is 2.8 s. At the same elapsed
time on each clock, here are **all** possibilities.

| Clock starts at B end | Compare at | Earlier | Later |
|---:|---:|---:|---:|
| 0.2 | 3.0 (observed) | 1 | 1 |
| 3.2 | 6.0 | 0 | 1 |
| 6.8 | 9.6 | 0 | 0 |

The other paired event at 6.6 s has no alternative at elapsed time
3.4 s. In reverse the roles of the two events exchange. At 6.0 both
nearby A starts are still to come. With coefficients x and y the
penalized log likelihood up to a constant is

`x + y − log(1 + exp(y) + exp(x+y)) − (x²+y²)/2`.

Swapping x and y improves it whenever x < y. At equality increasing
x and decreasing y improves it too. The fitted ratio is **1.334**.
Delay the last two starts in each stream by a second and the lone
later flag disappears. Ratio **1**.

**Post hoc stress test.** [Seven varied timetables](../../experiments/mirrored-risk/stress-plan.md)
exercise T-865's full rule with its actual program. All 147 events
enter, including last starts. Earlier and later counts are 98 each,
against 81.67 and 114.33 expected. All seven favor earlier.
The rule says *directional* both ways and *symmetric* after the
delay. The [extreme ratio](../../experiments/mirrored-risk/stress.txt)
of 72.93 reflects repeatedly presenting a later-only alternative
that never wins. The artificial dates exercise the decision gates.
They cannot estimate a false alarm rate or the effect on real tags.

## What to use next

For an **offline direction check**, record each log ratio on the
same starts and report half their difference and half their sum.
Reversing the input flips the first and preserves the second.
Back on the ratio scale these are **0.978** and **1.541**.
The first ranges from 0.816 to 1.101 across date deletions. This
is a sensitivity range. Even genuine reciprocal responses could
give a value near one. Missing annotations and asymmetric behavior
could move it away from one without a response.

For a **forecast**, use only past detections available by the
decision time. On continuously recorded new encounters, mark
two callers independently. Freeze a regular clock and compare
forecasts of the next 200 ms with and without the earlier detection,
over both whales' recent starts, pace, motion and shared conditions.
Test on whole unseen dates. A gain at or below zero would fail
that forecast. Neither a future flag nor pairing on future eligibility
belongs in it.

[Data and exclusions](../../experiments/mirrored-risk/README.md)
· [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
Whale Project field recordings, retagged by Assayag, Gero, Paradise
and Diamant. All dates reused. The exercise cannot establish
attachment, distinct callers, hearing, silence or its cause.
