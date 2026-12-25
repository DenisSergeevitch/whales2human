# Can the geometry of four pulse estimates predict the apparent gain at click five?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [screen](https://github.com/weals-theater/whales2human/tree/bbce31c658c55c7975814d9abeed808f6f9e9441/experiments/sequence-tests/pulses)
on 832 [S19A](../SOURCES.md#s19a-retagged-deployment) wearer rows on
12 dates gave lower error on two measurement forecasts. All dates
are reused. No listener or true pulse period is identified.

Use the same one-tag-per-date selection as T-789, with IPI a to e
from the first five marks all between 1 and 10 ms, known wearer
(IDN not 0 or 9999), no other-tag focal duplicates within 2 ms in
every gap, valid REC and positive intervals. Forecast after click
four, conditional on a valid fifth. Let m be the median of a through d,
r their midrange, g=abs(m−r). The target is abs(e−r)−abs(e−m).
The reverse triangle inequality forces this target between −g
and g even if e is unrelated. A second target is abs(e−d);
its feature is abs(d−c)−abs(b−a).

Repeat the original ridge comparisons (first four pulse estimates,
log first three inter-click intervals, then add the feature). Center
and scale using training rows, scale 1 for constants, penalty 10 on
slopes, free intercept. Hold out a date, rows weighted equally for
fitting and dates for mean absolute test error. Error in ms went
from .041775 to .005888 for the gain and .039684 to .038039 for
the next change. These scores are known. No new control scores seen.

Challenge the first forecast against simply predicting +g and
against clipping the original baseline to the feasible bounds.
Show exact upper and lower endpoints excluding ties. Challenge
the second against predicting the training median target and a
ridge baseline adding abs(d−c) instead of the widening cue.
Check date omissions and results after dropping the upper 5% of
training g (or abs(d−c) for change) and test rows beyond the same
training cutoff, with refitting. Use nearest-rank 95th percentiles.
Retire each added prediction if it fails to beat either rival on the
full set. Advance only with ≥1% improvement against both, positive
advantages under trimming and every date omission and ≥8 dates.
Otherwise open. Check the arithmetic independently. Geometry, rounding
or occasional tracking errors could explain an advantage. Independent
pulse estimates from audio would be needed for a physical claim.
