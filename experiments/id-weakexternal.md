# External transfer audit for #2327

[Eligibility fixed before counts](id-weakexternal-plan.md) · [inventory](id-weakexternal-counts.txt)

No qualifying external panel verified in this bounded search. Relative to
the prior #1062 and #1950 label screens, #2176 OpenWhale inventory and
#2214 two-recorder check, anonymous independent event groups would
suffice here. The missing links are specific to the joint task. No
recordings downloaded or permission requests made.

| Candidate and evidence | Temporal support | Why not a scored external panel |
|---|---|---|
| [ADEON #1523 manifest](dive-starts/recordings.csv), [archive](https://doi.org/10.25921/0ysj-0c90) | SAV 1,994 files from four units, WIL 3,950 from four and CHB 978 from one. Zero nominal inter-device overlaps at any of these stations. BLE positive control 191 overlaps ≥20 s over 15 dates. | This is the selected manifest only. Separate 8 kHz hydrophone files from one deployment are not distinct stations and cannot cover 7.2 kHz. Hourly presence cannot label clicks. [OpenWhale](https://huggingface.co/datasets/crimeacs/OpenWhale/tree/9fd3c954a503c0ae083a45060957e471cc230f49/data) machine tracks do not add independent truth. |
| [HydroMoth, CC BY 4.0](https://doi.org/10.5281/zenodo.17282717), [#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149), [#2154](https://github.com/DenisSergeevitch/whales2human/pull/2154) | Three 48/192 kHz deployment pairs over May 12 and June 13, 2024. Six subsequent test windows. Early local offset differed from fixed offset by 1 ms. | Two dates, broad species annotations, no independent event groups. Repeated devices and changed gain. Useful for signal transfer only. |
| [Dominica S19A](../SOURCES.md#s19a-retagged-deployment), [S04](../SOURCES.md#s04-may-recordings), [#2214](https://github.com/DenisSergeevitch/whales2human/pull/2214) | Paired times but no local dual PCM for S19A. Only two linked S04 windows on one date in the prior audit. | No independent multi-date early and late group key. A tag wearer cannot label passing clicks. |
| [HICEAS 2017 DCLDE archive](https://www.soest.hawaii.edu/ore/dclde/dataset/) | Three or six channels on the same tow system, synchronously sampled at 500 kHz. | Encounter and sighting identifiers, bearings from the same array. No independently corroborated per-click track labels found. |
| [Mauritius S130](../SOURCES.md#s130-mauritius-sparring), [paper](https://arxiv.org/abs/2609.12593) | Two scenes on May 4, 2023, video plus one three-hydrophone array. | Attribution uses array-derived directions. Raw paired access unconfirmed. CIANSCAPE index and table timed out here. Zenodo API 21891186 and corresponding DataCite endpoint returned HTTP 404. This does not refute the prior reviewer's table access. |
| [Gulf of Alaska array and tags](https://pubmed.ncbi.nlm.nih.gov/23968042/) | A two-element vertical array plus satellite and bioacoustic tag information on one animal. | Valuable independent depth/range validation. No verified accessible two-seed event mapping, multiple labeled callers or outside-event inventory in that record. |
| [Norway paired tags](../SOURCES.md#s160w-norway-2019-paired-tags), [simultaneous tagging](../SOURCES.md#s344j-simultaneous-tags) | Co-deployment reports, analyzed tracks and minute-level quantities. | No verified paired waveform and independent event crosswalk in these releases. |
| [DCLDE 2024 workshop](https://www.dclde2024.com/tutorials-workshops/) | Two training examples described for human click-train grouping on a towed array. | Workshop instructions do not establish independently labeled dual-instrument recordings or a held-date sample. |

Run `python3 -IB experiments/id_weakexternal.py` from the repository root.
Count one row per recorder timestamp and intersect half-open nominal
intervals at the same station. Four hashes indicate separated channel
files. Neither nominal overlap nor non-overlap is a measurement of
clock accuracy. [#1600](id-twoarrays.md) needed a 51 s correction at
BLE and that estimate can include propagation.

## Minimal external validation

Obtain two instrument IDs, PCM hashes, coordinates, sample rates,
gain and deployment boundaries. Save UTC fiducials bracketing each
recording, estimate offset and drift without the evaluated calls and
validate residuals on withheld fiducials. Record propagation uncertainty
separately. Require combined temporal uncertainty below 5 ms throughout
each accepted block or flag it unsupported. Freeze resampling to
16 kHz and compare the same 2–7.2 kHz channel extraction.

Use a separate synchronized source of attribution with adjudication
blind to both scores. Release event ID, local group, possible alternatives,
annotator evidence and confidence, sample indices on each recorder,
station, date, and encounter. Log dropouts. Keep ambiguous and outsider
events separate. Preserve whole encounters and days across splits.
Require competing groups over at least three dates, outsiders on at
least two, plus a separate chronological calibration period. Apply
[#1631](id-lagtag-plan.md) unchanged, compare winner review with timing
and shifted controls at fixed volume and prior cutoffs. Report all
losses, errors and date omissions. Do not equate agreement with a name.
