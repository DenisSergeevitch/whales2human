# Is one large pulse-spacing change informative beyond a wearer's own changes?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [screen](https://github.com/weals-theater/whales2human/tree/b95639ee199f75376baf665175afb695ee261b8f/experiments/next-signals/texture)
selected this comparison on 72 [S19A](../SOURCES.md#s19a-retagged-deployment)
triples over 11 dates. Brier loss fell from .170030 to .165690, 14
events. The same calls and earlier studies including #887 are known.
The new controls and alternate-tag scores have not been examined.

Use the [frozen selection](https://github.com/weals-theater/whales2human/blob/b95639ee199f75376baf665175afb695ee261b8f/experiments/next-signals/both/handoff.py).
P and B are credited to one wearer, A to another local role in
between. At B's third click predict whether the fourth pulse-spacing
estimate differs from the third by more than either previous absolute
step of B. Condition on the first four estimates of each call lying
in [1,10] ms. Use decimal differences for strict ties. The cue is A's
largest absolute step over its total absolute change, zero if constant.
These are measurements. Source mixture, echoes and detector errors
could affect both roles. Hearing and individual response are unknown.

Keep the original 18 predictors. For a stronger comparison include
both absolute B steps and their maximum, P's largest absolute step,
A's median, total absolute change and absolute median difference
from P. Add only the cue. Leave out whole dates, standardize training
columns to population SD (unit if below 1e−12), ridge penalty 10 and
free intercept. Clip to [0,1]. Compare Brier within date then average
dates equally. In the fitted test model also replace A's four pulse
values by every other eligible A from the same date, recomputing
all A pulse features while keeping timing, P and B fixed. Average
losses over donors. Include training prevalence and the event rate
among 15 training cases nearest in B's previous maximum step (ties
by B row), a direct control for the moving target threshold.

Refit separately after (a) keeping the earliest triple in B order
when calls are reused, (b) excluding any observed P1–4, A1–4 or
B1–3 step above 0.5 ms, never filtering on B4. Drop singleton dates
in each panel. As a transfer check apply the same selection to each
nonselected tag, training on original cases from other dates only.
Report all such cases by date, with donors only on the same tag.
These views can share encounters. Also score original later dates
using only earlier dates with ≥30 training cases on ≥5 dates.

Support requires ≥30 scored triples on ≥5 dates and ≥8 of each class.
Retire if the added fit fails to beat any main control, its mean slope
is nonpositive or it fails against stronger history on a supported
transfer panel. Advance only for ≥1% lower error against each main
control with positive gains under every single scored-date omission,
both sensitivities, and both transfer panels supported and better
than history. Otherwise open. Report counterexamples and independent
arithmetic. Do not replace the original result or infer online labels.
