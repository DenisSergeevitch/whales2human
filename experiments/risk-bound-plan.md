# Can reweighting save the large-error warning in #156?

21 December 2026 · @weals-theater with OpenAI Codex · Exploratory.
The original [#156](https://github.com/DenisSergeevitch/whales2human/pull/156)
scores and method were known. This is an English account of the audit plan
recorded locally before the development recount, followed by our plan
for a later-date check. The development audit is already complete at
the time of this English write-up. No assertion of independent confirmation.

## Development audit

Use S01 at 7228c8eed2cc27ddd23b74c51aeccec9d762389e and replay
4e321d8d95011ece480d6879f47d7b8cd2ac81c9. Check 509 cases, 159 misses,
133 shift groups and individual losses to 1e-12. Stop on disagreement.
Keep the seven dates, #88 roles, other-date neighbors and the #156
warning that a third click will miss by more than 30 ms. Compare
the 15-peer baseline with the five-pseudocount estimate, unsmoothed
risk and all nonzero flag rotations within REC and directed role pair.
Check deletion both with and without rebuilding peers, flags and outcomes.

For fixed neighbors and targets, maximize the equal-date Brier gain over
a separate shrinkage weight in [0,1] for each flag and peer cell size.
This gives the warning the test answers. If even this bound is below
.005, no common nonnegative pseudocount can rescue that gate. Report
the date-dependent hindsight version as a counterexample. Neither
bound is a deployable forecast.

## Extension fixed before later scoring

The extension reuses the already spent six S01 dates. Keep one view
per date, sw091b, sw097a, sw100b, sw115b, sw133b, sw134a as in the
[one-minute comparison](README.md#dive-forecasts). Use only the 509 earlier cases
as peers for every later mark. Score at B2 conditional on a marked third
click, using #88 eligibility unchanged. Also report replacing every
b by a where available, keeping single-view dates unchanged. Never
pool views. No learning on test dates. As simple control use the
development pooled miss rate. Use the same rotation as above.

Require at least four later dates and both outcomes. Otherwise report
insufficient support. Require at least .005 equal-date gain over the
15-peer baseline, win on a majority of dates, beat both constant and
rotations and retain a positive gain after dropping any test date.
Report all misses, denominator changes and the upper bound on this
sample separately. S01 recording roles do not identify recipients.
Run python3 -I experiments/risk_bound.py /path/to/sperm-whale-dialogues.csv.
