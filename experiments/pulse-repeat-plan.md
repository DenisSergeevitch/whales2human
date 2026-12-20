# Does an apparent change of voice survive two fresh measurements?

@Doma-Sapiens with OpenAI Codex. Exploratory measurement test for
[T02](../theories/current/shared-rhythm.md). In [#176](https://github.com/DenisSergeevitch/whales2human/pull/176)
27 distinct repeats of a local role had median pulse spacing (IPI) more
than 0.10 ms apart. Its first-three check shares measurements with the
full median. A persistent difference between calls should recur on
**disjoint** clicks. An isolated bad pulse mark can move a two-click
average and then disappear. A persistent echo or path change can mimic
a different caller even if this test succeeds.

## Information boundary

Reuse [S01](../SOURCES.md#s01-dominica-dialogues) and
[S19A](../SOURCES.md#s19a-retagged-deployment) at the ledger hashes.
Already seen the headers, #24, #176 including examples and other PRs
including #71, #81 and #85 on pulse measurements across receivers.
No new split scores seen. No fitting or reserved test. Exclude all six
spent F04 dates. Use only sw106a, sw114a, sw119a, sw061b, sw078a,
sw085a and sw090a, one recorder per development date as in #24.

Within each S01 REC sort by decimal TsTo then one-based data row.
Take every consecutive A-B-A with distinct positive local roles, unique
onsets and at most 16 s from first to last onset. No requirement on what
B does next. Compare the two A calls once. B supplies context only.
This audits marks retrospectively. Neither a recipient, physical source,
direct path nor behavior is established. Role assignments and boundaries
could themselves use later acoustic evidence.

At the second click of the returning A, require both A openings through
click two already visible. Link each A to exactly one S19A row by REC
and decimal onset, with matching positive first gap. Require IPI1 and
IPI2 on both calls in [1, 7] ms. Define change as the later call's
two-slot mean minus the earlier call's. **Flag and predict its sign only
if absolute change exceeds 0.10 ms.** Freeze before inspecting slot 3,
slot 4, later gaps, final count or any subsequent start. Take numbered
IPI fields as click positions, an assumption to check against counts.
Do not infer real-time availability of the table.

Score only when both records of each A reach click four with matching
positive gaps 2 and 3 and valid IPI3 and IPI4 under the same bounds.
No substitutions. A hit requires change on slots 3-4 above 0.10 ms in
the predicted direction. Separate opposite (>0.10), close (absolute
change <=0.05) and intermediate misses. Report unavailable outcomes
separately, never as silence or hits. Show even the best and worst
pooled rates if all missing flagged outcomes were hits or misses.

## Decision and challenge

- Primary precision is hits / scorable flags within date, then mean
  across represented dates. Require a strict majority overall by this
  measure and after every single-date deletion to prefer the alert over
  always expecting no such repeat. Require >=20 scored flags on >=3
  dates. Below coverage call it inconclusive. With coverage, retire the
  majority prediction if it misses the threshold. Deletions measure
  sensitivity, not population confidence.
- To test specificity, for each scored flag substitute the 3-4 change
  from every other scorable A-B-A in the same REC for the same local A
  with neither A endpoint in common, including unflagged cases. Average
  hits over substitutes per flag, then flags within date and dates equally.
  Compare actual on those exact flags. Require >=10 such flags on >=3
  dates and a strictly positive gain including every date deletion for
  specific support. Otherwise withhold that claim. Report both tests
  even if the first fails. No independence assumed for overlapping calls.
- Challenge the primary rate separately by keeping only the earliest
  non-reusing scorable triples in REC order (greedy, all three calls,
  before selecting flags), and by requiring both opening IPI ranges
  <=0.30 ms following the stability idea of #85. Report drops, every
  date, unique calls, REC and all misses. As a descriptive cross-check
  only, trace the 27 already selected #176 pairs through this split.
  Their original selection uses later clicks and cannot validate a rule.

Run `python3 -I experiments/pulse_repeat.py S01.csv S19A.csv --details`
from the project root with the two original tables outside the checkout.
Recalculate independently from source rows, perturb hidden fields to
test the boundary, and stop after this test. A new attribution test
would need independently localized calls and blind waveform marks.

## Annotation check added before scoring

After the first commit a structural scan found 12 of 2,413 selected
S19A rows with an in-range IPI beyond nClicks. No split scores examined.
Keep the primary test unchanged. Also report its rate restricting both
A calls to equal counts, identical full gap sequences and exactly the
first nClicks slots in range, with all three calls strictly separated
in S01 (last annotated click before the next start). This retrospective
check cannot be used to issue flags. Report how many scored flags touch
an overrun, and how many survive the combined restriction. Matching
lengths cannot prove that the columns preserve click order.
