# A single newcomer set the cutoff and 77 matches were lost

[Plan bf669cbe9](id-calfshadow-plan.md) · [Code](id_calfshadow.py) ·
[78 dates](id-calfshadow-days.csv) · [315 offers](id-calfshadow-offers.csv) ·
[Panels, dates and names](id-calfshadow-summary.csv)

Daily peer precision among 1,537 named [S24G](../SOURCES.md#s24g-identity-cues)
calls rose from 125/208 (60.1%) to 48/70 (68.6%). Coverage fell from
13.5% to 4.6%. Losing 77 matches prevented 61 wrong names. Only
5562 and 5979 together account for 32/48 retained matches. Across
those two labels baseline was already 74/74. On the other named rows
precision went from 51/134 to 16/38. This descriptive split highlights
the dependence on the label mix.

| Prior days with newcomer errors | Dates | Named queries | Baseline right / wrong | Kept right / wrong | First-day wrong before / after |
|---|---:|---:|---:|---:|---:|
| None | 4 | 151 | 4 / 9 | 0 / 0 | 7 / 0 |
| One | 13 | 245 | 26 / 12 | 11 / 4 | 1 / 0 |
| Two or more | 61 | 1141 | 95 / 62 | 37 / 18 | 5 / 0 |

Seven of 13 first-day errors disappeared through blanket abstention
before any calibration. On the remaining 120 first-day calls, 48
had competing templates and six offers across three dates and names
failed the strict cutoff. The minimum for 5130 on 2005-02-01
(0.587103) set every subsequent threshold. Later minima were 0.818662,
0.816436 and 0.741406. No independent estimate of a safe error rate
follows from three later clusters.

Across 4,116 queries the gate kept 106/315 offers. For pooled
6070/6068 only 19/160 had competition and neither rule issued a name.
Of 82 extra [S01](../SOURCES.md#s01-dominica-dialogues) labels, 23 had
competition. The one wrong suggestion, 5562 for 5973 on 2010-02-26
(ratio 0.794195), was withheld. These linked rows share recordings
and lack any names from their units in the catalogue. On the remaining
2,337 unresolved rows 36/106 suggestions survived with unknown accuracy.

The day file records the prior threshold and that day's minimum
before accumulation. In the summary, support means at least two
routed templates and refused counts all queries without a final
offer. The extra labels replace their zeros for evaluation only.
Results assume prior labels available after each day and use a whole
unlabelled batch for routing. They concern catalogue agreement in
the Dominica Sperm Whale Project releases (Gero and colleagues).
They cannot establish caller identity or prospective reliability.

Run `python3 -IB experiments/id_calfshadow.py ../inputs`.
