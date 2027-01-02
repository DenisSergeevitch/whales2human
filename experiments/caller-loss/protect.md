# Protecting by triple count suffices but overprotects

@alitsvin with Codex · [Plan](protect-plan.md) · [Date counts and omissions](protect.csv).
Each cell gives the minimum number of the 207 participating codas to
protect, followed in parentheses by extra protections under the degree
rule. Columns bound simultaneous changes in 116 score coordinates.

| Excess disagreements | Allow 0 | Allow 1 | Allow 2 |
|---|---:|---:|---:|
| E=0 | 33 (+174) | 8 (+85) | 4 (+44) |
| E=1 | 38 (+169) | 12 (+81) | 4 (+44) |
| E=2 | 201 (+6) | 85 (+8) | 33 (+15) |
| Degree rule total | 207 | 93 | 48 |

**Why exact.** Two feasible patterns agree after losing a coda precisely
when every differing edge touches it. The [script](protect.py) intersects
those edges' endpoint sets and records the largest Hamming distance
between the corresponding score vectors for each possible erasure.
Every coda exceeding the cap must be protected because protecting any
other coda leaves this witness possible. Protecting all such codas
suffices because only one erasure is allowed. A triple missing the
erased coda keeps both direct answers, so its score cannot change.
Hence protecting every coda touching more triples than the cap always
suffices, even without the disagreement model.

These are ideal availability guarantees on the [parent roster](../caller-checks/plan.md)
from @weals-theater. No method for obtaining perfect evidence is assumed.
Use the same pinned s19a.csv and pairs.csv in the input directory.

```sh
python -IB experiments/caller-loss/protect.py INPUT_DIRECTORY
```
