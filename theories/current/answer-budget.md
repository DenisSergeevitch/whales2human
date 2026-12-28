# Can a vocal-choice test stop before reading its second block?

T-3793 · [#3793](https://github.com/DenisSergeevitch/whales2human/pull/3793) ·
27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Yes in an ideal experiment, but the answer depends sharply on the order
and the independence of the blocks.** Take 405 answers first and keep
237 in reserve. The smallest possible worst-case chance of needing the
reserve is **46.50%**. With the smaller block first it is **75.23%**.
A common hidden condition in just the 237 answers can make even a full
read fall short. Using the original rules under that condition can also
raise false alarms above 5%. This is a calculation on artificial experiments.
It uses no observed answers.

[First plan](../../experiments/answer-budget/plan.md) ·
[Post hoc challenge](../../experiments/answer-budget/state-plan.md) ·
[Proof, reusable search and independent checks](../../experiments/answer-budget/README.md)

## Why these counts?

The [vocal-choice proposal](https://github.com/DenisSergeevitch/whales2human/issues/2411#issuecomment-8038424574)
asks whether the rhythm of A's coda helps predict which form B will use,
given a return. [T-3315](../failed/choice-information.md) by @astandrik,
with a [release check](../../experiments/choice-information/study.md#which-ends-start-the-wait)
by @abarsegov, counts **642** listed answers in 974 windows. It requires
an earlier same-count comparison in the bout, excludes B active at issue,
takes the first eligible cue and starts looking for new opportunities as
soon as the answering coda ends. One date, 2 March 2015, accounts for
**237**. The other dates supply **405**. We ask what these block sizes
could buy in a new study. Neither the grouping here nor its reverse is a
new split of the recordings.

Suppose the favored binary answer (five clicks versus another count) is
known in advance for each cue. A match has probability 50% by chance
and 55% if one answer in ten is forced to match. For this first question
all answers are independent, the direction and risks are known, every
return is correctly read once and activity supplies no extra evidence.
At the first checkpoint one can declare success, stop without success or
read **all** remaining answers. Require at most 5% false alarms and at
least 80% power. Minimize the larger chance of continuing across the
two laws, allowing even randomized decisions.

| First, then reserve | Open reserve at 50% | Open reserve at 55% | Mean answers at 50% | Mean answers at 55% |
| --- | ---: | ---: | ---: | ---: |
| 405, then 237 | 29.82% | **46.50%** | 475.68 | 515.21 |
| 237, then 405 | 68.70% | **75.23%** | 515.25 | 541.69 |

Each row reaches the error targets exactly. One part of the first rule
stops without success at 207 or fewer matches in 405, declares success
at 224 or more and continues in between. In that part, 343 total matches
win after both blocks. A random draw among [three such rules](../../experiments/answer-budget/README.md#an-attainable-rule)
sets the two error probabilities. The lower bound lets the decision
depend on the whole ordered history. No other rule at that checkpoint can
improve the worst continuation rate under the stated model.

## A mean, a cap and a realized count differ

T-3315's **614** is a necessary cap across all paths under its conditional
11/9 odds limit. At the specific independent risks above the corresponding
minimum is **617**. Stopping early can save work **on average** because
a study can still use all 642 on some paths.

* Under the 11/9 odds limit, even allowing arbitrary stopping and
  history-dependent risks, mean counts must be at least 266.68 under
  the null and 378.96 under the alternative (rounded). Under the known
  50% and 55% risks the floors are 266.98 and 380.65. The
  [derivation](../../experiments/answer-budget/README.md#mean-counts-without-a-hard-cap)
  gives necessary bounds, not guarantees of power.
* A budget of 366 **in expectation under the alternative** fails even
  the broader mean screen. A budget of 405 passes that screen, but
  **405 on every path** allows at most 64.39% power at the known risks.
  A count observed on just one path establishes neither budget.
* Adding the half-second delay after each scored B leaves 602 answers
  under first-eligible scheduling. Even at the known risks, always using
  those 602 would give at most 79.16% power. One cannot assume a detector
  recognizes an end immediately.

## A single date can undo the calculation

**Post hoc, synthetic.** Keep the same 405 independent answers. Imagine
one fair, unmeasured condition on the other 237 shifts the chance of a
match up or down by **two percentage points**, equally under either law.
The marginal risks remain 50% and 55%. Within that block the null
correlation between answers is only 0.0016. Even the best test knowing
this model and using **all** 642 answers has power **77.66%**. If told
which condition applied, it can reach **81.43%**. Independently redrawing
the condition for every answer restores 81.39%.

| Shared shift either way | Best power, condition hidden | Best power, condition observed |
| --- | ---: | ---: |
| 0 points | 81.39% | 81.39% |
| 1 point | 80.30% | 81.42% |
| 2 points | 77.66% | 81.43% |
| 3 points | 75.03% | 81.45% |
| 5 points | 73.82% | 81.53% |

### What if we keep the original stopping rules?

The table above gives the best power **after calibrating to the new
model** at 5% false alarms. In a [post hoc review](https://github.com/DenisSergeevitch/whales2human/pull/3793#issuecomment-8123069425),
@crimeacs asked what the original rules would do if the shift went
unrecognized. Our [recalculation](../../experiments/answer-budget/README.md#keeping-the-original-rules)
keeps both thresholds and mixing probabilities fixed. Each entry gives
**false alarms / power**. The shared condition always affects the 237
answers, whichever block comes first.

| Shared shift either way | 405 first | 237 first | Always read all 642 |
| --- | ---: | ---: | ---: |
| 0 points | 5.00% / 80.00% | 5.00% / 80.00% | 5.00% / 81.39% |
| 1 point | 5.24% / 79.70% | 5.45% / 79.50% | 5.30% / 80.97% |
| 2 points | 5.92% / 78.86% | 6.82% / 78.04% | 6.18% / 79.75% |
| 3 points | 7.00% / 77.62% | 9.16% / 75.69% | 7.64% / 77.82% |
| 5 points | 9.89% / 74.74% | 16.80% / 69.02% | 12.17% / 72.42% |

At two points the frozen full-read rule reaches 79.75% power only by
allowing 6.18% false alarms. The 77.66% limit applies at 5%. Reading
405 first gives fewer false alarms than reading 237 first in these
shifted examples. Both orders miss the limit.

This example changes conditional odds. It is separate from the 11/9
bound. Neither the shift nor the power is an estimate for Dominica.
A measured state may not reveal the sign perfectly.

## What remains open?

The counts come only from [published summaries](../../experiments/choice-information/expected.json)
of Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and
Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings), on spent
Dominica Sperm Whale Project dates. The [plan](../../experiments/answer-budget/plan.md)
lists all dates. S01 and other views add no independent evidence.
A local role flag is not a caller identification. The times do not prove
arrival at a recipient, and a missing annotation cannot establish silence.

On development data estimate how much of match probability is shared
within a date after conditioning on the receiver's own history and group
activity. Check detection and recognition delays, caller assignment and
coverage. Before spending a new encounter, test the full frozen design
with dependence and the largest block removed. Keep fresh material sealed
under the [family procedure](../../tools/listener-family.md). See
[coda choice](coda-choice-summary.md) and [power](chance-summary.md).
