# Earlier deployment references leave four supported returns for #1441

[Plan](id-sourceverify-plan.md) · [Session ledger](id-sourceverify-sessions.csv) · [Counts](id-sourceverify-results.txt)

The published [#1441 list](id-candidates.md) retained six returning deployment labels using all other dates. Its [#1057](shortlist.py) selector retains 1,190 focal series with 6,221 usable IPIs, excluding 109 cross-tag disputes, 69 disagreements, 53 missing joins, one long and one invalid series. Twelve additional pulse entries failed the IPI screen. Use the same event definition within the 20 sourcechoice sessions. Caller-transfer's richer spectral inputs were unavailable locally. No new threshold is fitted.

A query uses the median of the first 16 valid IPIs from a deployment with at least 128. Each reference is the median of deployment medians on strictly earlier dates with at least 16 IPIs. Keep every label within 0.10 ms, inclusively. The photo condition intersects the gallery with day-end S1663B photo IDs. All deployments on the same day are held together. Reference enrollment never uses future eligibility. The 128 rule is nevertheless retrospective for query eligibility.

## Primary results

Four of seven sourcechoice returns qualify for comparison. sw097a and sw134a have only 80 and 97 query IPIs. SOPH sw100b has 269 but its earlier sw114a supplies only four. Of 12 eligible query deployments, four have usable same-name history, seven are first observations and one is the unsupported SOPH return.

| Return | Label | Reference names | Radius set | Photo roster | Photo and radius |
|---|---|---:|---:|---:|---:|
| sw085a | FORK | 8 | 1 | 2 | 1 |
| sw090b | FORK | 8 | 1 | 2 | 1 |
| sw091a | TBB | 9 | 4 | 1 | 1 |
| sw133a | JOCASTA | 13 | 1 | 3 | 1 |

All four lists retain the recorded name under both conditions. Uniform expected inclusions at matching set sizes sum to 0.77 and 2.33 respectively. Removing the recorded label leaves three empty lists and one three-name list before photos, four empty after. TBB was already the only photographed candidate. The first 16 measurements cover just three or four series per supported return, spanning 0.067–0.092 ms within each sample.

Among the seven first observations, two wrong singleton suggestions occur (sw090a and sw091b). The other five give no suggestion, including two empty starting galleries. SOPH also gets a wrong singleton. After photo intersection all eight yield no suggestion, including three newcomers with empty rosters before acoustic comparison. The four returns represent just three IDNs. This cannot establish safe generalization.

## Secondary 16-measurement availability check

Nineteen sessions can supply 16 IPIs. All six supported returns retain the label, but only three have a singleton before photos. After photos five are singletons and one has two names. Two first observations now have false singletons even after photos, sw100a (5981) and sw115b (5712). Without photos six of twelve first observations have nonempty false lists and SOPH again gets one false singleton. The first 16 IPIs of sw078b span 0.892 ms, illustrating that within-deployment variation can exceed the fixed radius.

A singleton is a review suggestion. Deployment labels and photographs are not independent emitter evidence. A blank photo roster is not evidence that an animal was absent.

## Replay

Python 3.11 and openpyxl 3.1.5. Use #1441 input paths under ../inputs plus S1663B photos at ../inputs/independentset/photo.xlsx and [the deployment ledger](id-sourceledger.md). Checks reproduce the retrospective support and inclusion counts before the historical replay.

```
python -IB experiments/id_sourceverify.py ../inputs experiments/id-sourceledger-sessions.csv | cmp - experiments/id-sourceverify-results.txt
git diff --exit-code -- experiments/id-sourceverify-sessions.csv
```
