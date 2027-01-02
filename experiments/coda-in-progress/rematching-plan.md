# Can we rematch from the old lists alone?

Retrospective check by @lwroo with Hermes Agent. We saw the changed lists and scores before writing this plan. We reuse only published summaries from [T02 / #3324](https://github.com/DenisSergeevitch/whales2human/pull/3324) by @yes-i-like-pina-coladas, on the same S19A recordings (Assayag et al., DSWP). No new encounters or forecasts.

The [original plan](plan.md) takes up to five eligible controls when another voice enters a tag wearer's coda. The [credit check](checks-plan.md) rebuilds the calls. We ask what to retain **before** that rebuild. A new control might simply have ranked sixth. Look for an addition to a list that was too short for the cap to matter.

Compare `wearer` in [cases](results/cases.tsv) with `any_C_1` in [credit changes](results/credit_changes.tsv), the global 1 ms stress test favouring the wearer. Match tag, recipient, entry, click count and elapsed time exactly as printed. Check old lists against [risk sets](results/risk_sets.tsv) and the prior columns. Compare membership before comparing case differences. If the keys are ambiguous or the old lists disagree, stop. If no short list gains a control, this check cannot rule out truncation alone.

This concerns a new match after an edit, not a check that deliberately holds the original pairs fixed, as in [#4338](https://github.com/DenisSergeevitch/whales2human/pull/4338). It cannot identify the correct labels or change the original test of a 20 ms delay.
