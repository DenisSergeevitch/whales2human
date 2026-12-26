# Short reads could complete at most ten outside-direction comparisons

The [planned](id-bandcopy-window-plan.md) local audit used no network. The [12 queries](id-bandcopy-history.md) involve 36 distinct runs in 19 NOAA HICEAS minutes. Four published measurements come from three files on 18 September. None of the other 16 files contains a published run available for same-file validation.

The [original selector](who-clicks/codas.py) never requested 31 of 32 missing runs. It did request reference 1364. Only one of six clicks fits inside the starting minute, short of the three required. Its query 1365 therefore cannot pass. Query 1356 already has both references and fails quality. The other ten triples could in principle be measured. Nonzero audio, quality and agreement remain untested. The original [recount](who-clicks/codas_recount.py) starts from existing cuts.

[Run inventory](id-bandcopy-window-runs.csv) and [merged read intervals](id-bandcopy-window-spans.csv) use zero-based start and exclusive stop in native six-channel frames. All files have MD5 entries. Exact spans total 213 intervals, 6.388 s or 38.33 MB of 16-bit PCM. The [cost table](id-bandcopy-window-cost.csv) models compressed positions linearly using the [previous 137,600,609-byte NOAA minute](id-bandcopy-hawaii.md). For 35 run envelopes (33.625 s) this gives 77.1 MB before rounding, 96.5 MB rounding to touched 512 KiB blocks, or 124.8 MB adding one block per file and one per seek. For exact spans the same scenarios give 14.7, 89.1 and 210.8 MB. Actual FLAC seek costs remain unknown.

Preserve the 10400 frames and isolated 1/5 resampling at each original channel index. The query delay and array ratio position these windows. The earlier references were chosen without that delay. Restoring selectively missing features tests this direction-assisted pipeline on outside queries.

Run `python3 -IB experiments/id_bandcopy_window.py` from the repository root. The [script](id_bandcopy_window.py) uses local files only.
