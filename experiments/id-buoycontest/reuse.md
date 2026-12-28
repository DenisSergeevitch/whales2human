# No exact reference mark repeats across selected snapshots

All 308 chosen marks from 140 snapshots have distinct file, reference and time keys, even when ignoring reference. No key repeats within a snapshot. Restricting to snapshots with competitors leaves 275 distinct marks across 106 snapshots. The [planned exclusion](reuse-plan.md) removes nothing, so all 825 queries and candidate sets remain unchanged. No second surface fit was needed.

This checks exact exported timestamps. Nearby marks, shared tracks and the three receiver omissions per mark still create dependence. Equal timestamps cannot by themselves identify a physical source.

Run `python -IB experiments/id-buoycontest/reuse.py` from the repository root. [Aggregate output](reuse.txt) covers full selection, competing snapshots and the filtered contest in that order. [The script](reuse.py) uses the [#3588 reader and geometry](../bearing-neighbors/check.py) and [credited WhaleSonic tables](../bearing-neighbors/README.md#reproduction-and-credits).
