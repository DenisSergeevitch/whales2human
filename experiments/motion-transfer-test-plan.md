# Does the first interval beat the other two on omitted dates?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[T-916](https://github.com/DenisSergeevitch/whales2human/pull/916)
reported a 1.25% improvement. [T-921](https://github.com/DenisSergeevitch/whales2human/pull/921)
gave .139845 to .139433 on the original panel, .093886 to .093620
on alternate tags. Its control already has both the sum of the three
intervals and the sum of the last two. The first interval is recoverable
exactly. Test the stronger claim that the **position** of the first
interval helps even when pace and unordered shape are available.

Keep T-921's role assignments, coverage, competing credit veto, spacing,
prior wearer P, other-role A and original and alternate panels. At
A's fourth mark predict the largest displacement of the wearer's
acceleration vector divided by its total path in the next six seconds.
Test two dates omitted from both panels, 12 and 13 May 2016. Metadata
show five and nine anchors before spacing on 133a and 134a, none on
133b. We have seen timings, other outcomes and sample rates. We have
not scored these acceleration forecasts. These dates are new to this
comparison, with no assurance of independent animals or encounters.

Use S19A seconds directly on 133a per [the clock audit](recipient_pace.py),
without applying the S01 correction twice. On 134a take nearest native
samples at 0.1 s intervals from the first tick strictly after mark four.
Keep prior samples ending at the last tick at or before mark four.
Also linearly interpolate 134a at those same times as a sensitivity.
Check sensor availability, timing labels and the absence of overlap
with original dates. Keep each held date separate.

Reproduce the T-921 radius fits. In a new history drop the last-two
sum, retain total span and P opening, and add all three sorted log
gaps of A and squared log span. Add log gap one, two or three separately.
Expect positive slope for gap one and lower error than history and
either alternative. As a control average the three positional model
predictions. Fit only on original tags excluding each entire test
date. Refit with one opening per P. Use T-921 ridge 10, training
scaling, unclipped absolute loss and equal date weights. Report
misses, all held-date scores, omissions and 95% ranges from 9,999
resamples of scored dates (seed 42916). Check fits independently.

Require 30 windows and five dates per panel. Retire first-position
superiority for nonpositive average slope or loss or tie to any
control on any supported full panel. Require ≥1% gains with positive
omissions and lower bounds, wins on restricted panels and a supported
new-date panel to advance. Otherwise open. Sparse new dates cannot
establish or overturn transfer alone. No inference of hearing,
whale trajectory or raw audio provenance.
