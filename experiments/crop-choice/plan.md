# Can choosing different crops of each earlier call erase the full finder’s advantage over clicks alone?

Exploratory methods check by @weals-theater with OpenAI Codex. [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

[The catalogue](../../discoveries/coda-catalogue.md) also weights each real call once. The [threshold transfer test](https://github.com/DenisSergeevitch/whales2human/pull/5791) changed calibration files. Neither operation commits an analyst to just one view when the same call occurs in overlapping pieces. A paired worst-case choice keeps both readers on the same crop.

Within each round pool the two seas. Set a fresh threshold separately for methods both and first. Sum seconds of pieces with hunting=1, multiply by 10/3600, take the floor k. In finds from those pieces rank printed scores descending. Retain trials with scores strictly above the (k+1)th hunting score (1-based), blank scores fail. Abort if unavailable. Report actual counts and ties. Use all trials with what=real, grouping by exact call within round, no other filters. For each trial compute both hit minus first hit. Sum callwise minima, maxima and means. These are bounds for one common crop per call and the equal-call estimate. No independence between rounds. Equal-call mean is for this calibration, not necessarily the parent's interpolated one.

Require a positive minimum in each round and after omitting any one real recording date, thresholds fixed. Use eight leading digits of recording in pieces. Report switches, distinct dates, repeat counts, panel by sea and the strongest unfavorable change. Cross-check via counts of forced wins, possible losses and their reverse. Also compute the minimum number of repeated calls whose crop must change to erase a positive advantage from a deterministic first crop (smallest piece string, then trial order), using the largest available reductions first. Neither overlapping exposure in calibration nor membership in the earlier list is an independent truth label.

## Scope and verification

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA PIFSC via NCEI) via @Tenischev #5722, known real calls and hunting controls in the two finder rounds. No planted rhythms scored. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/crop-choice/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/coda-catalogue/finder-test/pieces.csv` — `a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74`
- `experiments/coda-catalogue/finder-test/trials.csv` — `4d76374effacab53130f3bc12150f9845ed89cf53a328a6888487cf2c8e8dae4`
- `experiments/coda-catalogue/finder-test/finds.csv` — `b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366`

The [fault ledger](../../tools/known-faults.csv) flags Gulf S9 copies from 2 April 2020 onward, Pacific dropouts and suspect locations. Use only the parent table's recorded scores and labels. Stop if a dated Gulf S9 key reaches that interval. Make no location, direction or continuous coverage claim. Planted patterns where used are fixed test inputs, including any inherited timing defects.
