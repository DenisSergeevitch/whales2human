# Two more shared events carry different names in late 5R1

With the original rows retained, [#3074's whole-coda links](https://github.com/lemonleks/whales2human/blob/62225543d3c77d654e315952f20748811cf00e5d/tools/coda-pairs.md) identify **two additional pairs** credited to both wearers on 1 April 2015, 5726 and 5759. Both enter [pairlabels](id-pairlabels.md). No linked component crosses a calendar day. These links therefore do not connect training to testing under the strict earlier-day split, but counting both views can overweight a single event and attach different names to it.

| Fixed panel | Rows | Components before → after | Different-name pairs before → after | Rows with another linked view before → after |
|---|---:|---:|---:|---:|
| [All offers](id-offerstable.md) | 2,676 | 2,646 → 2,644 | 30 → 32 | 172 → 236 |
| Late 5R1 | 200 | 192 → 190 | 8 → 10 | 48 → 79 |
| [J, 5981 and 5987](id-pairjlabels.md) | 67 | 67 → 67 | 0 → 0 | 8 → 9 |
| [April 2014 templates](id-offerlabels.md) | 47 | 47 → 47 | 0 → 0 | 0 → 0 |
| March 2, 2015 queries | 333 | 333 → 333 | 0 → 0 | 0 → 0 |

Panels overlap. Other views may fall outside a panel. The ninth J view accompanies 5987 on 12 May 2016 and lacks focal credit information like the other eight. Both members of every different-name pair in the full panel have positive S19A focal flags. No linkage verifies who produced the coda. Component counts do not guarantee independent observations. Uncovered years and shared recording conditions remain unresolved.

## Method and replay

[Plan](id-bandnull-credits-plan.md) · [Code](id_bandnull_credits.py) · [Counts](id-bandnull-credits.csv). Keep the original day and gap screen and compare connected components through all table rows under the prior reciprocal timing method and the new links. Mapping S19A and DominicaCodas separately by codaNUM2018 gives identical panel partitions and counts, including when partial links are admitted. Both tables derive from the same recordings. This differs from replacing gaps for mass reruns. This count keeps the decisions unchanged. [The follow-up](id-bandnull-oneview.md) refits the rule after keeping one or neither view.

Run `python3 -IB experiments/id_bandnull_credits.py ../inputs ../inputs/coda-pairs-62225543.csv` from the project root with [S01](../SOURCES.md#s01-dominica-dialogues) at `../inputs/S01/DominicaCodas.csv`, [S19A](../SOURCES.md#s19a-retagged-deployment) at `../inputs/S19A/retagged.csv` and [the #3074 ledger](https://github.com/lemonleks/whales2human/blob/62225543d3c77d654e315952f20748811cf00e5d/tools/coda-pairs.csv) saved as `../inputs/coda-pairs-62225543.csv` from @lemonleks, Git blob e53c56648399f475e24362a5442157bb6596e90f. Credit to DSWP, Sharma et al. and Assayag et al. Only aggregate counts are included.

## Can reciprocal timing settle those credits?

[April alignment](id-bandcopy-creditpaths.md) · None of the six conflicting events appears in the 19 switches of #3193. Both views have positive focal flags. The reversal test requires exclusive credits.
