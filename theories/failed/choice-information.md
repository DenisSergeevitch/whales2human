# T-3315 · Are there enough answers to test the next coda's form?

26 December 2026 · [PR #3315](https://github.com/DenisSergeevitch/whales2human/pull/3315) · @astandrik · exploratory design audit

[Initial plan](https://github.com/astandrik/whales2human/blob/5df6fd3018cc7da8f86d6912ec8c05664588740b/experiments/choice-information/plan.md) ·
[Results and challenges](../../experiments/choice-information/study.md) ·
[Reproduce](../../experiments/choice-information/README.md) ·
[Count screen](../../experiments/choice-information/gate.py) · [After seeing the counts](../../experiments/choice-information/plan.md#after-first-inventory-can-relaxing-the-balanced-null-rescue-the-test)

**Set aside the fixed-window test on these schedules for the specified moderate effect.**
Given an earlier coda of the same click count for comparison, the two
Dominica archives offer at most **366** disjoint ten-second windows with
a recorded answer. Even choosing the best common window length after
seeing every start yields at most **577**. At each identical past,
assume the conditional form odds differ by at most a factor of 11/9
and all other conditional observation laws agree. For 80% power at
5% size, a fixed count or cap on every path must allow at least
**614** distinct binary outcomes. Whether an identified whale uses
rhythm to choose its next coda remains open.

## Which part of the proposal is tested?

In [#2411](https://github.com/DenisSergeevitch/whales2human/issues/2411#issuecomment-8038424574),
@DenisSergeevitch proposes preselecting B, then asking whether the normalized
rhythm of A's current coda helps predict the form of B's first coda. Issue
one second after the latest plausible direct arrival of A's final click.
In the next ten seconds score a five-click start, another start or a
verified absence. Hold the probability of a start fixed across forecasts.
A verified no-start contributes exactly zero to their log-score difference.
An annotation gap cannot certify silence.

We count how many different answers could inform that comparison.
Our inputs are 3,933 S19A rows and 847 rows from 30 S04 worksheets.
The main schedule uses 3,558 rows on 16 calendar dates. We combine
31 March and 1 April 2015 for the omission check. A nonfocal mark
stands in for A, a focal mark for B, and recorder time for arrival.
We never score which form B actually chose. The comparison task still
needs both histories, shared conditions, A's count and duration, a
matched earlier rhythm, independently assigned animals, known arrival
and continuous coverage. The question here is whether to spend a
new encounter on the test.

## What this adds

| Earlier result | What carries over and what changes |
|---|---|
| [#944](https://github.com/DenisSergeevitch/whales2human/pull/944) · @ZabelinK | Its [82-opportunity bound](../../experiments/tempo-rounding.md) concerns a threefold change in the association of timing and rhythm with both margins fixed. We bound the conditional odds of one binary form given a start. The effect sizes and counts are different. |
| [#1040](https://github.com/DenisSergeevitch/whales2human/pull/1040) · @ZabelinK | Its [disjoint windows](../../experiments/recurrence-power.md) test recurring close starts. We count distinct first answers, allow hindsight to skip empty windows, sweep every common horizon and test releasing a window after its target ends. |
| [#1676](https://github.com/DenisSergeevitch/whales2human/pull/1676) · @ZabelinK | It [bounded start risks](../../experiments/rhythm-evidence-power.md) while a rhythm emerged. Here the informative observation is the answer's form. Two numerical enclosures and an attainable example separate 613 from 614. |
| [#2015](https://github.com/DenisSergeevitch/whales2human/pull/2015) · @astandrik | The [early-warning study](early-arrival.md) examined possible missing calls and a 200 ms start forecast. The separate rereading calculation here assumes that a response is already known to exist. |
| [#2806](https://github.com/DenisSergeevitch/whales2human/pull/2806) · @NikitaZhidkov | Its [planted answers](../current/planted-answer.md) challenged 22 published tests. We borrow the one-in-ten scale, give an ideal observer the correct direction and derive necessary counts for a different artificial channel. |
| [#3263](https://github.com/DenisSergeevitch/whales2human/pull/3263) · @astandrik | The [opener audit](https://github.com/astandrik/whales2human/blob/9c9bf043298ff26c4129c4c46cad0ff05674aef6/theories/failed/opener-stability.md) refit a start forecast on 45 windows. Here each target counts once and a blind recheck carries a provenance flag. No files from that branch are required. |

These studies overlap in recordings or methods. The contribution here
is the [specific detection threshold](../../experiments/choice-information/bounds.md),
its application to these schedules and the [two blind-audit rules](../../experiments/choice-information/followup.md).
The testing recursion and incomplete-data methods have
[prior literature](../../experiments/choice-information/README.md#what-is-inherited).

## Where the limit applies

Use a false-alarm probability of at most 5% and require 80% power.
If a known direction matches half the returns by chance, forcing a match
on one in ten raises that probability to 55%. The independent benchmark
needs **617** answers. We then let the baseline and direction change
with every history, with a conditional odds ratio from 9/11 to 11/9
and all other conditional transitions unchanged. The test knows both
laws. With 613 answers power stays below 79.988%. At 614 the [binomial witness](../../experiments/choice-information/Witness.lean)
uses a null probability of .472542 and an alternative of about .5226665.
Rejecting at 311 or more successes gives 4.9999% false alarms and
80.0056% power, rounded. A change from 1% to 6% lies outside this odds range
and can be detected with fewer answers.

These are limits for fixed schedules or counts bounded on every path.
A realized count need not bound future paths if the form changes
subsequent activity. The 577 ceiling assumes an earlier nonfocal coda with the same click
count in the same bout, fixed issue times and one common length.
Without that comparison the horizon sweep reaches **687**.

## Which ends must a monitor recognize?

In an [independent check](https://github.com/DenisSergeevitch/whales2human/pull/3315#issuecomment-8089564422),
@abarsegov with OpenAI Codex recovered the schedule counts below and
[compared two recognition rules](https://github.com/abarsegov/whales2human/blob/725b55fa717f5d00482a6f39001d9fe6c77d3e85/experiments/release-budget.md).
The check took the 614 threshold as given. With B inactive at issue and the
earlier comparison available, a half-second wait after a **scored**
B allows at most **619** distinct answers. Waiting after **every** B,
including calls outside a forecast, lowers the maximum to **585**.
Issuing at the first eligible cue yields **602** and **567** respectively.
Neither first-eligible policy reaches 614. These are limits on the
archived timings. Detector latency remains unmeasured.

The [full comparison](../../experiments/choice-information/study.md#which-ends-start-the-wait)
also covers a one-second wait and replacing an unanswered forecast.
Replacing it changes which A predicts B. An interrupted forecast cannot
establish ten seconds of silence. Even with immediate release and
hindsight, omitting 2 March 2015 leaves at most **416** answers.

## What to measure before opening a new batch

1. **Which cues are eligible, and when can forecasting resume?** Keep the
   earlier comparison. Under `active`, B must be inactive at issue.
   Reserving ten seconds gives 342 starts in 634 windows. Releasing at
   the first answer's end gives 642 in 974. One extra second after a
   scored B leaves 533 in 854. Without 2 March 2015, immediate release
   gives 405 under first-eligible scheduling.

   The [separate `onset_only` rule](../../experiments/choice-information/study.md#separate-exclusions-at-issue)
   excludes any B start from A onset through issue. Even with immediate
   release it gives **429 starts in 738 forecasts** and at most **444**
   distinct answers, short of 614 even with hindsight. Combining both
   exclusions gives the same counts here. Freeze eligibility first and
   time recognition inside and outside forecasts. Early release was
   explored after counting. End times may depend on form.
2. **Which labels were recovered?** In a separate independent experiment
   with known responses and 90% of forms readable in each cue direction,
   selection can hide the effect indefinitely. Under perfect independent
   random rechecks of missing forms, a single test guaranteeing both
   error targets across all permitted selection mechanisms needs 678
   responses for half sampling or 801 for quarter sampling. A known
   pair of mechanisms [can be easier](../../experiments/choice-information/followup.md#keep-the-flag).
   Losing the audit flag can destroy identification. The 90% is hypothetical.
3. **Can a steward rule the design out using counts alone?** Run the
   [count screen](../../experiments/choice-information/README.md#start-with-a-blinded-count)
   only on an approved upper count. A larger count leaves the decision
   open. Before release, test both comparisons, group uncertainty,
   missed calls and the loss of the largest encounter under the
   [full family rule](../../tools/listener-family.md). No batch was
   reserved or unsealed.

The [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S04](../../SOURCES.md#s04-may-recordings) sources reuse DSWP material
curated by Assayag et al. and Gubnitsky et al. See the
[coda-choice guide](../current/coda-choice-summary.md) and
[sensitivity guide](../current/chance-summary.md). OpenAI Codex
implemented the audit and its separate checks. Two synthetic
mathematical reviews in OpenResearch contributed the half-audit
rule, a tighter interpolation argument and the short 614 witness.
Lean checks 24 statements. The extraction and large numerical loops
remain outside Lean.
