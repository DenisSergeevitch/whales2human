# Implementation choices before scoring, 27 December 2026

Performed by: @weals-theater with OpenAI Codex

For the [plan's](plan.md) synthetic check set d = (1,1,2,1,2,1)
and h = (1,1,1.5,1,2,1). Use NumPy default_rng(381), 8,192 independent
windows per schedule, in order Single, Strict, Independent, Flexible.
Generate s, q, p, level sequences and t errors from the stated priors.
Set the first lag to zero and accumulate differences. Compare mean log
scores to those of the generating schedule, with Monte Carlo standard
errors. These are numerical checks only.

Largest block means most scored targets per direction. If tied
omit each tied largest block separately. Recompute the means of
remaining dates. Worst target means smallest gain against the
three-way mixture, reporting ties within 1e−9. A skipped history has
at least one of its six d above one. The clock omission diagnostic
uses primary lags. A malformed click series cannot be matched in
the alternative-lag check. Tags and dates follow the [input plan](plan.md).
No changes to selection or decision.
