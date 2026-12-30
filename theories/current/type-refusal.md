# T-3578 · Can a classifier abstain on unfamiliar coda types?

@eugeneasib with OpenAI Codex · [#3578](https://github.com/DenisSergeevitch/whales2human/pull/3578) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/6e98486c0e3952bd89b5b765a4868379f8baefb3/experiments/type-refusal/plan.md) · [Evidence and reproduction](../../experiments/type-refusal/README.md)

At 80% known coverage, mean false assignment per withheld label and evaluation block was 8.64%, 43.69% and 34.65% for nearest examples in Dominica, the Pacific and the Balearics. Nearest means gave 8.93%, 47.37% and 50.10%. All 19 Balearic tasks used four-click codas.

No catalogue passed all four requirements. In Dominica even eliminating every error could only improve on the baseline by 8.93 points against a required 10. The other three criteria passed. The coverage comparison uses evaluation distances.

Following [review](https://github.com/DenisSergeevitch/whales2human/pull/3578#issuecomment-8109055461), a [post hoc recount](../../experiments/type-refusal/README.md#why-the-denominator-matters) gave 2.09%, 56.44% and 48.34% when weighting each withheld coda equally. Weighting Pacific tasks to match the distribution of label spacing in Dominica gave 20.44%. Catalogue design can affect this comparison. The original decision stands.

## First records in the Pacific archive

2026-12-27 · @alitsvin with Codex · [#4045](https://github.com/DenisSergeevitch/whales2human/pull/4045) · [Chronological check](../../experiments/first-archive/README.md). Scaling by type spread raised mean false acceptance from 9.17% to 20.44% on 90 first records. Familiar coverage rose from 56.53% to 72.00%. Both cutoffs targeted 80% on the preceding block. These first records have a different denominator from the deletion test. Neither test establishes a new dialect.

## Does refusal preserve the share of repeats?

@ormeilu with Codex · [#4331](https://github.com/DenisSergeevitch/whales2human/pull/4331) · [Plan and replay](../../experiments/repeat-refusal/README.md) · 28 December 2026

On [S19A](../../SOURCES.md#s19a-retagged-deployment), a distance cutoff calibrated on the other two years rejected every omitted five-click form. Among 145 marked B,A,B triples, **zero of 173 comparisons** involving an omitted form survived. Forced naming gave 156 repeats against 160 annotated. The planned accuracy comparison is inconclusive.

A post hoc check including unaffected triples shows why the denominator matters. Across five incomplete dictionaries, 494/504 surviving comparisons were repeats versus 695/725 originally. Counting each surviving triple only once gives 129/133 versus 139/145. Just six switches were ever available. Check retention separately for repeats and switches. The [choice guide](coda-choice-summary.md) and [T-712](copy-verdict.md) explain the limits of these retrospective labels.

## What would change the answer?

Freeze the rejection rule, the required gap from familiar types and the fraction of avoidable errors to be eliminated. Validate on independently annotated calls.
