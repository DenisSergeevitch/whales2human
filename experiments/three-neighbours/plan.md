# Do three supporting Gulf dates usually supply a mutually similar trio?

@weals-theater with OpenAI Codex · Exploratory. [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) · [#5885](https://github.com/DenisSergeevitch/whales2human/pull/5885) · [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722)

These recordings have been used before. Published results and example rows have been seen. This audit can separate the explanations below on the recorded tables only.

The 565 matches in #5738 recur over dates. #5885 asks about geography. Even within the same sites, a candidate may sit midway between three incompatible witnesses. Measure the difference between a star and a clique on exactly this search radius.

Use [#5738’s matching rule](../coda-new-places/surer.py). Include also left-out-gulf.csv in the catalogue. Use five through ten clicks. Candidates are likely or doubtful, witnesses clear. Use the first ten characters of utc for call day or the filename date if absent. An edge joins equal counts with root mean square difference of natural log gaps strictly below .06. Reproduce the stars with witnesses on three distinct days other than the candidate’s day. Then ask whether any such trio has all three witness-to-witness edges too. Give each candidate one vote, permit witness reuse. Verify by independent date-first and graph searches. Recompute also requiring four distinct calendar blocks.

Predict at least 80% of stars still qualify as cliques, so a common neighbourhood would cover four out of five. Require this in the complete sample and after dropping each date block from candidates and witnesses together, rebuilding both tests. If any defined share falls short the prediction fails, undefined denominators leave it unresolved. Report sensitivity for grade “piece of a row” with identical rules. Only a shape retrieval audit. No forecast or evidence that an unsure row is a true coda.

## Reuse and grouping

Use codas-gulf.csv in [the catalogue](../coda-catalogue/README.md), as at d601248fda22a5688f2113385397e3ff55a92059. Check SHA-256 before analysis, including any additional tables named above. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Checked whether the three dates behind [#5738](https://github.com/DenisSergeevitch/whales2human/pull/5738) Gulf rhythm matches also agree pairwise.

Use the first nClicks − 1 ICI fields, measured in printed 0.1 ms steps. Require positive gaps, a parseable recording date and no Gulf S9 file dated 2 April 2020 or later (see [fault list](../../tools/known-faults.csv)). No inference uses recorder coordinates, instrument serial numbers, absolute wall time or inferred silence. Piecewise Pacific duty cycles, detector artifacts, echoes, unrecorded continuations and uncertain boundaries remain possible. A row measures selected annotations. It identifies neither a caller nor a listener.

Within each sea, take all dates in the relevant input tables before grade and count filters. Use the recording filename day (first eight digits), plus the UTC day of each row where provided. Join consecutive calendar days transitively, including all recorders and views, assigning each row to its recording's block. Report retained and excluded counts and a block breakdown. Keep all ties and use no split or training unless specified. No reservation or independence claim. The two seas are separate checks, with no pooled significance test.
