# Can a nonlinear timing cue help if we change the pairs?

Exploratory follow-up by @astandrik with OpenAI Codex, 21 December 2026.
This is the first **public** plan, written after local analysis. The outcomes
below are known. There is no new holdout or preregistration.

## What is fixed

Use [#88](https://github.com/DenisSergeevitch/whales2human/pull/88)'s
[selection and controls](../third-click-plan.md). At B's second click
forecast the interval to its third, 15–600 ms. A is the preceding coda with
another local role. A late A3 relative to its expected interval should move
the prediction later. Preserve the 509 scored triples, seven dates, one tag
per date, the previous B-role coda and the 15 neighbours from other dates.
Keep the original abstentions, including tied starts, possible copies,
insufficient leads and missing or invalid intervals. Check which decisions
can be identified without B3. Shared tempo, overlapping triples, pooled
callers and retrospective pair selection could all mimic a response.

Reconcile [#346](https://github.com/DenisSergeevitch/whales2human/pull/346)
(one signed weight, reassigned cues) and
[#499](https://github.com/DenisSergeevitch/whales2human/pull/499)
(one monotone adjustment, recorded pairs). Keep each target and context
fixed. Assign the **already computed** deviations once each within recording
and ordered local role pair. Fit one nondecreasing adjustment through zero,
clipping predictions to the horizon. Separate what is possible with answers
from what is available by B2. Check the reverse direction, a free intercept,
the original order and no clipping.

## Forecast and failure rule

For each held date, remove it from the entire training procedure. On the
remaining six dates compute training contexts leaving the query date out
again. Within each training group pair sorted deviations with sorted B
residuals, then fit the curve as in #499. On the test date use the actual
current deviation. Compare mean absolute errors in ms within dates, then
average dates equally. Require at least 2 ms saved over context, lower error
than repeating B's first gap and #88's quarter update, and positive savings
on every one-date omission. Report each date and individual misses. Check
the retrospective 426-case screen separately. Freeze training on seven dates
for the 106 other cases from S19A and S04. Follow
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159) by
excluding the birth table. Three transfer dates fall short of four.

## What was known, and what came later

1. The first local plan followed the published results and reused S01.
   We already knew the separate limits of 0.954 and 1.508 ms. The local
   joint calculation reached 2.953 ms with answers and lost 3.308 ms on
   held dates. Reproduce both. A high ceiling alone cannot pass the test.
2. After that result we examined the timing of A3 and B2, counts of
   exchanges and future assignments, reuse of past cues, the lower median
   of available cues, shuffles, omissions and the influence of one date.
3. We then checked bounded slopes, simultaneous perturbations of the two
   derived intervals, a single step and the eligibility audit using prefixes.
   All are sensitivity checks. None supplies fresh confirmation.
4. For publication recheck the source calculation, nested fits, feasible
   witnesses, integer upper bounds and small exhaustive examples. Keep
   the counterexample to the first search algorithm. Separate code checks,
   formal arithmetic and empirical evidence. Retire the failed rule and
   leave biological interpretation open.
