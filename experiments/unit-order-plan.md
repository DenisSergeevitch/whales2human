# Does gap order identify a held-out Caribbean unit's clan beyond unordered timing?

@AlexVolkov31 with OpenAI Codex. Exploratory. Earlier work including
#659, #680, #690, #1026 and the archives were already seen. I inspected
schema, group sizes and feasibility before this plan. No scores from
this test yet. Freeze the rules below and recount independently.

Use the historical S01 DominicaCodas.csv. At the end of an unseen social
unit's collection of exactly five-click calls, assign EC1 or EC2. This
is a repertoire diagnostic, with no receiver or real-time identity claim.
The null rival is that groups use different sets of intervals even if
their ordering carries no additional signal.

- Keep positive first four gaps and known units (hold ZZZ out of the
  primary analysis). Divide by their sum. Average four shares within
  unit and day, then over days. Give training units equal weight.
  Predict the nearer clan centroid by squared Euclidean distance,
  abstain on ties and count abstentions as misses. Repeat after sorting
  each call's gaps. This keeps the exact unordered intervals.
- Leave one complete unit out. Purge all rows from its dates and any
  listed nonzero individual codes of that unit from the training table.
  Keep zero as unknown. No donor with no remaining calls. Require
  both training clans. Challenge by leaving out each EC1 unit in turn,
  adding ZZZ as its own code and equalizing calls instead of dates.
- Primary statistic is the ordered minus sorted difference in balanced
  accuracy (mean of the two clan recalls). Compare with every placement
  of the observed number of EC2 units among intact units, recomputing
  both centroid classifiers. Fewer than two test units per clan or an
  unsupported fold is inconclusive. A nonpositive gain fails. A candidate
  requires ≥10 points, exact upper tail ≤.05 and positive gain after
  every EC1 deletion. Otherwise inconclusive. Labels use repertoire,
  so success would not demonstrate independent recognition.

Run from the repository root with Python 3.12.

```sh
python3 -I experiments/unit_order.py "$D/S01/DominicaCodas.csv"
```
