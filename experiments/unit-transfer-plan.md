# Do other members of the same unit help time a fifth click?

@weals-theater with OpenAI Codex · 2026-12-21 · [T02](../theories/current/shared-rhythm.md).
[#82](../theories/failed/later-repertoire.md) and
[#165](https://github.com/DenisSergeevitch/whales2human/pull/165)
concern co-recorded companions. #249, #486 and #592 test identity.
Here the target's unit is supplied. Its individual is excluded from
both historical libraries. No companion exposure or addressee assumed.

## Freeze before comparing timings

[S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas, 2005–2012.
Exploratory reuse. Prior studies and a support count by date, type,
individual and unit informed these choices. Restrict to positive-gap
five-click rows with an unambiguous four-digit nonzero ID in one unit.
Discard both sides of any same-date gap copy within 2 ms on all
four gaps across IDs. Keep one of identical within-ID copies by CSV order.

After click four, given gaps a,b,c, forecast gap d conditional on a
fifth mark. Compute **both** predictions for each of two historical
types 1+1+3 and 5R1 before using any target label. For each type:

- Compare one prior donor ID and date in the same unit to one in a
  different unit of the same clan. Never use the target ID or its date.
  Require donor dates within 30 days of each other. Choose the pair
  minimizing the older age then date difference then lexicographic
  (same ID, other ID) and dates. Abstain without a pair.
- On each side take the first k calls in file order, k the smaller
  available count. Predict c times their median d/c. Baseline repeats c.
  Dates and balanced counts control recording era and sample size,
  not individual age, setting or biased assignment.

Average absolute error in ms within ID-date, across IDs on a date then
across dates. First compare within each assigned type. This retrospective
test conditions on a label that may encode the target. **Separately**
score all five-click rows without target types. Choose 1+1+3 history
if min(a,b) ≥1.5c, 5R1 otherwise. No fallback. Require ≥40 scored calls,
five dates, four target IDs and two target units per panel or inconclusive.
To pass require 5% lower error than other-unit and lower than repetition
in all three panels, plus a positive gain over other-unit after dropping
each target unit in the type-blind panel. Otherwise retire this rule.

Show exclusions, dates, largest group effects, errors, no earlier target
ID sightings as a sensitivity, and a 10,000-draw paired date bootstrap
(seed 114). Independently check donor choices and scores. No test of
actual hearing, behavior, family ties or natural omissions. Run
`python3 -I experiments/unit_transfer.py "$D" --rows` on the pinned CSV.
