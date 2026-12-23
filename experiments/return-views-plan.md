# Do two recorders agree on the return we are trying to forecast?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory before scoring

[Shared rhythm](../theories/current/shared-rhythm.md).
[#303](https://github.com/DenisSergeevitch/whales2human/pull/303)
checked the same prefix inside a continuing call.
[#497](https://github.com/DenisSergeevitch/whales2human/pull/497)
required matched successive calls to classify switches.
[#469](https://github.com/DenisSergeevitch/whales2human/pull/469)
compared pause warnings on a common set of targets.
Here **match the cue without requiring a matched target**. Do the
independently chosen next marks even define the same reply deadline?
Reused dates. We have seen paired calls, uncertain roles and their
timing in previous projects including #556, #585 and
[the local number check](../theories/current/partner-switch.md).

## Falsifier and clocks

At the onset of a singly credited focal coda A matched across tags,
use the next nonfocal start on A's recorder as a proxy for the next
focal start on the other recorder B. Treat B as the candidate recipient.
A **single** paired positive return on each clock within 8 s that
disagrees about a 2 s deadline refutes interchangeable binary targets.
Also require a margin of 100 ms from that deadline on both sides
for a robust witness. Without a robust witness leave that claim open.
Per disagreement any common binary forecast must miss at least one
label. Bound the mean absolute error of any common wait forecast
on the two annotations by half the absolute difference. This is a
measurement test, not evidence the animal reacted.

- Use all [S19A](../SOURCES.md#s19a-retagged-deployment) dates.
  On each same-day tag pair link equal counts ≥4, complete positive
  intervals, all differences ≤2 ms and exactly one match both ways,
  ignoring labels. Exclude A with any competing same-day focal match
  even ambiguous. Require one earlier reciprocal link within 60 s
  on both clocks, with onset offset within 100 ms of the candidate's.
  Exclude A with multiple qualifying B tags. Require Focal 1 to 0.
  No global clock. Count ±5 s offset decoys.
- Use each tag's own start times. Never skip a nearer mark of the
  selected class. Abstain on tied or unclassified starts that could
  change the answer, and score only observed returns. Missing marks
  cannot show silence. Count unique targets, date and direction,
  omitting each date. Separately check strict same-REC returns,
  excluding any cross-tag focal conflict in B's target, and require
  a later link as well as an earlier one for alignment.
- To test a source-mixing rival, on A's tag follow the specific
  nonfocal Whale number of its last nonfocal mark in the previous
  15 s. Compare with taking any nonfocal return on common cases.
  Check whether either candidate is itself linked to B's target
  (same link rule and offset tolerance). Look for both selected
  marks present on both tags but assigned differently, and show
  individual mismatches rather than assuming why one is absent.
- Separately forecast the 2 s label on each recorder. With two
  prior starts of the selected class in 15 s, predict within 2 s
  when repeating the last interval projects the next start by the
  deadline (including overdue). Report agreement of forecasts and
  targets, compare with always early and always late on these cases.
  For the numbered rule use two previous starts of that number.
  Whole marks used for matching and future targets make this a
  retrospective diagnostic. No training, no unseen split.
- Replay `python3 -I experiments/return_views.py "$D/S19A/roles.csv" --details`.
  Rebuild the key counts separately. Neither annotation establishes
  the caller, direct path, exposure, response or recording coverage.
