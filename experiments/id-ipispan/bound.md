# Three disjoint paths certify the minimum

On the 365 fixed edges, the strict 0.100 ms span test needs **exactly three more deletions**. Three forbidden endpoint pairs occur in three separate components, two in group 2023 and one in jordan2022. Each connecting path must lose an edge, and their edge sets are disjoint. The 0.200 ms test has no forbidden endpoints and needs zero cuts.

The [script](bound.py) uses the [#3603 loader](../recheck-company-identity-conflicts/analyze.py) with its 22 verified input hashes. It keeps the original float links and reads printed peak values as decimals. A binary program minimizes deletions hitting each listed path, adding a new path whenever forbidden endpoints remain connected. A second program packs disjoint paths. Both bounds coincide in every group. The code checks the paths, selected edges, optimization gaps and surviving spans.

A post-result exhaustive check made the certificate simpler. The three components are paths of lengths 2, 3 and 3. Every single-edge deletion within each one repairs it. Thus the minimum count leaves 18 different minimal choices. No particular edge has been identified as an error. This test concerns spacing consistency only.

[Plan](bound-plan.md) · [Group counts](bound.csv). Run `python3 -IB experiments/id-ipispan/bound.py` from the repository root with SciPy and the pinned Git object available. The loader visits development group 2022 solely for the hash manifest.
