# Five-way agreement retains three errors on one reference pair

On [the frozen T-2540 comparisons](id-finepolicy.md), requiring every fractional alignment policy to offer the same name removes two of five unmixed errors. **All three remaining errors reuse references 201 and 204.** The broad panel loses 226 correct offers and had no errors to remove.

| Panel and date in 2005 | Slots | Correct, original → agreement | Errors | Refusals | Answered clips |
|---|---:|---:|---:|---:|---:|
| Broad, Feb 3 | 1,683 | 600 → 374 | 0 → 0 | 1,083 → 1,309 | 16 → 10 |
| Broad, Feb 7 | 70 | 15 → 15 | 0 → 0 | 55 → 55 | 2 → 2 |
| Broad, total | 1,753 | 615 → 389 | 0 → 0 | 1,138 → 1,364 | 18 → 12 |
| Unmixed, Feb 3 | 34 | 13 → 13 | 5 → 3 | 16 → 18 | 5 → 5 |

Broad coverage drops from 35.1% to 22.2%. Queries 235 and 236 lose all 82 correct offers each, accounting for 164 of 226 losses. Query 237 contributes 82 of 389 retained hits (21.1%, originally 87 of 615). Queries 237 through 241 contribute 348 of 389.

On the separately calibrated unmixed panel, queries 235 and 216 supply all 13 hits (seven and six). The two removed outsider errors both involve 235, against 201/204 and 203/204. For queries 241, 243 and 244 every rule offers 5561 against catalogue 5560 with 201/204. These are the only retained answers for those three queries. See [all errors from any policy](id-fineconsent-errors.csv) and [query totals](id-fineconsent-summary.csv).

Following the [plan](id-fineconsent-plan.md), the [script](id-fineconsent.py) verifies original and high/high agree and counts them once. It groups by panel, date, query and reference pair before inspecting truth. Any refusal or disagreement vetoes the offer. This covers five fixed global conventions only. [Local exceptions](id-finedeviation.md) can still alter decisions. Repeated slots and shared references limit transfer. Independent query days with verified sources and different reference pairs would test whether error removal persists.

Run `python3 -IB experiments/id-fineconsent.py` from the repository root with the archived [decision table](id-finepolicy-slots.csv). @alitsvin with Codex, local replay of derived S01/S07 decisions.
