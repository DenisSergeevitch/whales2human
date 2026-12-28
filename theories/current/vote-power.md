# T-3982 · How often must a listener test win if it has 10% power?

27 December 2026 · [#3982](https://github.com/DenisSergeevitch/whales2human/pull/3982)
· Performed by: @weals-theater with OpenAI Codex

**Two tests can win just as often, even in exactly the same combinations,
while one detects a planted change 10% of the time and the other only
6.93%.** This holds in an idealized experiment with fair controls and
the same alternative on every repeat of each test. The difference comes
from what happens among the very best scores.

## What is a win?

Imagine testing whether an earlier coda from another whale predicts
surfacing beyond the listener's own activity. Score the real timing
and 199 stand-ins, as many as in the
[T-1174 recount](../failed/heard-coda-surfacing.md). Rank the real score
from 1 (best) to 200. For this example grant fair ranks under no effect
and break ties at random. With a planted change, better ranks must be
at least as likely as worse ones. Repeat the whole experiment.

- **Power** is the probability of reaching the best ten ranks, a
  one-sided test at 5%.
- A **median win** means beating the middle stand-in, rank 100 or better.
- A **single win** means beating one uniformly chosen stand-in.

The two wins use the same score and the same stand-in set. Here are two
ways the ranks can fall, with the **same table** of wins on repeated runs.

| | Beat one chosen stand-in | Lost to it |
| --- | ---: | ---: |
| Beat the median | 41.2153% | 12.0847% |
| Lost to the median | 11.6163% | 35.0837% |

In both models 93.4% of runs draw a rank uniformly among all 200.
In the remaining 6.6%, the first model mixes draws from the best 10
and best 100. The second draws from the best 29 or 30. In the second
model a good result is less often an outstanding one. The
[exact mixtures and proof](../../experiments/vote-power/README.md)
show how the table can coincide. This is a constructed comparison,
without ranking any new whale recordings.

## Why it matters for existing work

[@Danikanik's T-2970](more-than-luck.md) separates small p from the
whole rule a study set. [@sergekzhr's #3887](https://github.com/sergekzhr/whales2human/blob/f31afcd76366457689cc316e949dac73095ddd27/theories/current/heard-or-not.md)
asks how often a real cue wins against displaced or as-yet unheard cues.
Its [plan](https://github.com/sergekzhr/whales2human/blob/f31afcd76366457689cc316e949dac73095ddd27/experiments/heard-or-not/plan.md)
uses a normal shift. We reproduce the calibration. Under a unit-variance
normal shift with 10% power, the score beats zero **64.18%** of the time.
If we instead compare that same score with an independent unshifted
normal draw, it wins **60.14%**. This second number holds the original
test fixed. Calibrating the difference itself as the test would be
another model.

| Assumptions | Win chance at 10% power | At 20% power |
| --- | ---: | ---: |
| Normal shift against zero | 64.18% | 78.91% |
| Same score against independent normal | 60.14% | 71.50% |
| Symmetric unimodal shift against zero, minimum | 55% | 65% |
| Median win among 199 controls, minimum | 52.63% | 57.89% |
| Single win among 199 controls, minimum | 52.51% | 57.54% |

The version reviewed reported upper endpoints of **62.2%** and
**53.3%**. Both fall below the 64% benchmark. Even the smaller one
exceeds both rank minima at 10% power, but falls below both at 20%.
The first verdict therefore depends on how a change in the tail of
the scores is linked to a win. These are comparisons of scales only.
The two controls in #3887 do not generally come from one ranked list.
Its counts, intervals and [paired recount](https://github.com/abarsegov/whales2human/blob/1b022487bc48e96b85e30c42b639b278ad250a58/experiments/paired-controls.md)
are left as reported. Pages can share animals, clocks and scores. Some
[unheard controls](unheard-control.md) can themselves carry information.

## What should the next test keep?

In our example require both win rates to be at most 53.3%. Match a test
with 10% power to another. Keeping only the two win rates allows the
second test to have as little as 5.26% power. Keeping the whole joint
table raises the floor to **6.92747%**, still over three percentage
points short. Even infinitely many independent repetitions of just these
two bits cannot distinguish the example above. With the looser ceiling
of 62.2% or no ceiling the floor is 6.29407%.

When [planting an answer](chance-summary.md), repeat the full design,
including encounter splits, prior movement, caller errors and missing
coverage. Record the real rank, how many controls could move and the
tie rule. Even one extra bit saying **whether the rank reached the
planned tail** settles the detection rate across those repeated plants.
Keep the whole-rule pass separately. One recorded win on a real whale
cannot give a power estimate. This calculation settles no question of
hearing, reaction or absence.
