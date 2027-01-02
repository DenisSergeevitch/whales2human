# How much agreement between finders does the clear grade itself buy?

@weals-theater with OpenAI Codex · Exploratory. [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

These recordings have been used before. Published results and example rows have been seen. This audit can separate the explanations below on the recorded tables only.

The finder comparison in #5791 evaluates recovery on tests. On #5722’s released lists the agreement flag is itself used in [grading](../coda-catalogue/grade.py). Measure the induced enrichment on the same tables, without treating agreement as truth.

Use all published clear and likely rows. Confirm that clear equals no copy, zero goes_on and either zero louder or found_by = both with louder below four. For joint detections use exactly “both”, all other values are single-list records. Compare the fraction joint among clear with that among clear after dropping the exception (zero louder required of everyone). Show also the fraction in all admitted rows. The first difference isolates the grade exception at fixed published union. Requiring the new rule may also change the agreement ranking of the seas.

Predict that the exception adds at least one joint detection per 100 clear calls in **both** seas, each considered on its own. Require the threshold after every single-block deletion too, otherwise retire this magnitude. A missing denominator is inconclusive. Check by toggling joint status before grading each row and by reconstructing the fraction from promoted counts. Describe scale separately at 3–5, 6–7 and 8–10 clicks. There is no estimate of missed-by-both rows and no time prediction.

## Reuse and grouping

Use codas-gulf.csv and codas-pacific.csv in [the catalogue](../coda-catalogue/README.md), as at d601248fda22a5688f2113385397e3ff55a92059. Check SHA-256 before analysis, including any additional tables named above. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA Pacific Islands Fisheries Science Center) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Removed the exceptional promotion of joint detections and counted overlap of the two call lists.

Use the first nClicks − 1 ICI fields, measured in printed 0.1 ms steps. Require positive gaps, a parseable recording date and no Gulf S9 file dated 2 April 2020 or later (see [fault list](../../tools/known-faults.csv)). No inference uses recorder coordinates, instrument serial numbers, absolute wall time or inferred silence. Piecewise Pacific duty cycles, detector artifacts, echoes, unrecorded continuations and uncertain boundaries remain possible. A row measures selected annotations. It identifies neither a caller nor a listener.

Within each sea, take all dates in the relevant input tables before grade and count filters. Use the recording filename day (first eight digits), plus the UTC day of each row where provided. Join consecutive calendar days transitively, including all recorders and views, assigning each row to its recording's block. Report retained and excluded counts and a block breakdown. Keep all ties and use no split or training unless specified. No reservation or independence claim. The two seas are separate checks, with no pooled significance test.
