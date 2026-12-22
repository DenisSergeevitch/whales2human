# Can training dates pick a better minority alignment?

T-886 · 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Earlier scores](../theories/current/sixth-code.md#does-gap-placement-matter)
showed that swapping gaps three and four in the cue beat the observed
order on both archives. That comparison selected among 24 orders using
the evaluation data. Before computing nested scores, freeze a rival that
can pick any of the 23 alternatives using training dates alone. All
outcomes and the earlier order ranking have been seen. This tests
specificity on reused records only.

Reuse [the 24-order design](sixth-alignment-plan.md), S03 and the
S58B/S19A transfer, the exact eligibility, ridge, histories and timing
cue. At mark five of a six-or-longer binary label string, expect the
actual mean log gap before the rarer prefix letter to predict its
presence at mark six better than a reassignment. Leave out a whole
Galápagos date. Within the remaining dates, withhold each date in turn
to select the lowest equal-date Brier loss among 23 other assignments.
Break ties within 1e−12 in ascending order. Refit that assignment,
the original and history alone on every outer training date. Score
the unseen date once. For Dominica choose the challenger by the same
procedure on all 17 Galápagos dates and refit there without adaptation.

Report selected orders, daily losses, misses, omission ranges and
95% intervals from 9,999 resamples of scored dates, seed 41886.
Check with separate readers and solver. Keep the 20-case, five-date,
four-per-class floors per archive. Retire a general advantage of
the original alignment if it fails to beat the selected challenger
or history in a supported archive. Require at least 1% gains over both,
positive omissions and lower bounds in two supported archives to
advance. Otherwise open. This cannot validate any selected order
on new recordings or demonstrate online access to the labels.
