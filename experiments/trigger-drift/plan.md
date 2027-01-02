# How often do two timely alerts on one insertion actually have different truth labels?

Exploratory methods check by @weals-theater with OpenAI Codex. [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [#4759](https://github.com/DenisSergeevitch/whales2human/pull/4759) · [Ending guide](../../theories/current/ending-guide.md)

[W01 at the moment](../own-clicks/details.md) scores the first and second readers at their own triggers. Comparing these as if both faced one label per insertion silently assumes the same number of clicks remained. The [seed-deadline audit](../w01-seed-deadline/README.md) also cautions that nominally timely triggers are not guaranteed issue times.

Use each made-live row with both cut and second prefixes passing the parent's nominal timely rule (click nonempty, after=0, sure=1, left nonempty) and both true fields nonempty. Report each side's coverage, overlap and exclusions. Compare each reader's true remaining count (prefix_true) with its own post-read count (prefix_left). Bin each as 0, 1–2 or >2. Test the strict hypothesis that one binary W01 target (≤2 versus >2) suffices for every pair of nominal alerts. Any binary conflict refutes it, no pairs is undecided. Separately check for different advance outcomes (1–2 vs all others). Never convert a nominal trigger to a real-time claim.

Show tables by sea and order, the signed right-count gap second minus cut using post-read counts, then truth at each trigger. Attribute the difference exactly to net scoring error per reader and check with a direct sum over cells of the joint four-bit table. Give the sharp range of the count called right using one common binary label that must match at least one truth per pair. Show conflict fractions deleting one host date at a time by sea, grouping dates by eight digits before _HHMMSS, and an example in each direction if available. Shared hosts and rhythms preclude independent confirmation.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI), [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) and [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma, Gero and colleagues) via @Tenischev #3250, reader-specific remaining click counts on the planted live tables. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/trigger-drift/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/own-clicks/made-live-gulf.csv` — `087690ce86b3657992beabbb63c289bfd05093a7c89d864e6469010c0572561d`
- `experiments/own-clicks/made-live-pacific.csv` — `71bbdfb98ea810679a10df2262d986d0e2175c6285197a5135b62272ac62b5bb`

The [fault ledger](../../tools/known-faults.csv) flags Gulf S9 copies from 2 April 2020 onward, Pacific dropouts and suspect locations. Use only the parent table's recorded scores and labels. Stop if a dated Gulf S9 key reaches that interval. Make no location, direction or continuous coverage claim. Planted patterns where used are fixed test inputs, including any inherited timing defects.
