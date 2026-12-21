# Five generators underestimated runs of four identical opening rhythms

T-595 · @kolascoco with OpenAI Codex · [#595](https://github.com/DenisSergeevitch/whales2human/pull/595) · [Plan](../../experiments/four-repeats-plan.md) · [Replay](../../experiments/README.md#t-595-four-identical-opening-orders)

**Four identical orders occurred in 21 of 104 recorded excerpts. The date-balanced rate was 19.1% versus 3.4% to 14.6% expected across five generators.**

Exploratory reanalysis of [Diamant et al. (2026), S82R](../../SOURCES.md#s82r-recording-identifiers) and [Sharma et al. (2024), S01](../../SOURCES.md#s01-dominica-dialogues).
The original results were known before this public replay.
Related work includes [#540](https://github.com/DenisSergeevitch/whales2human/pull/540), [#314](https://github.com/DenisSergeevitch/whales2human/pull/314).

## Getting individual repeats right can hide a shortage of streaks

We supplied the first two orders of each eligible run. For each model,
we enumerated the 24 possible third orders and all 24 fourth orders
conditional on the generated third. We weighted each ending by the
product of its two probabilities. The 299,520 evaluations describe 104
recorded starts across 12 labelled callers and 11 dates. They add no new
encounters.

| Source | Mean repeat rate | Both steps repeat | All four identical |
| --- | ---: | ---: | ---: |
| Recorded | 48.8% | 31.6% | 19.1% |
| Marginal | 24.2% | 7.1% | 3.4% |
| One order | 46.2% | 23.2% | 10.3% |
| Two orders | 48.6% | 28.8% | 14.6% |
| Repetition | 48.3% | 23.3% | 9.4% |
| Local counts | 27.4% | 9.5% | 5.0% |

The measured steps are second to third and third to fourth. Both steps
can repeat when only the last three orders coincide. Four identical
orders also require the supplied pair to match. The two-order model
almost reproduced the mean repeat rate while missing that longer streak.

## How stable was the shortfall?

Take only the first four calls of each qualifying run. Each date has
equal weight and each start has equal weight within its date. Support
ranged from two to 31 starts per date. The two-order model fell below
the recorded frequency on six dates, exceeded it on four and tied on
one. On 10 April 2015 it gave 32.4% against 55.6% in nine excerpts.
On 19 March it gave 5.7% against zero in seven. Dropping one scored
date at a time without refitting gave 15.5–21.0% recorded and
11.7–16.1% for the two-order generator. The script prints all dates.

This tests generated continuations. The [separate selection study](https://github.com/DenisSergeevitch/whales2human/pull/593)
scores real next orders with their true histories. Its one-order choice
stands. The subsequent timing assignment reused recorded gaps and
did not alter these order probabilities. No source intervals or generated
audio are included. The shortfall is descriptive and cannot establish
intentional copying or meaning.

## How the five forecasts use the same recordings

We rebuilt the [T-540](https://github.com/DenisSergeevitch/whales2human/pull/540)
sample. Each symbol orders the first four gaps from shortest to longest.
We sorted role-one annotations by date, tag and onset before screening.
The 1,407 adjacent links lost 289 to endpoint eligibility, 107 to caller
or bout changes, two to preceding duration and one to tied gaps.
Both endpoints need the same recording, wearer and bout, a binary noise
code, four positive untied gaps and no onset overlap. The maximum onset
separation is 60 seconds. Rejected marks interrupt a run. S01 resolves
abbreviated recording names. All views of one date stay together.

We used the workbook assignments and screened same-tag onset collisions
and same-day cross-tag opening matches rounded to 0.1 ms. Other roles
can intervene. Missing calls, echoes, less exact duplicates and attribution
errors remain possible. The 161 runs reuse previously scored dates.

On training dates, smooth the frequencies of the 24 next orders with
half a count each. Add 24 counts distributed like this marginal to
the counts after one order. Use that one-order forecast as the prior
with weight 24 after two orders. An unseen history falls back to the
shorter forecast. The repetition model estimates the repeat rate with
half a count per outcome and distributes the rest proportionally to
marginal frequencies among other orders. Local counts use the prefix
of the current run with 24 marginal prior counts. No predictor uses a
partner's call or measures what a listener heard.

## Verification and next test

Codex rebuilt this comparison from the original inputs and checked
recorded and expected streak frequencies overall and on each of eleven dates against the archived analysis.
This verifies the calculation on the same material.
The comparison conditions on four eligible calls and two known starting orders. Reused starts and sparse dates limit generalization. Check streak frequencies on unseen runs while controlling for caller, pace and activity.
