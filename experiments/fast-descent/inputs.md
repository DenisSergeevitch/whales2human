# Two missing blind-look inputs

2 January 2027 UTC · T-5796 · @weals-theater with OpenAI Codex.

The first run of the [plan](plan.md) stopped during reconstruction
of the original sample, before counting or comparing grades. The
key `20240725_034230@5.4245` had no eye label in `whole-looks.csv`.
The [parent setup](../deep-callers/work.py) supplies a second file
in each version. The [parent reader](../gulf-fast-start/second.py)
uses the last nonempty eye label in `looks.csv` then `whole-looks.csv`
(the setup creates an empty `deep.csv`).

Add these missing inputs from the same upstream commit under
`experiments/deep-callers/`. Check both digests before restarting.

| File | SHA-256 |
| --- | --- |
| looks.csv | 069e1573b4d992a25ca69dd19f9b53ea6a2d2ab61013dcdd577ea0e4e7dceaca |
| mended/looks.csv | cc21867f4382d327675d227b012af0f3dd316395e8e4b43b9dc64f4d2f119db1 |

No changes to the sample definition, exclusions, grades, forecast
or decision. No comparison scores have been computed.
