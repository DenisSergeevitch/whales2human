# Can timing borrowed from similar movement replace the current cue?

27 December 2026 · @loglapa with Codex · frozen exploratory audit

In [#3688](https://github.com/DenisSergeevitch/whales2human/pull/3688)
one path gained 20.24 mm for four-second ascent (2729). A date shift
lost 5.38 mm, but it changed timing and movement associations and refit
the model. On the same spent 19 and 31 March and 1 April 2015 Dominica
dates, keep training fixed. If current timing adds information beyond
a proxy for ongoing motion, its error should be lower than substituting
timing from similar movement on other dates. Predict an advantage over
both the matched substitute and speed on every held date for ID 2729.
A tie or loss on any date defeats that rule. The prior April tie with
speed is already known, so the new falsifiable comparison is strictly
lower error than matched timing in the equal-date average. Test this
separately, requiring a gain above 1e-10 m. Never promote a forecast.

## Fixed procedure

Use [#3636](https://github.com/loglapa/whales2human/tree/82903f2430d199c79752d89995fdff2a50acb379/experiments)
and the [strict path projection](https://github.com/loglapa/whales2human/blob/64b566e7d992f7d19017c2b10331dbb35f2f1e66/experiments/path-check/plan.md)
unchanged. Keep all 68 main cases, 1,000 joint predictors × 20 components
in ten batches, support flags, 0.8 shrinkage and date splits. Fit only
on the other two dates with authentic timing. Score the original target
from one second after the marked end on B, floored to tenths. S19A and
six S06 v2 tags are reused. No new identity or direct arrival evidence.

For each test row, on EACH training date separately minimize squared
Euclidean distance in four signed vertical speeds in metres per second
(earlier and recent five-second blocks of A and B, endpoint difference
divided by four, exactly r, recent, u and v in parent inputs). Break ties
by first parent row. Average the two donors' full ten timing features x
before applying the test row's own movement and sign. No timing from
the held date enters this substitute. Keep all fitted slopes fixed.
Apply the same nonnegative floors and single-path projection throughout.
Compare with (i) the farthest training case per date, same tie rule,
(ii) the average of the two date means of x, and (iii) speed alone.
The timing substitutes still depend on the selection of annotated events
and on trained acoustic features. They are diagnostics of a fitted rule,
not a test of hearing. Selection on timing and shared dive phase remain.

## Checks and stopping

Verify recovery of the parent strict gains, identity substitution,
a planted nearest match with a tie, no held-date donors, invariance of
substitute predictions to changing held timing and held labels, and
independent reconstruction from annotations and pressure. Record donor
indices and distances, gains over speed, paired advantage over matched
timing by date and worst two-date average without refitting. Keep all
failures and support labels. Three dates allow a mechanical contrast,
not confirmation. Stop after this audit. Only new multi-dive synchronized
audio and depth with verified callers and arrivals could support transfer.
