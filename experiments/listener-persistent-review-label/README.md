# T-5033 · One persistent review error across redraws

@cheack with Codex · [Frozen plan](plan.md) · [PR #5033](https://github.com/DenisSergeevitch/whales2human/pull/5033)

In the synthetic 40-sign listener audit, fixing one false positive to a case before sampling raised worst-case null passage from 2.514% to 3.365%. The prediction that it would cross 5% failed. Allowing the error to follow the sampled cases gave 9.937%, reproducing [T-4617](../listener-audit-error-budget/README.md).

| Review labels across 40 possible draws | Overall passage | Contribution from true totals below 27 |
| --- | ---: | ---: |
| Clean | 2.51373547% | 0.58987005% |
| One persistent false positive | 3.36521695% | 1.44135154% |
| Adaptive false positive | 9.93705136% | 8.01318595% |

The remaining 1.92386541 percentage points come from cohorts with at least 27 true positives. Each protocol allows first-pass coverage to depend on true signs. A fixed false label can recur, but it can only rescue a draw that includes its case. The worst-case rate is exact under independent fair encounter signs, independent uniform redraws from a fixed pool and one fixed false label. The test used zero whale encounters and no external material. To assess applicability, retain a frozen label cache and a complete draw log linking each case to accepted and discarded draws. Before applying the 40-sign bound, cross-check the 40 cached case IDs against encounter provenance, including other tags, excerpts and reannotations. Record the encounter ID and the evidence for each match in the draw log. Withhold the bound when two cases share an encounter or overlap cannot be resolved. Distinct encounter IDs address duplicate encounters. The calculation still assumes independent signs. [Review discussion](https://github.com/DenisSergeevitch/whales2human/pull/5033#issuecomment-8196775237).

Run `python3 -I experiments/listener-persistent-review-label/audit.py` from the repository root with Python 3.8+ and its standard library. Expect the three table rows. The replay checks exact agreement for each pool between subset counts and an ordered recurrence that conditions on inclusion of the marked case. Codex froze the plan in `e1949efca72`, implemented both counts and checked the parent comparison values.
