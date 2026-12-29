# Does one group or week sustain the fixed-edge contradiction?

Exploratory sensitivity to the [span plan](plan.md), using the same spent S-AEON tables and [#3603 loader](../recheck-company-identity-conflicts/analyze.py). Verify 22 hashes. Use all 365 fixed edges, with no reassignment. Count edge-bearing components, violations at printed decimal spans ≥0.100 and ≥0.200 ms, and edges in violating components. Expect at least one of each violation to survive every omission, otherwise report dependence.

Omit one of eleven groups at a time. Separately omit each represented recorder-week (#3603 group and floor of hour/168, either endpoint), removing all incident edges including cross-week edges. Recompute connectivity on each retained graph. Also delete all cross-week edges together and repeat week omissions. Show aggregate counts indexed by sorted omission ordinal. These overlapping deletions do not give independent samples or identify individuals.
